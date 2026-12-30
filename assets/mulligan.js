// Entraîneur de mulligan : une main de 7, un adversaire tiré selon sa part du méta, un ordre de jeu.
// On touche les cartes à renvoyer, puis la correction compare avec les règles de assets/mulligan.json
// (tirées des guides). Seules les cartes sur lesquelles le guide tranche comptent dans le score.
(() => {
  const source = document.getElementById('mulligan-donnees');
  if (!source) return;
  const { decks, adversaires } = JSON.parse(source.textContent);
  const d = JSON.parse(document.getElementById('donnees').textContent);
  const { creer } = Lorcana;
  const $ = id => document.getElementById(id);
  const boutonsDeck = [...document.querySelectorAll('.choix-mulligan button')];
  const selListe = $('liste-mulligan'), mainEl = $('main-mulligan'), situation = $('situation');
  const valider = $('valider-mulligan'), correction = $('correction'), scoreEl = $('score-mulligan');
  const CLE = 'lorcana-mulligan';
  const MOTS = { garder: 'à garder', renvoyer: 'à renvoyer', libre: 'au choix' };

  let etat = lire();
  let deck, liste, main = [], renvoyees = new Set(), adversaire, ordre, corrigee = false;

  function lire() {
    try { return JSON.parse(localStorage.getItem(CLE)) || {}; } catch { return {}; }
  }
  function ecrire() {
    try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch { /* navigation privée */ }
  }
  const melanger = t => { for (let k = t.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [t[k], t[j]] = [t[j], t[k]]; } return t; };

  function tirerAdversaire() {
    const total = adversaires.reduce((s, a) => s + a.poids, 0);
    let x = Math.random() * total;
    for (const a of adversaires) { x -= a.poids; if (x <= 0) return a; }
    return adversaires[0];
  }

  // Conseil du guide pour chaque carte de la main : la première règle qui s'applique gagne ;
  // « max » garde les n premières cartes du groupe (dans l'ordre de la main) et renvoie les suivantes.
  function conseils() {
    const cles = main.map(i => d.cartes[i].cle);
    const vus = new Map();
    return main.map((i, k) => {
      const c = cles[k];
      for (const [n, r] of deck.regles.entries()) {
        if (!r.cles.includes(c)) continue;
        if (r.ordre && r.ordre !== ordre) continue;
        if (r.contre && !r.contre.includes(adversaire.id)) continue;
        if (r.sauf_contre && r.sauf_contre.includes(adversaire.id)) continue;
        if (r.min_copies && cles.filter(x => r.cles.includes(x)).length < r.min_copies) continue;
        if (r.avec && cles.filter(x => r.avec.includes(x)).length < (r.avec_n || 1)) continue;
        if (r.max) {
          const rang = (vus.get(n) || 0) + 1;
          vus.set(n, rang);
          if (rang > r.max) return { conseil: 'renvoyer', raison: r.raison };
          if (r.conseil === 'renvoyer') return { conseil: 'libre', raison: r.raison };
        }
        return { conseil: r.conseil, raison: r.raison };
      }
      return { conseil: 'libre', raison: '' };
    });
  }

  function alertesMain() {
    const cartes = main.map(i => d.cartes[i]);
    return deck.mains.filter(h => {
      if (h.type === 'aucune') return !cartes.some(c => h.cles.includes(c.cle));
      if (h.type === 'aucun_personnage') return !cartes.some(c => c.type === 'Personnage' && c.cout <= h.cout);
      if (h.type === 'non_encrables') return cartes.filter(c => !c.encrable).length >= h.n;
      return false;
    }).map(h => h.texte);
  }

  function dessiner() {
    const avis = corrigee ? conseils() : [];
    mainEl.replaceChildren(...main.map((i, k) => {
      const c = d.cartes[i], r = renvoyees.has(k);
      const b = creer('button', { type: 'button', className: 'carte-essai' + (r ? ' renvoyee' : '') });
      b.setAttribute('aria-pressed', String(r));
      b.setAttribute('aria-label', `${c.nom}, coût ${c.cout}${c.encrable ? '' : ', non encrable'}${r ? ' : à renvoyer' : ''}`);
      b.disabled = corrigee;
      b.dataset.k = k;
      b.append(creer('img', { src: d.images + c.imp[0].mini, alt: '', width: 367, height: 512, decoding: 'async' }));
      const li = creer('li', {}, b);
      if (corrigee) {
        const a = avis[k];
        const juste = a.conseil === 'libre' ? null : (a.conseil === 'renvoyer') === r;
        li.className = juste === null ? 'libre' : juste ? 'juste' : 'faux';
        li.append(creer('p', { className: 'avis' },
          creer('b', {}, juste === null ? '· Au choix' : (juste ? '✔ ' : '✘ ') + (r ? 'Renvoyée' : 'Gardée') + ', ' + MOTS[a.conseil])));
        if (a.raison) li.append(creer('p', { className: 'raison' }, a.raison));
      }
      return li;
    }));
    valider.disabled = corrigee || !main.length;
    valider.textContent = renvoyees.size ? `Renvoyer ${renvoyees.size} carte${renvoyees.size > 1 ? 's' : ''}` : 'Garder les 7 cartes';
  }

  function nouvelle() {
    const l = deck.listes[Number(selListe.value) || 0];
    liste = l;
    const paquet = melanger(l.cartes.flatMap(([i, q]) => Array(q).fill(i)));
    main = paquet.slice(0, 7).sort((a, b) => d.cartes[a].cout - d.cartes[b].cout);
    renvoyees = new Set(); corrigee = false;
    adversaire = tirerAdversaire();
    ordre = Math.random() < 0.5 ? 'premier' : 'second';
    situation.replaceChildren('Contre ', creer('strong', {}, adversaire.nom), `, tu joues ${ordre === 'premier' ? 'en premier' : 'en second'}.`);
    correction.hidden = true;
    dessiner();
  }

  function corriger() {
    corrigee = true;
    const avis = conseils();
    let juste = 0, notees = 0;
    avis.forEach((a, k) => { if (a.conseil !== 'libre') { notees++; if ((a.conseil === 'renvoyer') === renvoyees.has(k)) juste++; } });
    const alertes = alertesMain();
    const s = etat[deck.nom] || { mains: 0, justes: 0, notees: 0 };
    s.mains++; s.justes += juste; s.notees += notees;
    etat[deck.nom] = s; ecrire();
    const bilan = notees ? `${juste} sur ${notees} carte${notees > 1 ? 's' : ''} conforme${juste > 1 ? 's' : ''} au guide.` : 'Le guide ne tranche sur aucune carte de cette main : à toi de juger.';
    correction.replaceChildren(creer('p', { className: 'bilan' }, bilan),
      ...alertes.map(t => creer('p', { className: 'alerte' }, '⚠ ' + t)),
      creer('p', {}, creer('a', { href: deck.guide + '#depart' }, 'Relire la main de départ dans le guide')));
    correction.hidden = false;
    dessiner();
    score();
  }

  function score() {
    const s = etat[deck.nom];
    if (!s || !s.mains) { scoreEl.textContent = ''; return; }
    const pct = s.notees ? Math.round(100 * s.justes / s.notees) : 0;
    scoreEl.replaceChildren(`${deck.nom} : ${s.mains} main${s.mains > 1 ? 's' : ''} jouée${s.mains > 1 ? 's' : ''}, ${pct} % de choix conformes au guide (${s.justes} sur ${s.notees}). `,
      creer('button', { type: 'button', className: 'lien', id: 'remettre' }, 'Remettre à zéro'));
  }

  function choisirDeck(id) {
    if (!decks[id]) id = Object.keys(decks)[0];
    deck = decks[id];
    boutonsDeck.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.deck === id)));
    selListe.replaceChildren(...deck.listes.map((l, k) => creer('option', { value: String(k) }, l.titre)));
    etat.deck = id; ecrire();
    const u = new URL(location.href); u.searchParams.set('deck', id); history.replaceState(null, '', u);
    nouvelle(); score();
  }

  mainEl.addEventListener('click', ev => {
    const b = ev.target.closest('button.carte-essai');
    if (!b || corrigee) return;
    const k = Number(b.dataset.k);
    renvoyees.has(k) ? renvoyees.delete(k) : renvoyees.add(k);
    dessiner();
  });
  valider.addEventListener('click', corriger);
  $('nouvelle-mulligan').addEventListener('click', nouvelle);
  selListe.addEventListener('change', nouvelle);
  boutonsDeck.forEach(b => b.addEventListener('click', () => choisirDeck(b.dataset.deck)));
  scoreEl.addEventListener('click', ev => {
    if (ev.target.id !== 'remettre') return;
    delete etat[deck.nom]; ecrire(); score();
  });

  choisirDeck(new URLSearchParams(location.search).get('deck') || etat.deck || 'leviathan');
})();
