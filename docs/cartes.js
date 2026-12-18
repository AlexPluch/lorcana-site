// Recherche de cartes : tout se passe dans le navigateur, à partir de cartes.json.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const PAR_PAGE = 60;
  const form = document.getElementById('filtres'), grille = document.getElementById('resultats');
  const compte = document.getElementById('compte'), plus = document.getElementById('plus'), effacer = document.getElementById('effacer');
  const { plat, collection, deck } = Lorcana;

  let base;
  try {
    base = await Lorcana.charger(form.dataset.source);
  } catch {
    compte.textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  for (const c of base.cartes) {
    c.noms = plat(`${c.nom} ${c.en}`);
    c.index = plat([c.nom, c.en, c.texte, c.univers, c.type, ...c.sous, ...c.encres, ...c.imp.filter(i => i.promo).map(i => `${i.num}/${i.promo}`)].join(' '));
  }

  // « 12/P3 » ou « /D23 » : montrer la version promo, pas la version normale
  let promo = '';
  const version = c => promo ? Math.max(0, c.imp.findIndex(i => i.promo && plat(`${i.num}/${i.promo}`).includes(promo))) : 0;
  let trouvees = [], affichees = 0, construire = false;

  // Barre du deck en construction, en bas de l'écran
  const barre = document.getElementById('mondeck'), parNom = new Map();
  for (const c of base.cartes) for (const n of c.homonyme ? [c.en] : [c.nom, c.en]) parNom.set(deck.serrer(n), c);
  function bilan() {
    barre.hidden = !construire;
    if (!construire) return;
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
    const type = f.get('type'), set = f.get('set'), mot = f.get('mot');
    const min = f.get('min') === '' ? -Infinity : Number(f.get('min')), max = f.get('max') === '' ? Infinity : Number(f.get('max'));
    const tout = collection.lire();
    promo = mots.find(m => m.includes('/')) ?? '';
    trouvees = base.cartes.filter(c =>
      mots.every(m => c.index.includes(m)) &&
      (!encres.length || (c.encres.length > 0 && c.encres.every(x => encres.includes(x)))) &&
      (!type || (type === 'Chanson' ? c.sous.includes('Chanson') : c.type === type)) &&
      c.cout >= min && c.cout <= max &&
      (!mot || c.mots.includes(mot)) &&
      (!set || c.imp.some(i => i.set === set)) &&
      (!f.get('core') || c.core) && (!f.get('encrable') || c.encrable) &&
      (!f.get('possede') || collection.total(c, tout) > 0));
    const tri = f.get('tri'), dansNom = c => mots.length > 0 && mots.every(m => c.noms.includes(m));
    if (tri === 'nom') trouvees.sort((a, b) => a.nom.localeCompare(b.nom, 'fr'));
    else if (tri === 'cher') trouvees.sort((a, b) => (b.prix ?? -1) - (a.prix ?? -1));
    else if (tri === 'prix') trouvees.sort((a, b) => (a.prix ?? Infinity) - (b.prix ?? Infinity));
    else trouvees.sort((a, b) => dansNom(b) - dansNom(a));   // tri stable : le coût reste l'ordre secondaire

    // L'adresse garde les filtres : on peut partager une recherche ou revenir en arrière
    const params = new URLSearchParams([...f].filter(([, v]) => v !== ''));
    history.replaceState(null, '', params.size ? `?${params}` : location.pathname);
    effacer.hidden = !params.size;
    compte.textContent = trouvees.length ? `${trouvees.length.toLocaleString('fr-FR')} carte${trouvees.length > 1 ? 's' : ''}` : 'Aucune carte ne correspond à ces filtres.';
    grille.replaceChildren();
    affichees = 0;
    suite();
  }

  function suite() {
    const { creer } = Lorcana, tout = collection.lire();
    grille.append(...trouvees.slice(affichees, affichees + PAR_PAGE).map((c, n) => {
      const i = affichees + n, jai = collection.total(c, tout);
      const b = creer('button', { type: 'button', className: 'carte' },
        creer('span', { className: 'visuel' }, creer('img', { loading: 'lazy', width: 367, height: 512, alt: '', src: base.images + c.imp[version(c)].mini })),
        creer('span', { className: 'nom', textContent: c.nom }),
        creer('span', { className: 'info', textContent: `Coût ${c.cout}, ${Lorcana.euros(c.prix)}` }),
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
  let attente;
  form.addEventListener('input', ev => {
    clearTimeout(attente);
    attente = setTimeout(filtrer, ev.target.type === 'search' ? 150 : 0);
  });
  form.addEventListener('submit', ev => { ev.preventDefault(); filtrer(); });
  plus.addEventListener('click', suite);
  effacer.addEventListener('click', () => { form.reset(); filtrer(); form.elements.q.focus(); });
  filtrer();
})();
