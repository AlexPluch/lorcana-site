// « Mini-tournoi » : l'organisateur inscrit les joueurs, la page fait les tables et le classement (moteur : suisse.js).
// Tout reste dans ce navigateur. Le lien de suivi porte l'état du tournoi après le « # », que le navigateur n'envoie à aucun serveur.
// Copié de assets/ vers docs/ par site.py.
(() => {
  const CLE = 'lorcana-minitournoi', MAX = 64, { creer } = Lorcana, $ = id => document.getElementById(id);
  const TOURS = { 1: 'Finale', 2: 'Demi-finales', 4: 'Quarts de finale' };
  const SCORES = { 1: [[1, 0], [0, 1], [0, 0]], 3: [[2, 0], [2, 1], [1, 0], [1, 1], [0, 0], [0, 1], [1, 2], [0, 2]] };
  const neuf = () => ({ v: 1, nom: '', format: 3, minutes: 50, rondes: 0, top: -1, joueurs: [], jouees: [], finale: [], fin: null, etape: 'inscription', suivant: 0 });
  let t = neuf(), lecture = false, sonne = false;
  const dire = m => { $('message-mini').textContent = m; };
  const garder = () => { if (lecture) return; try { localStorage.setItem(CLE, JSON.stringify(t)); } catch { dire('Ce navigateur refuse l’enregistrement : ne ferme pas la page pendant le tournoi.'); } };
  const valide = x => x && x.v === 1 && Array.isArray(x.joueurs) && x.joueurs.length <= MAX && Array.isArray(x.jouees) && Array.isArray(x.finale) && ['inscription', 'rondes', 'finale', 'fini'].includes(x.etape);

  // Lien de suivi : l'état compressé, dans la partie de l'adresse qui suit « # »
  const enTexte = octets => btoa(Array.from(octets, x => String.fromCharCode(x)).join('')).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
  const passer = async (octets, flux) => new Uint8Array(await new Response(new Blob([octets]).stream().pipeThrough(flux)).arrayBuffer());
  const emballer = async x => enTexte(await passer(new TextEncoder().encode(JSON.stringify(x)), new CompressionStream('deflate-raw')));
  async function deballer(s) {
    const octets = Uint8Array.from(atob(s.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0));
    return JSON.parse(new TextDecoder().decode(await passer(octets, new DecompressionStream('deflate-raw'))));
  }

  const joueur = id => t.joueurs.find(j => j.id === id), nom = id => id === null ? 'Sans adversaire' : joueur(id)?.nom ?? 'À venir';
  const deck = id => $('decks-mini').content.querySelector(`option[value="${CSS.escape(id)}"]`)?.textContent ?? '';
  function prevu() {
    const n = t.joueurs.length, c = Suisse.conseil(n);
    return { rondes: t.rondes || c.rondes, top: Math.min(t.top < 0 ? c.top : t.top, n >= 8 ? 8 : n >= 4 ? 4 : 2) };
  }
  const programme = () => { const p = prevu(), s = p.rondes > 1 ? 's' : ''; return `${p.rondes} ronde${s} suisse${s}${p.top ? `, puis un top ${p.top}` : ''}.`; };
  const enCours = () => t.etape === 'finale' ? t.finale.at(-1) : t.jouees.at(-1);
  const manquants = r => r.filter(x => t.etape === 'finale' ? Suisse.vainqueur(x) === null : !x.s).length;
  const bouton = (texte, action, aria) => { const b = creer('button', { type: 'button', className: 'second petit', textContent: texte }); if (aria) b.setAttribute('aria-label', aria); b.addEventListener('click', action); return b; };

  /* Inscriptions : un nom par ligne, une liste collée depuis Discord marche aussi */
  function inscrire(texte) {
    const refuses = [];
    for (const brut of texte.split(/[\n;]/)) {
      const n = brut.replace(/^\s*(?:[-•*]|\d+[.)])\s*/, '').replace(/\s+/g, ' ').trim().slice(0, 30);
      if (!n) continue;
      if (t.joueurs.length >= MAX) refuses.push(`${n} (complet : ${MAX} joueurs au plus)`);
      else if (t.joueurs.some(j => Lorcana.plat(j.nom) === Lorcana.plat(n))) refuses.push(`${n} (déjà inscrit)`);
      else t.joueurs.push({ id: t.suivant++, nom: n, deck: '', parti: null });
    }
    dire(refuses.length ? `Pas ajouté : ${refuses.join(', ')}.` : '');
  }
  function choixDeck(j) {
    const s = creer('select'); s.append($('decks-mini').content.cloneNode(true)); s.value = j.deck; s.setAttribute('aria-label', `Deck de ${j.nom}`);
    s.addEventListener('change', () => { j.deck = s.value; garder(); });
    return s;
  }

  /* Une table : les deux joueurs et le score. Au tableau final, pas de nul. */
  function table(x, k, modifiable) {
    const li = creer('li', { className: x.b === null ? 'table exempt' : 'table' }), gagne = Suisse.vainqueur(x);
    const cote = id => creer('span', { className: `cote-table${gagne !== null && gagne === id ? ' gagne' : ''}` }, creer('strong', { textContent: nom(id) }), creer('span', { className: 'info', textContent: joueur(id)?.deck ? deck(joueur(id).deck) : '' }));
    if (x.b === null) { li.append(creer('span', { className: 'no', textContent: '–' }), cote(x.a), creer('span', { className: 'info', textContent: 'Sans adversaire : victoire' })); return li; }
    let milieu = creer('b', { className: 'score-table', textContent: x.s ? x.s.join(' – ') : 'en cours' });
    if (modifiable) {
      milieu = creer('select', { className: 'score-table' }, creer('option', { value: '', textContent: 'Score' }),
        ...SCORES[t.format].filter(([a, b]) => t.etape !== 'finale' || a !== b).map(s => creer('option', { value: s.join('-'), textContent: s.join(' – ') })));
      milieu.value = x.s ? x.s.join('-') : ''; milieu.setAttribute('aria-label', `Table ${k + 1}, score de ${nom(x.a)} contre ${nom(x.b)}`);
      milieu.addEventListener('change', () => { x.s = milieu.value ? milieu.value.split('-').map(Number) : null; garder(); dessiner(); $('tables').children[k]?.querySelector('select')?.focus(); });
    }
    li.append(creer('span', { className: 'no', textContent: k + 1 }), cote(x.a), milieu, cote(x.b));
    return li;
  }
  const titreRonde = () => t.etape === 'finale' ? TOURS[enCours().length] : `Ronde ${t.jouees.length} sur ${Math.max(prevu().rondes, t.jouees.length)}`;

  function classer() {
    const l = Suisse.classement(t.joueurs, t.jouees), top = prevu().top, pc = x => `${Math.round(100 * x)} %`, actions = !lecture && t.etape === 'rondes';
    $('colonne-actions').hidden = !actions;
    $('corps-classement').replaceChildren(...l.map((m, i) => {
      const parti = m.j.parti !== null, tr = creer('tr', { className: i === top - 1 ? 'coupe' : '' });
      tr.append(creer('td', { textContent: m.rang }), creer('th', { scope: 'row' }, m.j.nom, parti ? creer('span', { className: 'info', textContent: ' (parti)' }) : ''),
        ...[m.points, `${m.v}-${m.d}-${m.n}`, pc(m.force), pc(m.gagnees)].map(x => creer('td', { textContent: x })));
      if (actions) tr.append(creer('td', {}, bouton(parti ? 'Revient' : 'Abandon', () => {
        m.j.parti = parti ? null : t.jouees.length; garder(); dessiner();
        dire(parti ? `${m.j.nom} rejouera à la ronde suivante.` : `${m.j.nom} ne jouera plus à partir de la ronde suivante.`);
      }, `${parti ? 'Retour' : 'Abandon'} de ${m.j.nom}`)));
      return tr;
    }));
    return l;
  }

  function dessinerInscriptions() {
    const n = t.joueurs.length, c = Suisse.conseil(n), f = $('reglages-mini').elements;
    for (const x of ['nom', 'format', 'minutes', 'rondes', 'top']) f[x].value = t[x];
    f.rondes.options[0].textContent = n < 3 ? 'Conseillé' : `Conseillé (${c.rondes})`; f.top.options[0].textContent = n < 3 ? 'Conseillé' : `Conseillé (${c.top ? `top ${c.top}` : 'sans'})`;
    $('inscrits').textContent = n ? `${n} inscrit${n > 1 ? 's' : ''}` : 'Personne pour l’instant';
    $('liste-inscrits').replaceChildren(...t.joueurs.map((j, i) => creer('li', {}, creer('span', { className: 'numero-ronde', textContent: i + 1 }), creer('span', { textContent: j.nom }), choixDeck(j),
      bouton('Retirer', () => { t.joueurs = t.joueurs.filter(x => x !== j); garder(); dessiner(); }, `Retirer ${j.nom}`))));
    $('lancer').disabled = n < 3; $('lancer-aide').textContent = n < 3 ? 'Il faut au moins 3 joueurs.' : programme();
  }

  function dessiner() {
    const debut = t.etape === 'inscription', fini = t.etape === 'fini', p = prevu();
    $('nom-mini').textContent = t.nom || 'Mon mini-tournoi';
    $('inscriptions').hidden = !debut || lecture; $('partie-ronde').hidden = debut; $('partie-classement').hidden = debut; $('effacer-mini').hidden = lecture || (debut && !t.joueurs.length);
    $('partie-partage').hidden = lecture || debut;
    if (debut) return dessinerInscriptions();
    const l = classer(), r = enCours();
    $('podium').hidden = !fini; $('ronde-en-cours').hidden = fini; $('rouvrir').hidden = lecture;
    if (fini) {
      const derniere = t.finale.at(-1)?.[0], premier = derniere ? Suisse.vainqueur(derniere) : l[0].j.id;
      $('vainqueur').textContent = nom(premier); $('vainqueur-detail').textContent = derniere ? `gagne la finale contre ${nom(derniere.a === premier ? derniere.b : derniere.a)}` : `finit premier avec ${l[0].points} points`;
    } else {
      const reste = manquants(r), derniere = t.etape === 'finale' ? r.length === 1 : t.jouees.length >= p.rondes;
      $('titre-ronde').textContent = titreRonde();
      $('tables').replaceChildren(...r.map((x, k) => table(x, k, !lecture)));
      $('suite').hidden = lecture; $('suite').disabled = reste > 0;
      $('suite').textContent = !derniere ? (t.etape === 'finale' ? 'Tour suivant' : `Lancer la ronde ${t.jouees.length + 1}`) : t.etape === 'rondes' && p.top ? `Lancer le top ${p.top}` : 'Terminer le tournoi';
      $('reste').textContent = reste ? `${reste} score${reste > 1 ? 's' : ''} à entrer` : 'Tous les scores sont là.';
      $('defaire').hidden = lecture;
    }
    const passees = [...(t.etape === 'rondes' ? t.jouees.slice(0, -1) : t.jouees).map((x, i) => [`Ronde ${i + 1}`, x]), ...(t.etape === 'finale' ? t.finale.slice(0, -1) : t.finale).map(x => [TOURS[x.length], x])];
    $('rondes-passees').replaceChildren(...passees.reverse().map(([titre, x]) => creer('details', {}, creer('summary', { textContent: titre }), creer('ol', { className: 'tables' }, ...x.map((y, k) => table(y, k, false))))));
    $('bloc-passees').hidden = !passees.length;
    chrono();
  }

  function chrono() {
    const actif = t.fin !== null, s = actif ? Math.max(0, Math.ceil((t.fin - Date.now()) / 1000)) : t.minutes * 60;
    $('chrono-mini').textContent = actif && s === 0 ? 'Temps écoulé' : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    $('demarrer-chrono').textContent = actif ? 'Remettre à zéro' : 'Démarrer'; $('demarrer-chrono').hidden = lecture;
    if (actif && s === 0 && !sonne && !lecture) { sonne = true; document.dispatchEvent(new CustomEvent('son', { detail: 'cloche' })); if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.([400, 200, 400]); }
    if (s > 0) sonne = false;
  }

  function demander(titre, texte, oui) {
    const d = $('demande'); $('titre-demande').textContent = titre; $('texte-demande').textContent = texte; d.returnValue = '';
    d.onclose = () => { if (d.returnValue === 'oui') oui(); };
    d.showModal();
  }
  function resume() {
    const l = Suisse.classement(t.joueurs, t.jouees), lignes = [`**${t.nom || 'Mini-tournoi'}**`];
    if (t.etape === 'fini') lignes.push(`Vainqueur : ${$('vainqueur').textContent}`);
    else lignes.push(titreRonde(), ...enCours().map((x, k) => x.b === null ? `${nom(x.a)} : sans adversaire` : `Table ${k + 1} : ${nom(x.a)} ${x.s ? x.s.join('-') : 'contre'} ${nom(x.b)}`));
    return [...lignes, '', 'Classement', ...l.map(m => `${m.rang}. ${m.j.nom}, ${m.points} pts (${m.v}-${m.d}-${m.n})`)].join('\n');
  }

  $('ajout-joueur').addEventListener('submit', ev => { ev.preventDefault(); const c = $('noms-mini'); inscrire(c.value); c.value = ''; garder(); dessiner(); c.focus(); });
  $('noms-mini').addEventListener('keydown', ev => { if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); $('ajout-joueur').requestSubmit(); } });
  $('reglages-mini').addEventListener('submit', ev => ev.preventDefault());
  $('reglages-mini').addEventListener('input', () => {
    const f = $('reglages-mini').elements;
    Object.assign(t, { nom: f.nom.value.slice(0, 60), format: Number(f.format.value), minutes: Number(f.minutes.value), rondes: Number(f.rondes.value), top: Number(f.top.value) });
    garder(); $('nom-mini').textContent = t.nom || 'Mon mini-tournoi'; if (t.joueurs.length > 2) $('lancer-aide').textContent = programme();
  });
  $('lancer').addEventListener('click', () => { t.etape = 'rondes'; t.jouees = [Suisse.apparier(t.joueurs, [])]; t.fin = null; dire(''); garder(); dessiner(); $('partie-ronde').scrollIntoView({ block: 'start' }); });
  $('suite').addEventListener('click', () => {
    if (manquants(enCours())) return;
    const p = prevu(), actifs = t.joueurs.filter(j => j.parti === null).length; t.fin = null;
    if (t.etape === 'finale') { if (enCours().length > 1) t.finale.push(Suisse.tourSuivant(enCours())); else t.etape = 'fini'; }
    else if (t.jouees.length < p.rondes && actifs >= 2) t.jouees.push(Suisse.apparier(t.joueurs, t.jouees));
    else {
      const l = Suisse.classement(t.joueurs, t.jouees).filter(m => m.j.parti === null).map(m => m.j.id), top = [8, 4, 2].find(k => k <= p.top && k <= l.length);
      if (top) { t.etape = 'finale'; t.finale = [Suisse.tableau(l.slice(0, top))]; } else t.etape = 'fini';
    }
    garder(); dessiner(); dire(''); $('partie-ronde').scrollIntoView({ block: 'start' });
    if (t.etape === 'fini') {
      document.dispatchEvent(new CustomEvent('son', { detail: 'victoire' }));
      const r = $('podium').getBoundingClientRect(); if (typeof Magie !== 'undefined') Magie.gerbe(r.left + r.width / 2, r.top + r.height / 2, { n: 60, force: 360, grand: 1.5 });
    }
  });
  $('defaire').addEventListener('click', () => demander('Revenir en arrière ?', t.jouees.length === 1 && t.etape === 'rondes' ? 'Les tables sont effacées et les inscriptions rouvertes.'
    : `Les tables et les scores de « ${titreRonde()} » sont effacés. Les rondes d'avant restent, et tu peux corriger la dernière.`, () => {
    if (t.etape === 'finale') { t.finale.pop(); if (!t.finale.length) t.etape = 'rondes'; }
    else { t.jouees.pop(); for (const j of t.joueurs) if (j.parti !== null && j.parti > t.jouees.length) j.parti = null; if (!t.jouees.length) t.etape = 'inscription'; }
    t.fin = null; garder(); dessiner();
  }));
  $('rouvrir').addEventListener('click', () => { t.etape = t.finale.length ? 'finale' : 'rondes'; garder(); dessiner(); });
  $('demarrer-chrono').addEventListener('click', () => { t.fin = t.fin === null ? Date.now() + t.minutes * 60e3 : null; garder(); chrono(); });
  $('effacer-mini').addEventListener('click', () => demander('Effacer ce tournoi ?', 'Les joueurs, les scores et le classement disparaissent de cet appareil, sans retour possible.', () => { t = neuf(); garder(); dessiner(); dire(''); }));
  const copier = async (texte, ok) => { try { await navigator.clipboard.writeText(texte); dire(ok); } catch { prompt('Copie ce texte :', texte); } };
  $('copier-mini').addEventListener('click', () => copier(resume(), 'Tables et classement copiés, prêts à coller sur Discord.'));
  $('lien-mini').hidden = typeof CompressionStream === 'undefined';
  $('lien-mini').addEventListener('click', async () => copier(`${location.origin}${location.pathname}#suivre=${await emballer(t)}`, 'Lien de suivi copié. Il montre le tournoi à cet instant : renvoie-le après chaque ronde.'));
  setInterval(() => { if (t.etape !== 'inscription') chrono(); }, 1000);
  addEventListener('hashchange', () => location.reload());     // lien de suivi ouvert dans un onglet déjà là

  (async () => {
    const s = location.hash.match(/^#suivre=([\w-]+)$/)?.[1];
    if (s) {
      try { const x = await deballer(s); if (!valide(x) || x.etape === 'inscription') throw 0; t = { ...neuf(), ...x }; lecture = true; $('mode-suivi').hidden = false; }
      catch { dire('Ce lien de suivi est incomplet ou abîmé. Demande à l’organisateur de te le renvoyer.'); }
    }
    if (!lecture) try { const x = JSON.parse(localStorage.getItem(CLE)); if (valide(x)) t = { ...neuf(), ...x }; } catch { /* rien d'enregistré */ }
    dessiner();
  })();
})();
