// « Carnet de parties » : tes matchs, et ce qu'ils disent de toi, par deck adverse et selon que tu commences ou non.
// Tout reste dans ce navigateur (localStorage). Copié de assets/ vers docs/ par site.py.
(() => {
  const CLE = 'lorcana-carnet', RONDES = 'lorcana-rondes', IGNOREES = 'lorcana-carnet-vues', PEU = 10, { creer } = Lorcana, $ = id => document.getElementById(id);
  const lire = (cle, defaut) => { try { return JSON.parse(localStorage.getItem(cle)) ?? defaut; } catch { return defaut; } };
  const ecrire = (cle, v) => { try { localStorage.setItem(cle, JSON.stringify(v)); return true; } catch { return false; } };
  const decks = JSON.parse($('donnees-carnet').textContent), form = $('ajout-match'), f = form.elements;
  const nomDeck = id => decks.find(d => d.id === id)?.nom ?? (id === 'autre' ? 'Autre deck' : 'Non précisé');
  const LIEUX = { tournoi: 'Tournoi', entrainement: 'Entraînement', ligne: 'En ligne' };

  // match : { id, d: 'AAAA-MM-JJ', deck, contre, lieu, note, p: [{ g: 1 gagnée, 0 perdue ; c: 1 je commence, 0 je suis second, null inconnu }] }
  const correct = m => m && /^\d{4}-\d\d-\d\d$/.test(m.d) && Array.isArray(m.p) && m.p.length > 0 && m.p.length <= 3 && m.p.every(x => (x.g === 0 || x.g === 1) && [0, 1, null].includes(x.c));
  let carnet = lire(CLE, []); carnet = Array.isArray(carnet) ? carnet.filter(correct) : [];
  let source = null, modifie = null;                           // ronde du compteur en train d'être ajoutée, match en train d'être corrigé
  const garder = () => { if (!ecrire(CLE, carnet)) dire('Ce navigateur refuse l’enregistrement : tes matchs seront perdus en fermant la page.'); };
  const dire = m => { $('message-carnet').textContent = m; };
  const issue = m => { const g = m.p.filter(x => x.g).length, p = m.p.length - g; return g > p ? 'v' : g < p ? 'd' : 'n'; };
  const score = m => { const g = m.p.filter(x => x.g).length; return `${g}-${m.p.length - g}`; };
  const bilan = ms => { const b = { v: 0, d: 0, n: 0 }; for (const m of ms) b[issue(m)]++; return b; };
  const ecrit = b => `${b.v}-${b.d}${b.n ? `-${b.n}` : ''}`;
  const pc = (a, n) => n ? `${Math.round(100 * a / n)} %` : '–';
  const bouton = (texte, action, aria) => { const b = creer('button', { type: 'button', className: 'second petit', textContent: texte }); if (aria) b.setAttribute('aria-label', aria); b.addEventListener('click', action); return b; };

  /* Saisie : trois parties au plus. La deuxième et la troisième n'apparaissent que si elles servent. */
  const partie = k => ({ g: form.querySelector(`[name=g${k}]:checked`)?.value ?? '', c: form.querySelector(`[name=c${k}]:checked`)?.value ?? '' });
  function montrerParties() {
    const g = [1, 2, 3].map(k => partie(k).g);
    $('partie2').hidden = !g[0]; $('partie3').hidden = !(g[0] && g[1] && g[0] !== g[1]);
    const p = saisie(); $('score-saisi').textContent = p.length ? `Match : ${score({ p })}` : '';
  }
  const saisie = () => [1, 2, 3].filter(k => !$(`partie${k}`).hidden).map(partie).filter(x => x.g).map(x => ({ g: Number(x.g), c: x.c === '' ? null : Number(x.c) }));
  function vider() {
    for (const x of form.querySelectorAll('[type=radio]')) x.checked = false;
    f.contre.value = ''; f.note.value = ''; source = modifie = null; $('noter').textContent = 'Noter le match'; $('annuler-saisie').hidden = true; montrerParties();
  }
  function remplir(m) {
    vider(); f.date.value = m.d; f.deck.value = m.deck; f.contre.value = m.contre; f.lieu.value = m.lieu ?? 'tournoi'; f.note.value = m.note ?? '';
    m.p.forEach((x, i) => { form.querySelector(`[name=g${i + 1}][value="${x.g}"]`).checked = true; if (x.c !== null) form.querySelector(`[name=c${i + 1}][value="${x.c}"]`).checked = true; });
    montrerParties(); $('annuler-saisie').hidden = false; $('titre-saisie').scrollIntoView({ block: 'start' }); f.contre.focus({ preventScroll: true });
  }
  form.addEventListener('change', montrerParties);
  form.addEventListener('submit', ev => {
    ev.preventDefault();
    const p = saisie();
    if (!p.length) { dire('Choisis d’abord « Gagnée » ou « Perdue » pour la partie 1.'); form.querySelector('[name=g1]').focus(); return; }
    const m = { id: modifie ?? `${Date.now()}`, d: f.date.value || Lorcana.dateDuJour(), deck: f.deck.value, contre: f.contre.value, lieu: f.lieu.value, note: f.note.value.trim().slice(0, 300), p };
    carnet = modifie ? carnet.map(x => x.id === modifie ? m : x) : [...carnet, m];
    if (source !== null) ecrire(IGNOREES, [...lire(IGNOREES, []), source].slice(-60));
    garder(); dire(`${modifie ? 'Corrigé' : 'Noté'} : ${score(m)}${m.contre ? ` contre ${nomDeck(m.contre)}` : ''}.`); vider(); tout();
  });
  $('annuler-saisie').addEventListener('click', vider);

  /* Rondes du compteur de partie pas encore notées : le score et les encres sont déjà là */
  function duCompteur() {
    const vues = new Set(lire(IGNOREES, [])), r = lire(RONDES, []);
    const libres = (Array.isArray(r) ? r : []).filter(x => x.joueurs === 2 && !vues.has(x.d) && x.manches?.some(m => m.g === 0 || m.g === 1));
    $('du-compteur').hidden = !libres.length;
    const parEncres = e => decks.find(d => e.length === 2 && d.encres.length === 2 && d.encres.every(x => e.includes(x)))?.id ?? '';   // decks rangés du plus joué au moins joué
    $('rondes-compteur').replaceChildren(...libres.map(x => {
      const p = x.manches.filter(m => m.g === 0 || m.g === 1).slice(0, 3).map(m => ({ g: m.g === 0 ? 1 : 0, c: m.p === 0 ? 1 : m.p === 1 ? 0 : null }));
      const d = new Date(x.d), autre = x.noms?.[1] || 'Adversaire';
      return creer('li', {}, creer('span', {}, creer('strong', { textContent: `${score({ p })} contre ${autre}` }), creer('span', { className: 'info bloc', textContent: d.toLocaleString('fr-FR', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }) })),
        bouton('Ajouter', () => { remplir({ d: d.toLocaleDateString('sv'), deck: parEncres(x.encres?.[0] ?? []), contre: parEncres(x.encres?.[1] ?? []), p }); source = x.d; dire('Vérifie les decks devinés d’après les encres, puis note le match.'); }, `Ajouter la ronde contre ${autre}`),
        bouton('Ignorer', () => { ecrire(IGNOREES, [...lire(IGNOREES, []), x.d].slice(-60)); duCompteur(); }, `Ignorer la ronde contre ${autre}`));
    }));
  }

  /* Bilan : filtres, chiffres, tableau par adversaire */
  const filtres = $('filtres-carnet').elements;
  function choisis() {
    const jours = Number(filtres.periode.value), depuis = jours ? Lorcana.dateDuJour(-jours) : '';
    return carnet.filter(m => (!filtres.avec.value || m.deck === filtres.avec.value) && (!filtres.ou.value || m.lieu === filtres.ou.value) && m.d >= depuis);
  }
  function chiffre(titre, a, n, unite) {
    return creer('div', {}, creer('dt', { textContent: titre }), creer('dd', { textContent: pc(a, n) }), creer('dd', { className: 'info', textContent: n ? `${a} sur ${n} ${unite}${n > 1 ? 's' : ''}` : `aucune ${unite}` }));
  }
  function stats() {
    const ms = choisis(), b = bilan(ms), ps = ms.flatMap(m => m.p), quand = c => ps.filter(x => x.c === c), g = l => l.filter(x => x.g).length;
    $('stats').hidden = !carnet.length; $('carnet-vide').hidden = carnet.length > 0;
    $('resume-carnet').textContent = ms.length ? `${ms.length} match${ms.length > 1 ? 's' : ''} : ${b.v} gagné${b.v > 1 ? 's' : ''}, ${b.d} perdu${b.d > 1 ? 's' : ''}${b.n ? `, ${b.n} nul${b.n > 1 ? 's' : ''}` : ''}.` : 'Aucun match avec ces filtres.';
    $('chiffres-carnet').replaceChildren(chiffre('Matchs gagnés', b.v, ms.length, 'match'), chiffre('En commençant', g(quand(1)), quand(1).length, 'partie'), chiffre('En second', g(quand(0)), quand(0).length, 'partie'));
    $('prudence').hidden = !ms.length || ms.length >= 30;
    const par = new Map(); for (const m of ms) par.set(m.contre, [...(par.get(m.contre) ?? []), m]);
    const lignes = [...par].map(([id, l]) => ({ id, l, b: bilan(l) })).sort((x, y) => y.l.length - x.l.length);
    $('corps-carnet').replaceChildren(...lignes.map(({ id, l, b }) => {
      const p = l.flatMap(m => m.p), fiche = filtres.avec.value && decks.find(d => d.id === filtres.avec.value)?.duels[id], tr = creer('tr');
      const c = v => { const q = p.filter(x => x.c === v); return q.length ? `${g(q)} sur ${q.length}` : '–'; };
      tr.append(creer('th', { scope: 'row' }, fiche ? creer('a', { href: fiche, textContent: nomDeck(id) }) : nomDeck(id)), creer('td', { textContent: ecrit(b) }),
        creer('td', { className: l.length < PEU ? 'info' : '', textContent: l.length < PEU ? 'trop peu' : pc(b.v, l.length) }), creer('td', { textContent: c(1) }), creer('td', { textContent: c(0) }));
      return tr;
    }));
    $('tableau-carnet').hidden = !ms.length;
    const pire = lignes.filter(x => x.id && x.l.length >= 5 && x.b.d > x.b.v).sort((x, y) => x.b.v / x.l.length - y.b.v / y.l.length)[0];
    $('a-travailler').hidden = !pire;
    if (pire) { const fiche = filtres.avec.value && decks.find(d => d.id === filtres.avec.value)?.duels[pire.id]; $('a-travailler').replaceChildren(creer('strong', { textContent: 'À travailler : ' }), `${nomDeck(pire.id)}, ${ecrit(pire.b)}. `, ...fiche ? [creer('a', { href: fiche, textContent: 'Voir le plan de ce duel' })] : []); }
  }
  let montres = 20;
  function liste() {
    const ms = choisis().sort((a, b) => b.d.localeCompare(a.d) || b.id.localeCompare(a.id));
    $('liste-carnet').replaceChildren(...ms.slice(0, montres).map(m => {
      const i = issue(m), suppr = bouton('Supprimer', () => {       // deux touches : la première demande, la seconde supprime
        if (suppr.dataset.sur) { carnet = carnet.filter(x => x !== m); garder(); tout(); dire('Match supprimé.'); } else { suppr.dataset.sur = 1; suppr.textContent = 'Confirmer'; }
      }, `Supprimer le match du ${m.d}`);
      return creer('li', { className: { v: 'gagne', d: 'perte', n: 'nul' }[i] }, creer('span', { className: 'numero-ronde', textContent: { v: 'V', d: 'D', n: 'N' }[i] }),
        creer('span', {}, creer('strong', { textContent: `${score(m)} contre ${nomDeck(m.contre)}` }), creer('span', { className: 'info bloc', textContent: [new Date(`${m.d}T12:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }), m.deck && `avec ${nomDeck(m.deck)}`, LIEUX[m.lieu], m.note].filter(Boolean).join(' · ') })),
        creer('span', { className: 'gestes' }, bouton('Corriger', () => { remplir(m); modifie = m.id; $('noter').textContent = 'Enregistrer la correction'; }, `Corriger le match du ${m.d}`), suppr));
    }));
    $('plus-carnet').hidden = ms.length <= montres;
  }
  const tout = () => { duCompteur(); stats(); liste(); };
  $('plus-carnet').addEventListener('click', () => { montres += 40; liste(); });
  $('filtres-carnet').addEventListener('change', () => { montres = 20; stats(); liste(); });
  $('filtres-carnet').addEventListener('submit', ev => ev.preventDefault());

  /* Sauvegarde : un fichier CSV, lisible par un tableur et relu ici */
  const COLONNES = ['id', 'date', 'deck', 'contre', 'lieu', 'parties', 'note'];
  // Partie : G ou P, puis 1 (je commence), 2 (second) ou rien. « G1 P2 G » = gagnée en commençant, perdue en second, gagnée.
  const code = p => p.map(x => `${x.g ? 'G' : 'P'}${x.c === null ? '' : x.c ? 1 : 2}`).join(' ');
  const cellule = x => { const s = String(x ?? ''), sur = /^[=+\-@\t]/.test(s) ? `'${s}` : s; return /[",\n\r]/.test(sur) ? `"${sur.replaceAll('"', '""')}"` : sur; };   // apostrophe : un tableur ne doit pas lire une note comme une formule
  $('exporter-carnet').addEventListener('click', () => {
    const texte = [COLONNES.join(','), ...carnet.map(m => [m.id, m.d, m.deck, m.contre, m.lieu, code(m.p), m.note].map(cellule).join(','))].join('\r\n');
    const a = creer('a', { href: URL.createObjectURL(new Blob(['\ufeff', texte], { type: 'text/csv' })), download: `carnet-19lore-${Lorcana.dateDuJour()}.csv` });
    a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); dire(`${carnet.length} match${carnet.length > 1 ? 's' : ''} dans le fichier.`);
  });
  function lignesCsv(texte) {
    const lignes = [[]]; let champ = '', cite = false;
    for (let i = 0; i < texte.length; i++) {
      const c = texte[i];
      if (cite) { if (c !== '"') champ += c; else if (texte[i + 1] === '"') { champ += '"'; i++; } else cite = false; }
      else if (c === '"') cite = true;
      else if (c === ',') { lignes.at(-1).push(champ); champ = ''; }
      else if (c === '\n') { lignes.at(-1).push(champ); champ = ''; lignes.push([]); }
      else if (c !== '\r') champ += c;
    }
    lignes.at(-1).push(champ);
    return lignes.filter(l => l.length > 1);
  }
  $('importer-carnet').addEventListener('change', async ev => {
    const fichier = ev.target.files[0]; ev.target.value = ''; if (!fichier) return;
    const [entete, ...lignes] = lignesCsv((await fichier.text()).replace(/^\ufeff/, ''));
    if (entete?.join() !== COLONNES.join()) { dire('Ce fichier ne vient pas de ce carnet : utilise un fichier créé par « Exporter ».'); return; }
    const connus = new Set(carnet.map(m => m.id)), lus = lignes.map(([id, d, deck, contre, lieu, p, note]) => ({ id, d, deck, contre, lieu, note: (note ?? '').replace(/^'(?=[=+\-@\t])/, '').slice(0, 300),
      p: (p ?? '').split(' ').filter(x => /^[GP][12]?$/.test(x)).map(x => ({ g: x[0] === 'G' ? 1 : 0, c: x[1] === '1' ? 1 : x[1] === '2' ? 0 : null })) })).filter(m => m.id && correct(m));
    const neufs = lus.filter(m => !connus.has(m.id)); carnet = [...carnet, ...neufs]; garder(); tout();
    dire(`${neufs.length} match${neufs.length > 1 ? 's' : ''} ajouté${neufs.length > 1 ? 's' : ''}${lus.length > neufs.length ? `, ${lus.length - neufs.length} déjà là` : ''}.`);
  });

  f.date.value = Lorcana.dateDuJour(); f.date.max = f.date.value; f.deck.value = carnet.at(-1)?.deck ?? ''; f.lieu.value = carnet.at(-1)?.lieu ?? 'tournoi';
  montrerParties(); tout();
})();
