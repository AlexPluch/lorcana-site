// « Mon tournoi » : résultats ronde par ronde et chances d'atteindre l'objectif. Copié de assets/ vers docs/ par site.py.
(() => {
  const CLE = 'lorcana-tournoi', ARCHIVES = 'lorcana-tournois', POINTS = { '2-0': 3, '2-1': 3, '1-2': 0, '0-2': 0, '1-1': 1, nul: 1, bye: 3 };
  const LIBELLES = { '2-0': 'Gagné 2-0', '2-1': 'Gagné 2-1', '1-2': 'Perdu 1-2', '0-2': 'Perdu 0-2', '1-1': 'Nul', nul: 'Nul convenu', bye: 'Sans adversaire' };
  const $ = id => document.getElementById(id), form = $('reglages-tournoi'), ajout = $('ajout-ronde'), issues = $('issues');
  const bareme = n => n <= 8 ? [3, 0] : n <= 16 ? [4, 4] : n <= 32 ? [5, 8] : n <= 64 ? [6, 8] : n <= 128 ? [7, 8] : n <= 226 ? [8, 8] : [9, 8];
  const lire = (cle, defaut) => { try { return JSON.parse(localStorage.getItem(cle)) ?? defaut; } catch { return defaut; } };
  const garder = (cle, v) => { try { localStorage.setItem(cle, JSON.stringify(v)); return true; } catch { return false; } };
  const neuf = () => ({ nom: '', joueurs: 64, rondes: 6, objectif: '8', seuil: 13, deck: '', niveau: 50, rondesJouees: [] });
  let t = { ...neuf(), ...lire(CLE, {}) }, calcul = 0;
  if (!Array.isArray(t.rondesJouees)) t.rondesJouees = [];
  let archives = lire(ARCHIVES, []); if (!Array.isArray(archives)) archives = [];

  const bilan = rs => { const b = [0, 0, 0]; for (const r of rs) b[POINTS[r.score] === 3 ? 0 : POINTS[r.score] === 0 ? 1 : 2]++; return b.join('-'); };
  const total = rs => rs.reduce((s, r) => s + POINTS[r.score], 0);
  const nomDeck = id => ajout.elements.adversaire.querySelector(`option[value="${CSS.escape(id)}"]`)?.textContent || '';
  const pc = x => x >= .995 ? 'plus de 99 %' : x < .005 ? 'moins de 1 %' : `${Math.round(100 * x)} %`;
  const el = (nom, props = {}, ...enfants) => { const x = Object.assign(document.createElement(nom), props); x.append(...enfants); return x; };

  /* Chances d'atteindre l'objectif : le tournoi entier est rejoué au hasard. Mes rondes passées gardent leur vrai résultat,
     la ronde en cours prend chaque issue possible, et la suite dépend de mon niveau. Joueur 0 = moi. */
  function estimer(affiche) {
    const moi = ++calcul, faits = t.rondesJouees.map(r => POINTS[r.score]), k = faits.length, n = t.joueurs + t.joueurs % 2, nb = t.rondes;
    const branches = k < nb ? [3, 1, 0] : [null], ok = branches.map(() => 0), but = t.objectif === 'points' ? null : Number(t.objectif);
    const vise = 2 * (n > 600 ? 300 : 900); let tours = 0;
    const mien = (r, b) => r < k ? faits[r] : r === k && b !== null ? b : Math.random() < .03 ? 1 : Math.random() < t.niveau / 100 ? 3 : 0;
    const autres = () => Math.random() < .04 ? 1 : Math.random() < .5 ? 3 : 0;
    (function tranche() {
      if (moi !== calcul) return;
      const fin = performance.now() + 45;
      do {
        branches.forEach((b, x) => {
          if (but === null) { let p = 0; for (let r = 0; r < nb; r++) p += mien(r, b); ok[x] += p >= t.seuil; return; }
          const s = Simulation.rondes(n, nb, (i, j, r) => i === 0 ? mien(r, b) : j === 0 ? [3, 1, , 0][mien(r, b)] : autres());
          ok[x] += Simulation.rang(s, 0) <= but;
        });
        tours++;
      } while (performance.now() < fin && tours < vise);
      affiche(ok.map(x => x / tours), tours >= vise);
      if (tours < vise) setTimeout(tranche);
    })();
  }

  const but = () => t.objectif === 'points' ? `finir à ${t.seuil} points ou plus` : `finir dans le top ${t.objectif}`;
  function conseil([v, n, d]) {
    if (n === undefined) return v > .95 ? 'C’est fait, sauf énorme surprise.' : v < .05 ? 'Ce sera pour la prochaine fois.' : 'Tout se joue maintenant au départage : croise les doigts.';
    if (n >= .9) return 'Un nul suffit presque à coup sûr. Tu peux en convenir avec ton adversaire, une seule proposition par match.';
    if (v < .005) return 'L’objectif n’est plus atteignable de façon réaliste. Joue pour l’expérience, ou pour les lots des places suivantes.';
    if (d < .01 && n < .01) return 'Seule la victoire te garde en course.';
    if (n - d < .05 && v - n > .1) return 'Ici, un nul ne vaut guère mieux qu’une défaite : joue la victoire.';
    if (d >= .15) return 'Même une défaite te laisserait de vraies chances. Joue serein.';
    return 'La victoire compte beaucoup ici. Garde un œil sur le temps de la ronde.';
  }

  function afficher() {
    const k = t.rondesJouees.length, fini = k >= t.rondes;
    $('mon-bilan').textContent = k ? bilan(t.rondesJouees) : '0-0-0'; $('mes-points').textContent = `${total(t.rondesJouees)} point${total(t.rondesJouees) > 1 ? 's' : ''}`;
    $('ou-j-en-suis').textContent = fini ? `Les ${t.rondes} rondes sont jouées` : `Avant la ronde ${k + 1} sur ${t.rondes}`;
    ajout.hidden = fini; $('titre-ajout').hidden = fini; $('titre-ajout').textContent = `Résultat de la ronde ${k + 1}`;
    $('liste-rondes').replaceChildren(...t.rondesJouees.map((r, i) => {
      const suppr = el('button', { type: 'button', className: 'second petit', textContent: 'Retirer' });
      suppr.setAttribute('aria-label', `Retirer la ronde ${i + 1}`);
      suppr.addEventListener('click', () => { t.rondesJouees.splice(i, 1); tout(); });
      const p = POINTS[r.score];
      return el('li', { className: p === 3 ? 'gagne' : p ? 'nul' : 'perte' }, el('span', { className: 'numero-ronde', textContent: i + 1 }),
        el('span', {}, el('strong', { textContent: LIBELLES[r.score] }), el('span', { className: 'info bloc', textContent: [r.adversaire && `contre ${nomDeck(r.adversaire)}`, r.note].filter(Boolean).join(' · ') })), suppr);
    }));
    $('fin-tournoi').hidden = !k;
    issues.setAttribute('aria-busy', 'true');
    estimer((x, complet) => {
      const noms = fini ? ['Mes chances'] : ['Si je gagne', 'Si je fais nul', 'Si je perds'];
      issues.replaceChildren(...x.map((v, i) => {
        const jauge = el('span', { className: 'jauge' }, el('i')); jauge.firstChild.style.width = `${100 * v}%`; jauge.setAttribute('aria-hidden', 'true');
        return el('li', { className: fini ? '' : ['gagne', 'nul', 'perte'][i] }, el('span', { textContent: noms[i] }), el('strong', { textContent: pc(v) }), jauge);
      }));
      if (complet) { issues.removeAttribute('aria-busy'); $('conseil').textContent = `Pour ${but()} : ${conseil(x)}`; }
    });
  }

  function remplir() {
    for (const c of ['nom', 'joueurs', 'rondes', 'objectif', 'seuil', 'deck', 'niveau']) form.elements[c].value = t[c];
    $('champ-seuil').hidden = t.objectif !== 'points'; $('valeur-niveau').textContent = `${t.niveau} %`;
  }
  function tout() { if (!garder(CLE, t)) $('message-tournoi').textContent = 'Ce navigateur refuse l’enregistrement : tes résultats seront perdus en fermant la page.'; afficher(); }

  form.addEventListener('input', ev => {
    const f = form.elements, n = f.joueurs.valueAsNumber;
    if (ev.target === f.joueurs) {
      if (!Number.isInteger(n) || n < 8 || n > 3000) { $('erreur-joueurs').hidden = false; return; }
      const [r, top] = bareme(n); f.rondes.value = Math.max(r, t.rondesJouees.length); if (f.objectif.value !== 'points' && top) f.objectif.value = top;
    }
    $('erreur-joueurs').hidden = Number.isInteger(n) && n >= 8 && n <= 3000;
    Object.assign(t, { nom: f.nom.value.slice(0, 80), joueurs: n >= 8 && n <= 3000 ? Math.round(n) : t.joueurs, rondes: Math.max(Number(f.rondes.value), t.rondesJouees.length), objectif: f.objectif.value,
      seuil: Math.min(60, Math.max(1, Math.round(f.seuil.valueAsNumber) || 1)), deck: f.deck.value, niveau: Number(f.niveau.value) });
    $('champ-seuil').hidden = t.objectif !== 'points'; $('valeur-niveau').textContent = `${t.niveau} %`;
    if (ev.target !== f.nom && ev.target !== f.deck) tout(); else garder(CLE, t);
  });
  form.addEventListener('submit', ev => ev.preventDefault());
  ajout.addEventListener('submit', ev => ev.preventDefault());
  $('scores').addEventListener('click', ev => {
    const b = ev.target.closest('button'); if (!b || t.rondesJouees.length >= t.rondes) return;
    const f = ajout.elements;
    t.rondesJouees.push({ score: b.value, adversaire: b.value === 'bye' ? '' : f.adversaire.value, note: f.note.value.trim().slice(0, 200) });
    f.note.value = ''; f.adversaire.value = ''; $('message-tournoi').textContent = `Ronde ${t.rondesJouees.length} notée : ${LIBELLES[b.value].toLowerCase()}.`; tout();
  });

  const recit = x => [`${x.nom || 'Tournoi Lorcana'}${x.date ? ` (${x.date})` : ''} : ${bilan(x.rondesJouees)}${x.deck ? ` avec ${nomDeck(x.deck)}` : ''}`,
    ...x.rondesJouees.map((r, i) => `R${i + 1} ${LIBELLES[r.score]}${r.adversaire ? ` contre ${nomDeck(r.adversaire)}` : ''}${r.note ? ` (${r.note})` : ''}`)].join('\n');
  async function copier(x) {
    try { await navigator.clipboard.writeText(recit(x)); $('message-tournoi').textContent = 'Résumé copié, prêt à coller.'; }
    catch { $('message-tournoi').textContent = 'La copie est bloquée par le navigateur.'; }
  }
  $('copier-tournoi').addEventListener('click', () => copier(t));
  $('ranger-tournoi').addEventListener('click', () => {
    const suite = [{ ...t, date: new Date().toLocaleDateString('fr-FR') }, ...archives].slice(0, 50);
    if (!garder(ARCHIVES, suite)) { $('message-tournoi').textContent = 'Impossible de ranger ce tournoi : le navigateur refuse l’enregistrement.'; return; }
    archives = suite; t = { ...neuf(), deck: t.deck, niveau: t.niveau }; remplir(); tout(); historique(); $('message-tournoi').textContent = 'Tournoi rangé dans l’historique.';
  });

  function historique() {
    $('historique-tournois').hidden = !archives.length;
    $('liste-tournois').replaceChildren(...archives.map((x, i) => {
      const lire = el('button', { type: 'button', className: 'second petit', textContent: 'Copier' }), suppr = el('button', { type: 'button', className: 'second petit', textContent: 'Supprimer' });
      lire.addEventListener('click', () => copier(x));
      suppr.addEventListener('click', () => {   // deux touches : la première demande, la seconde supprime
        if (suppr.dataset.sur) { archives.splice(i, 1); garder(ARCHIVES, archives); historique(); } else { suppr.dataset.sur = 1; suppr.textContent = 'Confirmer'; }
      });
      return el('li', {}, el('span', {}, el('strong', { textContent: `${bilan(x.rondesJouees)} ${x.nom || 'Tournoi'}` }), el('span', { className: 'info bloc', textContent: [x.date, x.deck && nomDeck(x.deck), `${x.joueurs} joueurs`].filter(Boolean).join(' · ') })), lire, suppr);
    }));
    const par = new Map();
    for (const r of archives.flatMap(x => x.rondesJouees)) if (r.adversaire) par.set(r.adversaire, [...(par.get(r.adversaire) || []), r]);
    $('contre-qui').replaceChildren(...[...par].sort((a, b) => b[1].length - a[1].length).map(([id, rs]) => {
      const tr = document.createElement('tr'); tr.append(el('th', { scope: 'row', textContent: nomDeck(id) }), el('td', { textContent: rs.length }), el('td', { textContent: bilan(rs) })); return tr;
    }));
    $('table-contre-qui').hidden = !par.size;
  }
  remplir(); afficher(); historique();
})();
