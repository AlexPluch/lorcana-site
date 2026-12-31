// Compteur de Lore et minuteur de ronde. Copié de assets/ vers docs/ par site.py.
// L'état reste dans ce navigateur (localStorage) : rien n'est envoyé.
(() => {
  const CLE = 'lorcana-compteur', TOURS = 5;
  const $ = id => document.getElementById(id);
  const NOMS = ['Toi', 'Adversaire', 'Joueur 3', 'Joueur 4'], zeros = () => [0, 0, 0, 0];
  const neuf = () => ({ lore: zeros(), parties: zeros(), joueurs: 2, noms: ['', '', '', ''], but: 20, minutes: 50, reste: 50 * 60e3, fin: null, tour: null, retour: true, avant: [], feuille: [], manches: [], encres: [['rubis', 'emeraude'], ['amethyste', 'saphir'], ['ambre', 'acier'], ['emeraude', 'saphir']], premier: null });
  let e = neuf(), verrou = null;
  try { e = { ...e, ...JSON.parse(localStorage.getItem(CLE)) }; } catch { /* stockage bloqué ou illisible : on repart de zéro */ }
  const quatre = (t, defaut) => defaut.map((x, i) => t?.[i] ?? x);   // état enregistré quand le compteur n'avait que 2 joueurs
  e.lore = quatre(e.lore, zeros()); e.parties = quatre(e.parties, zeros()); e.encres = quatre(e.encres, neuf().encres).map(x => [x].flat());   // et une seule encre par joueur
  const nom = i => e.noms[i] || NOMS[i];

  const restant = () => e.fin === null ? e.reste : Math.max(0, e.fin - Date.now());
  // Mode plein écran : le compteur couvre la page. Sur iPhone, où le vrai plein écran n'existe pas, cela suffit.
  function jeu(oui) {
    $('table').classList.toggle('jeu', oui);
    $('plein').textContent = oui ? 'Quitter' : 'Plein écran';
    if (!oui && $('feuille-jeu').open) $('feuille-jeu').close();
    if (oui) document.documentElement.requestFullscreen?.().catch(() => {});
    else if (document.fullscreenElement) document.exitFullscreen();
  }

  // Annonce courte dans la barre du milieu, juste à côté de « Annuler » (après une remise à 0)
  let annonce = null;
  const annoncer = t => { annonce = t ? { t, fin: Date.now() + 8000 } : null; temps(); };
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(e)); } catch { /* navigation privée */ } };
  const noter = quoi => { e.avant.push([[...e.lore], [...e.parties], e.feuille.map(x => ({ ...x })), quoi, e.manches.length]); e.avant = e.avant.slice(-50); };
  /* Feuille de score, comme sur papier : chaque ajout ou retrait, puis le total. Les touches d'un même joueur
     à moins de ENSEMBLE ms d'écart font une seule ligne (trois « + » pour une aventure à 3 Lore = « +3 »). */
  const ENSEMBLE = 4000;
  function inscrire(i, pas) {
    const d = e.feuille.at(-1), maintenant = Date.now();
    if (d && d.j === i && maintenant - d.h < ENSEMBLE) {
      d.d += pas; d.t = e.lore[i]; d.h = maintenant;
      if (d.d === 0) e.feuille.pop();                        // « + » puis « − » : la ligne s'annule
    } else e.feuille.push({ j: i, d: pas, t: e.lore[i], h: maintenant });
  }
  const signe = n => n > 0 ? `+${n}` : `−${-n}`;
  const creer = (balise, props = {}, ...enfants) => { const x = Object.assign(document.createElement(balise), props); x.append(...enfants); return x; };
  const nomDans = (noms, i) => noms[i] || NOMS[i];
  // Tableau d'une feuille : une colonne par joueur, une ligne par ajout ou retrait
  function tableau(lignes, joueurs, noms, recent = false) {   // recent : la dernière ligne en haut
    if (recent) lignes = lignes.toReversed?.() ?? [...lignes].reverse();
    const cols = Array.from({ length: joueurs }, (_, i) => i);
    return creer('div', { className: 'tableau' }, creer('table', { className: `comparatif feuille${recent ? ' recent' : ''}` },
      creer('thead', {}, creer('tr', {}, ...cols.map(i => creer('th', { scope: 'col', textContent: nomDans(noms, i) })))),
      creer('tbody', {}, ...lignes.filter(x => x.j < joueurs).map(x => creer('tr', {}, ...cols.map(i => i !== x.j ? creer('td')
        : creer('td', { className: x.d > 0 ? 'gain' : 'perte' }, creer('strong', { textContent: signe(x.d) }), ` → ${x.t}`)))))));
  }
  // Parties d'une ronde, chacune dans un volet : { g: gagnant ou null, lore, feuille }
  const parties = (manches, joueurs, noms) => manches.map((m, k) => creer('details', {},
    creer('summary', { textContent: `Partie ${k + 1} : ${m.lore.slice(0, joueurs).join(' à ')}, ${m.g !== null ? `gagnée par ${nomDans(noms, m.g)}` : 'sans gagnant compté'}` }),
    m.feuille.some(x => x.j < joueurs) ? tableau(m.feuille, joueurs, noms) : creer('p', { className: 'info', textContent: 'Aucun détail noté.' })));
  let vues = null;                                           // parties déjà affichées : ne pas refermer un volet ouvert à chaque « + »
  function feuille() {
    const vide = !e.feuille.some(x => x.j < e.joueurs), cle = JSON.stringify([e.manches, e.joueurs, e.noms]);
    $('feuille-vide').hidden = !vide;
    $('feuille-partie').replaceChildren(...vide ? [] : [tableau(e.feuille, e.joueurs, e.noms)]);
    if (cle !== vues) { vues = cle; $('feuille-finies').replaceChildren(...parties(e.manches, e.joueurs, e.noms)); }
  }

  /* Dernières rondes : gardées à part de la ronde en cours, dans ce navigateur, la plus récente en tête. */
  const CLE_RONDES = 'lorcana-rondes', GARDEES = 10;
  let rondes = [];
  try { const r = JSON.parse(localStorage.getItem(CLE_RONDES)); if (Array.isArray(r)) rondes = r; } catch { /* illisible : historique vide */ }
  const garderRondes = () => { try { localStorage.setItem(CLE_RONDES, JSON.stringify(rondes)); } catch { /* navigation privée */ } };
  function archiver() {
    const manches = [...e.manches], gagnees = [...e.parties];
    if (e.lore.some(Boolean)) {                              // partie en cours : comptée si un seul joueur a atteint le but
      const finis = e.lore.flatMap((n, i) => n >= e.but && i < e.joueurs ? [i] : []), g = finis.length === 1 ? finis[0] : null;
      if (g !== null) gagnees[g]++;
      manches.push({ g, p: e.premier, lore: [...e.lore], feuille: e.feuille });
    }
    if (!manches.length && !gagnees.some(Boolean)) return;   // rien n'a été joué
    rondes = [{ d: Date.now(), joueurs: e.joueurs, noms: [...e.noms], encres: e.encres.map(x => [...x]), parties: gagnees, manches }, ...rondes].slice(0, GARDEES);
    garderRondes();
  }
  const encreNom = x => document.querySelector(`[name=encre0][value="${x}"]`)?.nextElementSibling.textContent ?? x;
  const listeRondes = () => rondes.map(r => {
    const cols = Array.from({ length: r.joueurs }, (_, i) => i), n = i => nomDans(r.noms, i);
    const score = r.joueurs === 2 ? `${n(0)} ${r.parties[0]} – ${r.parties[1]} ${n(1)}` : cols.map(i => `${n(i)} ${r.parties[i]}`).join(' · ');
    const quand = new Date(r.d).toLocaleString('fr-FR', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
    return creer('li', {}, creer('details', {},
      creer('summary', {}, creer('strong', { textContent: score }), creer('span', { className: 'info', textContent: quand })),
      creer('p', { className: 'info', textContent: cols.map(i => `${n(i)} : ${r.encres[i].map(encreNom).join('/')}`).join(' · ') }),
      ...parties(r.manches, r.joueurs, r.noms)));
  });
  function dessinerRondes() {
    $('rondes-liste').replaceChildren(...listeRondes());
    $('rondes-vide').hidden = rondes.length > 0;
    $('rondes-effacer').hidden = !rondes.length;
  }
  // La même chose par-dessus le plein écran, sans le quitter
  function ouvrirFeuille() {
    const bloc = (titre, ...contenu) => contenu.length ? [creer('h3', { textContent: titre }), ...contenu] : [];
    $('feuille-jeu-corps').replaceChildren(
      creer('p', { className: 'score-actuel' }, ...Array.from({ length: e.joueurs }, (_, i) => creer('span', {}, creer('strong', { textContent: e.lore[i] }), nom(i)))),
      ...bloc('Partie en cours, du plus récent au plus ancien', e.feuille.some(x => x.j < e.joueurs) ? tableau(e.feuille, e.joueurs, e.noms, true) : creer('p', { className: 'info', textContent: "Rien pour l'instant." })),
      ...bloc('Parties finies de cette ronde', ...parties(e.manches, e.joueurs, e.noms)),
      ...bloc('Dernières rondes', ...rondes.length ? [creer('ul', { className: 'rondes' }, ...listeRondes())] : []));
    $('feuille-jeu').showModal(); Lorcana.retour($('feuille-jeu')); $('feuille-jeu').scrollTop = 0;
  }

  // Empêche l'écran de s'éteindre pendant que le minuteur tourne (si le navigateur le permet)
  async function veiller() {
    if (e.fin !== null && !verrou && document.visibilityState === 'visible') {
      try { verrou = await navigator.wakeLock?.request('screen') ?? null; verrou?.addEventListener('release', () => { verrou = null; }); } catch { /* refusé : sans gravité */ }
    } else if (e.fin === null) verrou?.release();
  }

  function temps() {
    if (e.fin !== null && restant() === 0) {                 // fin du temps : début des 5 derniers tours
      e.fin = null; e.reste = 0; e.tour = 0; document.dispatchEvent(new CustomEvent('son', { detail: 'cloche' })); if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.([400, 200, 400]); garder(); veiller(); }
    const s = Math.ceil(restant() / 1000);
    $('temps').textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    $('marche').textContent = e.fin !== null ? 'Pause' : e.reste < e.minutes * 60e3 ? 'Reprendre' : 'Démarrer';
    $('marche').hidden = e.tour !== null;
    $('tour').hidden = e.tour === null || e.tour > TOURS;
    $('tour').textContent = e.tour === TOURS ? 'Finir la ronde' : 'Tour suivant';
    const haut = Math.max(...e.parties), premiers = e.parties.flatMap((n, i) => n === haut && i < e.joueurs ? [i] : []);
    if (annonce && Date.now() > annonce.fin) annonce = null;
    const consigne = annonce ? annonce.t : e.tour === null ? (e.premier === null || e.lore.some(Boolean) ? '' : `Premier joueur : ${nom(e.premier)}`) : e.tour === 0 ? 'Temps écoulé : finis ce tour, puis 5 tours.'
      : e.tour <= TOURS ? `Tour ${e.tour} sur ${TOURS}`
      : `Ronde terminée : ${premiers.length > 1 ? 'match nul' : `victoire de ${nom(premiers[0])}`}.`;
    if ($('consigne').textContent !== consigne) $('consigne').textContent = consigne;   // évite de répéter l'annonce vocale
  }

  function dessiner() {
    $('table').dataset.joueurs = e.joueurs;
    e.lore.forEach((n, i) => {
      const bloc = $(`joueur${i}`), gagne = n >= e.but;
      // Victoire : une gerbe d'encre aux couleurs du joueur (seulement au moment où il atteint le but, pas en rechargeant la page)
      if (gagne && bloc.dataset.gagne === '' && typeof Magie !== 'undefined') {
        const r = bloc.getBoundingClientRect(), [a, b = a] = e.encres[i], s = getComputedStyle(document.body);
        const couleurs = [s.getPropertyValue(`--n-${a}`).trim(), s.getPropertyValue(`--n-${b}`).trim(), '#ffc24a', '#ffffff'];
        for (const k of [0, 1, 2]) setTimeout(() => Magie.gerbe(r.left + r.width * (0.3 + 0.2 * k), r.top + r.height * 0.45, { n: 40, force: 340, grand: 1.5, couleurs }), k * 180);
      }
      bloc.dataset.gagne = gagne ? '1' : '';
      const nombre = bloc.querySelector('output'), parties = bloc.querySelector('.parties');
      bloc.className = `joueur${(i === 1 || i === 2) && e.retour ? ' retour' : ''}`;
      bloc.hidden = i >= e.joueurs;
      const [a, b = a] = e.encres[i];
      for (const [k, v] of [['--f1', `f-${a}`], ['--f2', `f-${b}`], ['--n1', `n-${a}`], ['--n2', `n-${b}`]]) bloc.style.setProperty(k, `var(--${v})`);
      for (const x of document.querySelectorAll(`[data-joueur="${i}"]`)) x.hidden = i >= e.joueurs;
      bloc.querySelector('h2').textContent = nom(i);
      bloc.setAttribute('aria-label', nom(i));
      bloc.querySelector('[data-pas="1"]').setAttribute('aria-label', `Ajouter 1 Lore, ${nom(i)}`);
      bloc.querySelector('[data-pas="-1"]').setAttribute('aria-label', `Retirer 1 Lore, ${nom(i)}`);
      nombre.setAttribute('aria-label', `Lore, ${nom(i)}`);
      if (document.activeElement !== $(`nom${i}`)) $(`nom${i}`).value = e.noms[i];
      bloc.style.setProperty('--plein', Math.min(100, n / e.but * 100));   // hauteur de l'encre
      if (nombre.textContent !== String(n)) {
        nombre.textContent = n;
        nombre.classList.remove('bond'); void nombre.offsetWidth; nombre.classList.add('bond');   // relance l'animation
      }
      parties.setAttribute('aria-label', `Parties gagnées : ${e.parties[i]}`);
      parties.querySelectorAll('svg').forEach((etoile, k) => etoile.classList.toggle('gagnee', k < e.parties[i]));
      for (const x of document.querySelectorAll(`[name=encre${i}]`)) x.checked = e.encres[i].includes(x.value);
      bloc.querySelector('[data-pas="-1"]').disabled = n === 0;
      bloc.querySelector('.compter').hidden = !gagne;
      const dernier = e.feuille.findLast(x => x.j === i);   // dernier ajout de ce joueur, visible même en plein écran
      bloc.querySelector('.ecart').textContent = dernier ? `dernier : ${signe(dernier.d)}` : '';
    });
    feuille();
    $('joueurs').value = e.joueurs;
    $('retour').checked = e.retour;
    $('but').value = e.but; $('minutes').value = e.minutes;
    const quoi = e.avant.at(-1)?.[3];                         // ce que « Annuler » va défaire, écrit sur le bouton
    $('annuler').disabled = !e.avant.length;
    $('annuler').querySelector('small').textContent = quoi ?? '';   // sous « Annuler » : la largeur du bouton ne change jamais
    temps(); garder();
  }

  $('table').addEventListener('click', ev => {
    const b = ev.target.closest('button'), bloc = ev.target.closest('.joueur');
    if (!b) return;
    if (bloc) {
      const i = Number(bloc.id.at(-1));
      noter(b.dataset.pas ? `${signe(Number(b.dataset.pas))} ${nom(i)}` : 'la victoire');
      if (b.dataset.pas) {
        const avant = e.lore[i];
        e.lore[i] = Math.max(0, e.lore[i] + Number(b.dataset.pas));
        if (e.lore[i] !== avant) { inscrire(i, e.lore[i] - avant); document.dispatchEvent(new CustomEvent('son', { detail: e.lore[i] >= e.but && avant < e.but ? 'victoire' : e.lore[i] > avant ? 'lore' : 'moins' })); }
      }
      else { e.parties[i]++; e.manches.push({ g: i, p: e.premier, lore: [...e.lore], feuille: e.feuille }); e.lore = zeros(); e.feuille = []; e.premier = null; }
    } else if (b.id === 'marche') {
      if (e.fin === null) e.fin = Date.now() + e.reste; else { e.reste = restant(); e.fin = null; }
      veiller();
    } else if (b.id === 'tour') e.tour++;
    else if (b.id === 'annuler') { const [l, p, f = [], , m = e.manches.length] = e.avant.pop(); e.manches = e.manches.slice(0, m); e.lore = quatre(l, zeros()); e.parties = quatre(p, zeros()); e.feuille = f; annoncer(''); }
    else if (b.id === 'voir-feuille') { ouvrirFeuille(); return; }
    else if (b.id === 'plein') { jeu(!$('table').classList.contains('jeu')); return; }
    dessiner();
  });
  $('reglages').addEventListener('click', ev => {
    if (ev.target.id === 'partie') {
      if (!e.lore.some(Boolean)) return;
      noter('la remise à 0'); e.manches.push({ g: null, lore: [...e.lore], feuille: e.feuille }); e.lore = zeros(); e.feuille = [];
      annoncer('Lore remise à 0 : « Annuler » la rétablit.');
      $('table').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
    else if (ev.target.id === 'sort') {
      tirage(Array.from({ length: e.joueurs }, (_, i) => ({ nom: nom(i), encres: e.encres[i] })), i => { e.premier = i; dessiner(); });
      return;
    }
    else if (ev.target.id === 'ronde') {
      if (e.fin !== null || e.lore.some(Boolean) || e.parties.some(Boolean)) $('confirmer').showModal();
      else ronde();
      return;
    }
    else return;
    dessiner();
  });
  // Nouvelle ronde : scores, étoiles et minuteur à zéro ; les noms, encres et réglages restent
  function ronde() {
    archiver(); dessinerRondes();
    e = { ...neuf(), but: e.but, minutes: e.minutes, reste: e.minutes * 60e3, retour: e.retour, encres: e.encres, joueurs: e.joueurs, noms: e.noms };
    annoncer(''); veiller(); dessiner();
  }
  $('confirmer').addEventListener('close', () => { if ($('confirmer').returnValue === 'oui') ronde(); });
  $('rondes-effacer').addEventListener('click', () => $('confirmer-effacer').showModal());
  $('confirmer-effacer').addEventListener('close', () => { if ($('confirmer-effacer').returnValue === 'oui') { rondes = []; garderRondes(); dessinerRondes(); } });
  for (const d of [$('confirmer'), $('confirmer-effacer')]) d.addEventListener('cancel', () => { d.returnValue = ''; });   // Échap = non, même après un « oui » précédent
  $('reglages').addEventListener('change', ev => {
    if (ev.target.name?.startsWith('encre')) {              // deux encres au plus (trois à plusieurs, format Coconut) : la suivante remplace la plus ancienne
      const i = ev.target.name.at(-1), autres = e.encres[i].filter(x => x !== ev.target.value);
      e.encres[i] = ev.target.checked ? [...autres, ev.target.value].slice(e.joueurs > 2 ? -3 : -2) : autres.length ? autres : e.encres[i];
    }
    if (ev.target.id === 'joueurs') { e.joueurs = Number(ev.target.value); e.premier = null; if (e.joueurs === 2) e.encres = e.encres.map(x => x.slice(0, 2)); }
    if (ev.target.id === 'retour') e.retour = ev.target.checked;
    if (ev.target.id === 'but') e.but = Number(ev.target.value);
    if (ev.target.id === 'minutes') {                        // garde le temps déjà écoulé
      const ecart = (Number(ev.target.value) - e.minutes) * 60e3;
      e.minutes = Number(ev.target.value);
      if (e.tour === null) { if (e.fin !== null) e.fin += ecart; else e.reste = Math.max(0, e.reste + ecart); }
    }
    dessiner();
  });
  $('reglages').addEventListener('input', ev => {
    if (ev.target.id.startsWith('nom')) { e.noms[ev.target.id.at(-1)] = ev.target.value.trim(); dessiner(); }
  });
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) jeu(false); });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && !$('feuille-jeu').open && $('table').classList.contains('jeu')) jeu(false); });
  document.addEventListener('visibilitychange', () => { veiller(); temps(); });
  if (new URLSearchParams(location.search).has('coconut') && !e.lore.some(Boolean) && !e.manches.length) { e.but = 25; if (e.joueurs === 2) e.joueurs = 4; garder(); }   // compteur.html?coconut
  setInterval(temps, 250);
  veiller(); dessiner(); dessinerRondes();
})();
