// Probabilités de pioche, par calcul exact (pas de tirage au hasard).
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
const Pioche = (() => {
  // log(n!) : évite les nombres géants dans les coefficients binomiaux
  const lf = [0];
  for (let i = 1; i <= 200; i++) lf[i] = lf[i - 1] + Math.log(i);
  const lc = (n, k) => k < 0 || k > n ? -Infinity : lf[n] - lf[k] - lf[n - k];

  // Tous les tirages possibles : combien de cartes de chaque groupe dans n cartes prises parmi total
  function* tirages(stock, total, n) {
    const reste = total - stock.reduce((a, b) => a + b, 0), base = lc(total, n);
    function* suite(i, pris, log, main) {
      if (i === stock.length) {
        const l = log + lc(reste, n - pris) - base;
        if (l > -Infinity) yield [main, Math.exp(l)];
        return;
      }
      for (let k = 0; k <= Math.min(stock[i], n - pris); k++) yield* suite(i + 1, pris + k, log + lc(stock[i], k), [...main, k]);
    }
    yield* suite(0, 0, 0, []);
  }

  /* Probabilité d'avoir vu au moins besoin[i] cartes de chaque groupe.
     stock : exemplaires dans le deck ; pioches : cartes piochées après la main de 7.
     Mulligan Lorcana : les cartes renvoyées vont sous la pioche, on en pioche autant, PUIS on mélange.
     Une carte renvoyée ne peut donc pas revenir pendant le mulligan, mais elle peut revenir ensuite. */
  function calculer(stock, besoin, total, pioches, mulligan) {
    const memo = new Map();
    function apres(restant, manque) {
      if (manque.every(x => x <= 0)) return 1;
      const cle = restant + '|' + manque;
      if (!memo.has(cle)) {
        let p = 0;
        for (const [t, q] of tirages(restant, total - 7, Math.min(pioches, total - 7))) if (t.every((x, i) => x >= manque[i])) p += q;
        memo.set(cle, p);
      }
      return memo.get(cle);
    }
    let p = 0;
    for (const [main, q] of tirages(stock, total, 7)) {
      const garde = mulligan ? main.map((x, i) => Math.min(x, besoin[i])) : main;
      const changees = mulligan ? 7 - garde.reduce((a, b) => a + b, 0) : 0;
      const dessous = stock.map((x, i) => x - main[i]);
      for (const [neuves, r] of tirages(dessous, total - 7, changees)) {
        const enMain = garde.map((x, i) => x + neuves[i]);
        p += q * r * apres(stock.map((x, i) => x - enMain[i]), besoin.map((x, i) => Math.max(0, x - enMain[i])));
      }
    }
    return Math.min(1, p);
  }
  return { calculer };
})();

if (typeof document !== 'undefined' && document.getElementById('pioche')) (() => {
  const form = document.getElementById('pioche'), decks = JSON.parse(document.getElementById('decks').textContent);
  const corps = document.querySelector('#resultat tbody'), phrase = document.getElementById('phrase');
  const choix = [...form.querySelectorAll('select[name=carte]')], nombres = [...form.querySelectorAll('select[name=nombre]')];
  const groupes = { '@actions': ['Une action ou une chanson, au choix', c => c.type === 'Action'], '@trois': ['Un personnage coûtant 3, au choix', c => c.type === 'Personnage' && c.cout === 3] };
  const pour100 = p => p > 0.999 && p < 1 ? '> 99,9 %' : `${(p * 100).toLocaleString('fr-FR', { maximumFractionDigits: 1, minimumFractionDigits: 1 })} %`;

  function remplir(voulues) {
    const deck = decks[form.elements.deck.value];
    choix.forEach((s, i) => {
      s.replaceChildren(new Option('Aucune', ''), ...Object.entries(groupes).map(([v, [t]]) => new Option(t, v)),
        ...deck.map(c => new Option(`${c.nom} (${c.qte})`, c.cle)));
      s.value = voulues[i] ?? '';
      if (s.selectedIndex < 0) s.value = '';            // carte absente de l'autre liste
    });
  }

  function calculer() {
    const deck = decks[form.elements.deck.value], total = deck.reduce((a, c) => a + c.qte, 0);
    const voulus = choix.map((s, i) => ({ v: s.value, n: Number(nombres[i].value) })).filter(x => x.v)
      .map(x => ({ ...x, cartes: deck.filter(c => groupes[x.v] ? groupes[x.v][1](c) : c.cle === x.v) }));
    const vues = voulus.flatMap(x => x.cartes.map(c => c.cle));
    const stock = voulus.map(x => x.cartes.reduce((a, c) => a + c.qte, 0)), besoin = voulus.map(x => x.n);
    corps.replaceChildren();
    if (!voulus.length) { phrase.textContent = 'Choisis au moins une carte à trouver.'; return; }
    if (new Set(vues).size < vues.length) { phrase.textContent = 'Une même carte compte dans deux lignes. Change l’une des deux.'; return; }
    const trop = stock.findIndex((s, i) => s < besoin[i]);
    if (trop >= 0) { phrase.textContent = `Il n’y a que ${stock[trop]} exemplaire(s) dans ce deck.`; return; }

    const mulligan = form.elements.mulligan.checked, plus = Number(form.elements.plus.value);
    const p = (tour, second) => Pioche.calculer(stock, besoin, total, tour - 1 + (second ? 1 : 0) + plus * (tour - 1), mulligan);
    for (let t = 1; t <= 8; t++) {
      const ligne = corps.insertRow();
      ligne.append(Object.assign(document.createElement('th'), { scope: 'row', textContent: `Tour ${t}` }));
      for (const second of [false, true]) {
        const v = p(t, second), cellule = ligne.insertCell(), barre = document.createElement('i');
        barre.style.width = `${v * 100}%`;
        cellule.append(Object.assign(document.createElement('span'), { className: 'jauge' }), pour100(v));
        cellule.firstChild.append(barre);
      }
    }
    phrase.textContent = `Au tour 5 : ${pour100(p(5, false))} en jouant premier, ${pour100(p(5, true))} en jouant second.`;
  }

  form.addEventListener('input', ev => {
    if (ev.target.name === 'deck') remplir(choix.map(s => s.value));
    calculer();
  });
  form.addEventListener('submit', ev => ev.preventDefault());
  // pioche.html?deck=<liste> : arrive avec cette liste choisie (lien depuis un guide)
  const demande = new URLSearchParams(location.search).get('deck');
  if (decks[demande]) form.elements.deck.value = demande;
  remplir(JSON.parse(form.dataset.depart));
  calculer();
})();
