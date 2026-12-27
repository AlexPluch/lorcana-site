// Recherche de cartes : tout se passe dans le navigateur, à partir de cartes.json.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const PAR_PAGE = innerWidth < 700 ? 24 : 60;
  const form = document.getElementById('filtres'), grille = document.getElementById('resultats');
  const compte = document.getElementById('compte'), plus = document.getElementById('plus'), effacer = document.getElementById('effacer');
  const { plat, collection, deck } = Lorcana;
  // Filtres rangés sous « Plus de filtres » : repliés sur téléphone, ouverts sur grand écran ou s'ils servent déjà.
  const SECONDS = new Set(['type', 'mot', 'min', 'max', 'set', 'rarete', 'tri', 'core', 'encrable', 'possede', 'deck', 'jouee']);
  const plusFiltres = document.getElementById('plus-filtres'), nbFiltres = document.getElementById('nb-filtres');

  let base;
  try {
    base = await Lorcana.charger(form.dataset.source);
  } catch {
    compte.textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  // Listes du site qui jouent chaque carte (même fichier que la fiche d'une carte) : filtre « Jouées » et tri « Plus jouées »
  let jouees = {};
  try { jouees = await fetch(document.querySelector('meta[name="jouees"]').content).then(r => r.json()); } catch { /* hors ligne sans copie : filtre sans effet */ }
  const nbListes = c => jouees[c.cle]?.length ?? 0;
  // Le texte cherché n'est préparé qu'à la première recherche : la page s'affiche sans attendre les 2 784 cartes.
  let indexe = false;
  const indexer = () => { if (indexe) return; indexe = true; for (const c of base.cartes) {
    c.noms = plat(`${c.nom} ${c.en}`);
    c.index = plat([c.nom, c.en, c.texte, c.univers, c.type, ...c.sous, ...c.encres, ...c.imp.map(Lorcana.numero)].join(' '));
  } };

  // « 82/204 », « 12/P3 » ou « /D23 » : montrer la version qui porte ce numéro. Avec un numéro devant la barre, « 2/204 » ne trouve pas « 82/204 ».
  const porte = (i, p) => { const n = plat(Lorcana.numero(i)); return /^\d/.test(p) ? n.startsWith(p) : n.includes(p); };
  let promo = '';
  // Rareté : une carte existe souvent en plusieurs raretés. On montre la version qui répond aux filtres ; les promos n'ont pas de rang.
  const RANGS = ['Spécial', 'Commune', 'Inhabituelle', 'Rare', 'Très Rare', 'Légendaire', 'Épique', 'Enchantée', 'Iconique'];
  // Tri par numéro : le chapitre le plus récent d'abord (l'ordre du menu), puis les quêtes, puis les promos par série
  const chapitres = [...form.elements.set.options].map(o => o.value);
  const serie = i => i.promo ? `z${i.promo}` : String(chapitres.indexOf(i.set)).padStart(3, '0');
  const parNumero = (a, b) => serie(a).localeCompare(serie(b), 'fr', { numeric: true }) || (a.num ?? 999) - (b.num ?? 999);
  const rang = i => RANGS.indexOf(i.rarete);
  let vues = new Map(), parRarete = false, parNum = false;
  const version = c => vues.get(c) ?? 0, prix = c => { const i = c.imp[version(c)]; return parRarete || parNum ? i.prix ?? i.foil : c.prix; };
  let trouvees = [], affichees = 0, construire = false;

  // Barre du deck en construction, en bas de l'écran
  const barre = document.getElementById('mondeck'), parNom = new Map();
  const nommer = () => { if (parNom.size) return; for (const c of base.cartes) for (const n of c.homonyme ? [c.en] : [c.nom, c.en]) parNom.set(deck.serrer(n), c); };
  function bilan() {
    barre.hidden = !construire;
    if (!construire) return;
    nommer();
    let total = 0;
    const encres = new Set();
    for (const t of deck.lire().split('\n')) {
      const l = deck.ligne(t), c = parNom.get(deck.serrer(l.nom)) ?? parNom.get(deck.serrer(l.court));
      if (!c) continue;
      total += l.q ?? 1;
      for (const x of c.encres) encres.add(x);
    }
    barre.querySelector('strong').textContent = `${total} carte${total > 1 ? 's' : ''} sur 60`;
    barre.querySelector('span').textContent = encres.size ? `${[...encres].join(', ')}${encres.size > 2 ? ' : 2 encres au maximum' : ''}` : 'Touche + sous une carte';
  }
  document.addEventListener('deck', bilan);

  function filtrer() {
    const f = new FormData(form);
    construire = !!f.get('deck');
    bilan();
    const encres = f.getAll('encre');
    const mots = plat(f.get('q')).split(' ').filter(Boolean);
    if (mots.length) indexer();
    const type = f.get('type'), set = f.get('set'), mot = f.get('mot'), rarete = f.get('rarete'), tri = f.get('tri');
    const min = f.get('min') === '' ? -Infinity : Number(f.get('min')), max = f.get('max') === '' ? Infinity : Number(f.get('max'));
    const tout = collection.lire();
    promo = mots.find(m => m.includes('/')) ?? '';
    parRarete = !!rarete || tri === 'rare' || tri === 'commune';
    parNum = tri === 'numero' || /^\d+\/\w/.test(promo);
    vues = new Map();
    const convient = c => {                                    // une même version doit répondre au chapitre, à la rareté et au code promo
      const bonnes = c.imp.flatMap((i, n) => (!set || i.set === set) && (!rarete || i.rarete === rarete) && (!promo || porte(i, promo)) ? [n] : []);
      if (!bonnes.length) return promo && !/^\d+\/\w/.test(promo) && !set && !rarete;     // « / » peut aussi venir du texte d'une carte
      vues.set(c, tri === 'rare' ? bonnes.reduce((a, b) => rang(c.imp[b]) > rang(c.imp[a]) ? b : a)
        : tri === 'numero' ? bonnes.reduce((a, b) => parNumero(c.imp[b], c.imp[a]) < 0 ? b : a) : bonnes[0]);
      return true;
    };
    trouvees = base.cartes.filter(c =>
      mots.every(m => c.index.includes(m)) &&
      (!encres.length || (c.encres.length > 0 && c.encres.every(x => encres.includes(x)))) &&
      (!type || (type === 'Chanson' ? c.sous.includes('Chanson') : c.type === type)) &&
      c.cout >= min && c.cout <= max &&
      (!mot || c.mots.includes(mot)) &&
      convient(c) &&
      (!f.get('core') || c.core) && (!f.get('encrable') || c.encrable) && (!f.get('jouee') || nbListes(c) > 0) &&
      (!f.get('possede') || collection.total(c, tout) > 0));
    const dansNom = c => mots.length > 0 && mots.every(m => c.noms.includes(m));
    if (tri === 'nom') trouvees.sort((a, b) => a.nom.localeCompare(b.nom, 'fr'));
    else if (tri === 'numero') trouvees.sort((a, b) => parNumero(a.imp[version(a)], b.imp[version(b)]));
    else if (tri === 'cher') trouvees.sort((a, b) => (prix(b) ?? -1) - (prix(a) ?? -1));
    else if (tri === 'prix') trouvees.sort((a, b) => (prix(a) ?? Infinity) - (prix(b) ?? Infinity));
    else if (tri === 'rare') trouvees.sort((a, b) => rang(b.imp[version(b)]) - rang(a.imp[version(a)]));
    else if (tri === 'jouees') trouvees.sort((a, b) => nbListes(b) - nbListes(a));
    else if (tri === 'commune') trouvees.sort((a, b) => (rang(a.imp[version(a)]) || 99) - (rang(b.imp[version(b)]) || 99));   // promos à la fin
    else trouvees.sort((a, b) => dansNom(b) - dansNom(a));   // tri stable : le coût reste l'ordre secondaire

    // L'adresse garde les filtres : on peut partager une recherche ou revenir en arrière
    const params = new URLSearchParams([...f].filter(([, v]) => v !== ''));
    history.replaceState(null, '', params.size ? `?${params}` : location.pathname);
    effacer.hidden = !params.size;
    const actifs = [...params.keys()].filter(k => SECONDS.has(k)).length;
    nbFiltres.textContent = actifs ? ` (${actifs} actif${actifs > 1 ? 's' : ''})` : '';
    compte.textContent = trouvees.length ? `${trouvees.length.toLocaleString('fr-FR')} carte${trouvees.length > 1 ? 's' : ''}` : 'Aucune carte ne correspond à ces filtres.';
    grille.replaceChildren();
    grille.dataset.pret = '';                                  // les cartes écrites dans la page par site.py ont été remplacées
    affichees = 0;
    suite();
  }

  function suite() {
    const { creer } = Lorcana, tout = collection.lire();
    grille.append(...trouvees.slice(affichees, affichees + PAR_PAGE).map((c, n) => {
      const i = affichees + n, jai = collection.total(c, tout);
      const b = creer('button', { type: 'button', className: 'carte' },
        creer('span', { className: 'visuel' }, creer('img', { loading: i < 4 ? 'eager' : 'lazy', fetchPriority: i < 2 ? 'high' : 'auto', width: 367, height: 512, alt: '', src: base.images + c.imp[version(c)].mini })),
        creer('span', { className: 'nom', textContent: c.nom }),
        creer('span', { className: 'info', textContent: `${parNum ? Lorcana.numero(c.imp[version(c)]) || 'Sans numéro' : parRarete ? c.imp[version(c)].rarete.replace('Spécial', 'Promo') : `Coût ${c.cout}`}, ${Lorcana.euros(prix(c))}`
          + (form.elements.tri.value === 'jouees' && nbListes(c) ? `, dans ${nbListes(c)} liste${nbListes(c) > 1 ? 's' : ''}` : '') }),
        jai ? creer('span', { className: 'manque', textContent: `Tu en as ${jai}` }) : null);
      b.addEventListener('click', () => Lorcana.ouvrir(trouvees, i, version(trouvees[i])));
      return creer('li', {}, b, construire ? Lorcana.auDeck(c) : null);
    }));
    affichees = Math.min(affichees + PAR_PAGE, trouvees.length);
    plus.hidden = affichees >= trouvees.length;
  }

  for (const [nom, valeur] of new URLSearchParams(location.search)) {
    for (const champ of form.querySelectorAll(`[name="${CSS.escape(nom)}"]`)) {
      if (champ.type === 'checkbox') champ.checked ||= champ.value === valeur;
      else champ.value = valeur;
    }
  }
  plusFiltres.open = matchMedia('(min-width: 900px)').matches || [...new URLSearchParams(location.search).keys()].some(k => SECONDS.has(k));
  let attente;
  form.addEventListener('input', ev => {
    clearTimeout(attente);
    attente = setTimeout(filtrer, ev.target.type === 'search' ? 150 : 0);
  });
  form.addEventListener('submit', ev => { ev.preventDefault(); filtrer(); });
  plus.addEventListener('click', suite);
  effacer.addEventListener('click', () => { form.reset(); filtrer(); form.elements.q.focus(); });
  if (location.hash === '#q') form.elements.q.focus();   // touche « / » depuis une autre page
  // Lien direct vers une carte : cartes.html?carte=<clé> (lu avant filtrer(), qui réécrit l'adresse)
  const demandee = new URLSearchParams(location.search).get('carte');
  filtrer();
  const n = demandee ? base.cartes.findIndex(c => c.cle === demandee) : -1;
  if (n >= 0) Lorcana.ouvrir(base.cartes, n);
})();
