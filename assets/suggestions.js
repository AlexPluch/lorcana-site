// Suggestions de cartes, avec leur visuel, dès les premières lettres : champ de l'accueil, page Cartes (input[data-cartes])
// et recherche dans tout le site (recherche.js se sert de Lorcana.trouver). Tout se passe dans le navigateur.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const { creer, plat } = Lorcana, NB = 8;
  let pret = null;

  // cartes.json n'est demandé qu'au premier usage ; jouees.json départage les cartes : les plus jouées d'abord
  const charger = () => pret ??= Promise.all([
    Lorcana.charger(document.querySelector('meta[name="cartes"]').content),
    fetch(document.querySelector('meta[name="jouees"]').content).then(r => r.ok ? r.json() : {}).catch(() => ({})),
  ]).then(([base, jouees]) => ({ base, liste: base.cartes.map(c => {
    const fr = plat(c.nom), en = plat(c.en);
    return { c, fr, en, langues: [fr, en].map(n => n.split(/[^\p{L}\p{N}]+/u)), numeros: c.imp.map(i => plat(Lorcana.numero(i))), poids: (c.core ? 1000 : 0) + (jouees[c.cle]?.length ?? 0) };
  }) })).catch(err => { pret = null; throw err; });   // réseau coupé : on réessaiera à la prochaine lettre

  // Chaque mot tapé doit commencer un mot du nom français, ou du nom anglais ; « 82/204 » cherche le numéro.
  async function trouver(q) {
    const { base, liste } = await charger(), t = plat(q).trim(), mots = t.split(/[^\p{L}\p{N}]+/u).filter(Boolean);
    if (t.length < 2 || !mots.length) return { base, cartes: [] };
    const cartes = liste.map(x => {
      if (/^\d+\/\w*$/.test(t)) return { x, note: x.numeros.some(n => n.startsWith(t)) ? 1 : 0 };
      return { x, note: x.fr.startsWith(t) ? 4 : x.en.startsWith(t) ? 3 : x.langues.some(l => mots.every(m => l.some(n => n.startsWith(m)))) ? 2
        : t.length > 2 && (x.fr.includes(t) || x.en.includes(t)) ? 1 : 0 };
    }).filter(r => r.note).sort((a, b) => b.note - a.note || b.x.poids - a.x.poids || a.x.c.cout - b.x.c.cout).map(r => r.x.c);
    return { base, cartes };
  }

  // Le début de mot tapé, en gras
  function surligner(nom, q) {
    const mots = plat(q).split(/[^\p{L}\p{N}]+/u).filter(Boolean);
    return nom.split(/([^\p{L}\p{N}]+)/u).map(b => {
      const m = mots.filter(x => plat(b).startsWith(x)).sort((x, y) => y.length - x.length)[0];
      return m ? creer('span', {}, creer('b', { textContent: b.slice(0, m.length) }), b.slice(m.length)) : b;
    });
  }
  // Le numéro tapé peut être celui d'une autre version de la carte : montrer celle-là
  const version = (c, q) => Math.max(0, /^\d+\/\w*$/.test(q.trim()) ? c.imp.findIndex(i => plat(Lorcana.numero(i)).startsWith(plat(q.trim()))) : 0);
  function ligne(base, c, q) {
    const i = c.imp[version(c, q)];
    return [creer('img', { src: base.images + (i.mini ?? i.img), alt: '', width: 367, height: 512, decoding: 'async' }),
      creer('span', { className: 'quoi' }, creer('span', { className: 'titre' }, ...surligner(c.nom, q)),
        c.en !== c.nom ? creer('span', { className: 'vo', lang: 'en' }, ...surligner(c.en, q)) : '',
        creer('span', { className: 'infos', textContent: [c.encres.join(' / '), `coût ${c.cout}`, i.prix ?? c.prix ? Lorcana.euros(i.prix ?? c.prix) : ''].filter(Boolean).join(' · ') }))];
  }
  Object.assign(Lorcana, { trouver, ligneCarte: ligne, ouvrirTrouvee: (cartes, c, q) => Lorcana.ouvrir(cartes, cartes.indexOf(c), version(c, q)) });

  for (const champ of document.querySelectorAll('input[data-cartes]')) {
    const liste = creer('ul', { id: `${champ.id}-suggestions`, className: 'suggestions', hidden: true }), etat = creer('span', { className: 'invisible' });
    liste.setAttribute('role', 'listbox'); liste.setAttribute('aria-label', 'Cartes proposées'); etat.setAttribute('role', 'status');
    champ.after(etat); document.body.append(liste);            // dans <body> : le bandeau coloré coupe ce qui dépasse
    const placer = () => {
      const r = champ.getBoundingClientRect(), bord = Math.min(16, r.left), large = Math.min(Math.max(r.width, 420), innerWidth - 2 * bord);
      Object.assign(liste.style, { top: `${r.bottom + scrollY + 6}px`, left: `${Math.min(r.left, innerWidth - bord - large) + scrollX}px`, width: `${large}px` });
    };
    addEventListener('resize', () => { if (!liste.hidden) placer(); });
    for (const [a, v] of [['role', 'combobox'], ['aria-autocomplete', 'list'], ['aria-expanded', 'false'], ['aria-controls', liste.id], ['autocomplete', 'off']]) champ.setAttribute(a, v);
    let actif = -1, demande = 0;
    const choix = () => [...liste.children];
    const viser = n => {
      actif = n;
      choix().forEach((li, k) => li.setAttribute('aria-selected', k === n));
      if (n < 0) champ.removeAttribute('aria-activedescendant');
      else { champ.setAttribute('aria-activedescendant', choix()[n].id); choix()[n].scrollIntoView({ block: 'nearest' }); }
    };
    const fermer = () => { demande++; liste.hidden = true; champ.setAttribute('aria-expanded', 'false'); viser(-1); };
    async function proposer() {
      const q = champ.value, n = ++demande;
      if (q.trim().length < 2) { fermer(); etat.textContent = ''; return; }
      let r;
      try { r = await trouver(q); } catch { return; }            // hors ligne : la recherche normale reste là
      if (n !== demande || document.activeElement !== champ) return;   // une lettre de plus est arrivée, ou le champ a été quitté
      if (!r.cartes.length) { fermer(); etat.textContent = 'Aucun nom de carte ne correspond.'; return; }
      const option = (k, props, ...contenu) => { const li = creer('li', { id: `${liste.id}-${k}`, ...props }, ...contenu); li.setAttribute('role', 'option'); li.setAttribute('aria-selected', 'false'); return li; };
      liste.replaceChildren(...r.cartes.slice(0, NB).map((c, k) => {
        const li = option(k, { className: 'carte-trouvee' }, ...ligne(r.base, c, q));
        li.addEventListener('click', () => { fermer(); Lorcana.ouvrirTrouvee(r.cartes, c, q); });
        return li;
      }));
      if (r.cartes.length > NB) {
        const toutes = option(NB, { className: 'toutes', textContent: `Voir les ${r.cartes.length} cartes` });
        toutes.addEventListener('click', () => { fermer(); champ.form.requestSubmit(); champ.blur(); });
        liste.append(toutes);
      }
      placer(); liste.hidden = false; liste.scrollTop = 0; champ.setAttribute('aria-expanded', 'true'); viser(-1);
      etat.textContent = `${r.cartes.length} carte${r.cartes.length > 1 ? 's' : ''}, flèches pour choisir.`;
    }
    champ.addEventListener('focus', () => { charger().catch(() => {}); }, { once: true });   // les données arrivent pendant la frappe
    champ.addEventListener('input', proposer);
    champ.addEventListener('click', () => { if (liste.hidden) proposer(); });
    champ.addEventListener('blur', fermer);
    liste.addEventListener('pointerdown', ev => { if (ev.pointerType === 'mouse') ev.preventDefault(); });   // garder le champ actif pendant le clic
    liste.addEventListener('mousedown', ev => ev.preventDefault());
    champ.addEventListener('keydown', ev => {
      if (liste.hidden) return;
      const total = choix().length;
      if (ev.key === 'ArrowDown') { ev.preventDefault(); viser((actif + 1) % total); }
      else if (ev.key === 'ArrowUp') { ev.preventDefault(); viser(actif <= 0 ? total - 1 : actif - 1); }
      else if (ev.key === 'Escape') { ev.preventDefault(); fermer(); }
      else if (ev.key === 'Enter' && actif >= 0) { ev.preventDefault(); choix()[actif].click(); }
      else if (ev.key === 'Enter') fermer();
    });
  }
})();
