// « Quel deck jouer ? » : terrain attendu × avis des guides. Copié de assets/ vers docs/ par site.py.
(() => {
  const { decks, avis } = JSON.parse(document.getElementById('donnees-terrain').textContent);
  // decks : [{id, nom, part, guide, teintes}] ; avis[i][j] : écart de -2 à 2 pour i contre j, ou null si aucun guide n'en parle
  const N = decks.length, form = document.getElementById('terrain'), liste = document.getElementById('classement-decks'), CLE = 'lorcana-terrain';
  const poids = form.elements.poids, resume = document.getElementById('resume-terrain'), table = document.querySelector('#top8 tbody'), etat = document.getElementById('etat-top8');
  const curseurs = decks.map(d => form.elements[`part-${d.id}`]);
  const pc = (x, d = 0) => `${(100 * x).toFixed(d).replace('.', ',')} %`;
  let terrain = decks.map(d => d.part), semaine = 0, calcul = 0;

  const chance = (i, j) => i === j ? .5 : .5 + (avis[i][j] ?? 0) / 2 * (Number(poids.value) / 100 - .5);
  const parts = () => { const s = terrain.reduce((a, b) => a + b, 0) || 1; return terrain.map(x => x / s); };

  function afficherCurseurs() {
    const p = parts();
    decks.forEach((d, i) => { curseurs[i].value = Math.round(terrain[i]); form.querySelector(`output[for="part-${d.id}"]`).textContent = pc(p[i]); });
  }

  function classer() {
    const p = parts(), rangs = [];
    decks.forEach((d, i) => {
      if (!d.guide) return;
      let v = 0, connu = 0; const apports = [];
      for (let j = 0; j < N; j++) {
        v += p[j] * chance(i, j);
        if (i === j || avis[i][j] !== null) connu += p[j];
        if (i !== j) apports.push({ nom: decks[j].nom, a: p[j] * (chance(i, j) - .5) });
      }
      apports.sort((a, b) => b.a - a.a);
      rangs.push({ d, v, connu, pour: apports[0], contre: apports.at(-1) });
    });
    rangs.sort((a, b) => b.v - a.v);
    liste.replaceChildren(...rangs.map((r, k) => {
      const li = document.createElement('li'), ecart = (r.v - .5) * 100, large = Math.min(50, Math.abs(ecart) * 6);
      const lien = Object.assign(document.createElement('a'), { href: r.d.guide, textContent: r.d.nom });
      const titre = document.createElement('strong'); titre.append(`${k + 1}. `, lien);
      const val = Object.assign(document.createElement('span'), { className: 'valeur', textContent: pc(r.v, 1) });
      const barre = document.createElement('span'), plein = document.createElement('i');
      barre.className = 'ecart'; barre.setAttribute('aria-hidden', 'true'); plein.className = ecart >= 0 ? 'pour' : 'contre';
      plein.style.width = `${large}%`; plein.style[ecart >= 0 ? 'left' : 'right'] = '50%'; barre.append(plein);
      const mots = [];
      if (r.pour.a > .0005) mots.push(`Porté par ${r.pour.nom}`);
      if (r.contre.a < -.0005) mots.push(`${mots.length ? 'freiné' : 'Freiné'} par ${r.contre.nom}`);
      if (r.connu < .75) mots.push(`avis connus sur ${pc(r.connu)} du terrain seulement`);
      li.append(titre, val, barre, Object.assign(document.createElement('span'), { className: 'info', textContent: mots.length ? `${mots.join(', ')}.` : 'Aucun matchup ne se détache.' }));
      return li;
    }));
    const un = rangs[0], deux = rangs[1];
    resume.textContent = (un.v - deux.v < .004 ? `${un.d.nom} et ${deux.d.nom} se tiennent. Joue celui que tu connais le mieux.` : `Sur ce terrain, ${un.d.nom} part avec le meilleur tirage.`)
      + (un.connu < .75 ? ' Prudence : une partie de ses matchups est mal connue.' : '');
  }

  // Où passer ses heures : fréquence de l'adversaire × retard au départ. Un matchup équilibré ou inconnu compte aussi, un peu.
  const choix = document.getElementById('mon-choix'), travail = document.getElementById('a-travailler');
  const MOTS = x => x === null ? 'Matchup mal connu' : x >= 1.5 ? 'Favorable' : x >= .5 ? 'Plutôt favorable' : x > -.5 ? 'Équilibré' : x > -1.5 ? 'Plutôt défavorable' : 'Défavorable';
  function preparer() {
    const p = parts(), i = decks.findIndex(d => d.id === choix.value), moi = decks[i];
    const tri = decks.map((d, j) => ({ d, j, p: p[j], a: i === j ? 0 : avis[i][j] })).filter(x => x.d.id !== 'autres' && x.p > .005)
      .map(x => ({ ...x, poids: x.p * (2.5 - (x.a ?? -.5)) })).sort((a, b) => b.poids - a.poids).slice(0, 4);
    travail.replaceChildren(...tri.map((x, k) => {
      const li = document.createElement('li'), titre = document.createElement('strong'), fois = 7 * x.p, vu = 1 - (1 - x.p) ** 7;
      titre.textContent = `${k + 1}. ${i === x.j ? 'Le miroir' : x.d.nom}`;
      const info = document.createElement('span'); info.className = 'info';
      info.textContent = `${i === x.j ? 'Équilibré' : MOTS(x.a)}. ${fois >= 1.5 ? `Environ ${Math.round(fois)} rondes` : fois >= .75 ? 'Environ une ronde' : 'Moins d’une ronde en moyenne'}, ${pc(vu)} de chances de le croiser au moins une fois.`;
      li.append(titre, Object.assign(document.createElement('span'), { className: 'valeur', textContent: pc(x.p) }), info);
      return li;
    }));
    const lien = (href, t) => Object.assign(document.createElement('a'), { href, textContent: t }), phrase = document.getElementById('phrase-preparation');
    phrase.replaceChildren('Les plans, adversaire par adversaire : ', lien(`${moi.guide === 'guide.html' ? 'matchups.html' : `${moi.guide}#matchups`}`, `les matchups de ${moi.nom}`), '. Pour les voir joués : ', lien('replays.html', 'les replays'), '.');
  }
  choix.addEventListener('change', () => { preparer(); try { localStorage.setItem('lorcana-mon-deck', choix.value); } catch { /* stockage refusé */ } });
  try { const d = localStorage.getItem('lorcana-mon-deck'); if ([...choix.options].some(o => o.value === d)) choix.value = d; } catch { /* rien d'enregistré */ }

  /* Tournoi type : 128 joueurs, 7 rondes, top 8, joué des centaines de fois. Par petites tranches, pour ne pas figer la page. */
  let dernier = null;
  function simuler() {
    const moi = ++calcul, p = parts(), cumul = []; p.reduce((s, x, i) => cumul[i] = s + x, 0);
    const vus = new Float64Array(N), hauts = new Float64Array(N); let tours = 0;
    etat.textContent = 'Simulation en cours…';
    const matrice = decks.map((_, i) => decks.map((_, j) => chance(i, j)));
    (function tranche() {
      if (moi !== calcul) return;
      const fin = performance.now() + 40;
      while (performance.now() < fin && tours < 1500) {
        const qui = Array.from({ length: 128 }, () => { const x = Math.random(); const k = cumul.findIndex(c => x < c); return k < 0 ? N - 1 : k; });
        const t = Simulation.rondes(128, 7, (a, b) => Math.random() < matrice[qui[a]][qui[b]] ? 3 : 0);
        for (const k of qui) vus[k]++;
        for (const i of Simulation.tete(t, 8)) hauts[qui[i]]++;
        tours++;
      }
      if (tours < 1500) { setTimeout(tranche); return; }
      dernier = Array.from(hauts, x => x / (8 * tours));
      table.replaceChildren(...decks.map((d, i) => ({ d, i, h: dernier[i], f: p[i] })).filter(x => x.f > .0005).sort((a, b) => b.h - a.h).map(({ d, h, f }) => {
        const tr = document.createElement('tr'), r = h / f;
        tr.append(Object.assign(document.createElement('th'), { scope: 'row', textContent: d.nom }));
        for (const v of [pc(f), pc(h), `× ${r.toFixed(2).replace('.', ',')}`]) tr.insertCell().textContent = v;
        tr.lastChild.className = r > 1.08 ? 'mieux' : r < .92 ? 'moins' : '';
        return tr;
      }));
      etat.textContent = `${tours.toLocaleString('fr-FR')} tournois simulés${semaine ? `, semaine ${semaine + 1}` : ''}.`;
      document.getElementById('avancer').disabled = false;
    })();
  }

  let attente;
  function tout(garder = true) {
    afficherCurseurs(); classer(); preparer(); document.getElementById('avancer').disabled = true;
    clearTimeout(attente); attente = setTimeout(simuler, 250);
    if (garder) try { localStorage.setItem(CLE, JSON.stringify({ terrain, poids: poids.value })); } catch { /* stockage refusé */ }
  }
  form.addEventListener('input', ev => {
    const i = curseurs.indexOf(ev.target);
    if (i >= 0) { terrain[i] = Number(ev.target.value); semaine = 0; }
    tout();
  });
  form.addEventListener('submit', ev => ev.preventDefault());
  document.getElementById('modeles').addEventListener('click', ev => {
    const b = ev.target.closest('button'); if (!b) return;
    semaine = 0;
    terrain = b.value === 'tampa' ? decks.map(d => d.part) : b.value === 'egal' ? decks.map(() => 10) : decks.map(d => d.id === b.value ? 45 : d.part * .55 / (1 - decks.find(x => x.id === b.value).part / 100));
    tout();
  });
  // La semaine d'après : une partie des joueurs passe aux decks qui ont rempli le top 8
  document.getElementById('avancer').addEventListener('click', () => {
    if (!dernier) return;
    const p = parts(); terrain = p.map((x, i) => 100 * (.65 * x + .35 * dernier[i])); semaine++;
    tout(false);
  });
  try {
    const g = JSON.parse(localStorage.getItem(CLE));
    if (g?.terrain?.length === N && g.terrain.every(x => x >= 0 && x <= 100)) { terrain = g.terrain; if ([...poids.options].some(o => o.value === g.poids)) poids.value = g.poids; }
  } catch { /* rien d'enregistré */ }
  tout(false);
})();
