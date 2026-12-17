// Recherche de cartes : tout se passe dans le navigateur, à partir de cartes.json.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const PAR_PAGE = 60;
  const form = document.getElementById('filtres'), grille = document.getElementById('resultats');
  const compte = document.getElementById('compte'), plus = document.getElementById('plus'), effacer = document.getElementById('effacer');
  // « Émeraude » et « emeraude », « cœur » et « coeur » doivent se trouver pareil
  const plat = t => t.toLowerCase().replaceAll('œ', 'oe').replaceAll('æ', 'ae').replaceAll('’', "'").normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ');

  let base;
  try {
    const r = await fetch(form.dataset.source);
    if (!r.ok) throw new Error(r.status);
    base = await r.json();
  } catch {
    compte.textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  Lorcana.configurer(base);
  for (const c of base.cartes) {
    c.noms = plat(`${c.nom} ${c.en}`);
    c.index = plat([c.nom, c.en, c.texte, c.univers, c.type, ...c.sous, ...c.encres].join(' '));
  }

  let trouvees = [], affichees = 0;

  function filtrer() {
    const f = new FormData(form), encres = f.getAll('encre');
    const mots = plat(f.get('q')).split(' ').filter(Boolean);
    const type = f.get('type'), set = f.get('set'), mot = f.get('mot');
    const min = f.get('min') === '' ? -Infinity : Number(f.get('min')), max = f.get('max') === '' ? Infinity : Number(f.get('max'));
    trouvees = base.cartes.filter(c =>
      mots.every(m => c.index.includes(m)) &&
      (!encres.length || (c.encres.length > 0 && c.encres.every(x => encres.includes(x)))) &&
      (!type || (type === 'Chanson' ? c.sous.includes('Chanson') : c.type === type)) &&
      c.cout >= min && c.cout <= max &&
      (!mot || c.mots.includes(mot)) &&
      (!set || c.imp.some(i => i.set === set)) &&
      (!f.get('core') || c.core) && (!f.get('encrable') || c.encrable));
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
    const { creer } = Lorcana;
    grille.append(...trouvees.slice(affichees, affichees + PAR_PAGE).map((c, n) => {
      const i = affichees + n;
      const b = creer('button', { type: 'button', className: 'carte' },
        creer('span', { className: 'visuel' }, creer('img', { loading: 'lazy', width: 367, height: 512, alt: '', src: base.images + c.imp[0].mini })),
        creer('span', { className: 'nom', textContent: c.nom }),
        creer('span', { className: 'info', textContent: `Coût ${c.cout}, ${Lorcana.euros(c.prix)}` }));
      b.addEventListener('click', () => Lorcana.ouvrir(trouvees, i));
      return creer('li', {}, b);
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
