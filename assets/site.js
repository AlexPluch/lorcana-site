// Fenêtre « carte en grand » et boutons de copie, communs à toutes les pages.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
const Lorcana = (() => {
  const creer = (balise, props = {}, ...enfants) => {
    const el = Object.assign(document.createElement(balise), props);
    el.append(...enfants.filter(x => x !== null && x !== undefined));
    return el;
  };
  const jour = iso => new Date(`${iso}T12:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
  const euros = v => v == null ? 'prix inconnu' : v.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' });

  // « Émeraude » et « emeraude », « cœur » et « coeur » doivent se trouver pareil
  const plat = t => t.toLowerCase().replaceAll('œ', 'oe').replaceAll('æ', 'ae').replaceAll('’', "'").normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ');
  async function charger(source) {
    const r = await fetch(source);
    if (!r.ok) throw new Error(r.status);
    return base = await r.json();
  }

  /* Collection : { identifiant de la version: quantité }, dans ce navigateur seulement (une promo peut
     porter le même numéro que la carte normale du chapitre : le numéro ne suffit pas). Relue avant chaque écriture,
     pour ne pas écraser ce qui a été compté dans un autre onglet. */
  const collection = {
    cle: i => String(i.id),
    lire() { try { return JSON.parse(localStorage.getItem('lorcana-collection')) ?? {}; } catch { return {}; } },
    garder(tout) {
      let ok = true;
      try { localStorage.setItem('lorcana-collection', JSON.stringify(tout)); } catch { ok = false; }
      document.dispatchEvent(new Event('collection'));
      return ok;
    },
    total(carte, tout = this.lire()) { return carte.imp.reduce((n, i) => n + (tout[this.cle(i)] ?? 0), 0); },
  };
  // Boutons − et + d'une version de carte. Tous ceux de la page se mettent à jour ensemble.
  function quantite(version, nom) {
    const cle = collection.cle(version), boite = creer('span', { className: 'possede' }), n = creer('output');
    const changer = (texte, aria, pas) => {
      const b = creer('button', { type: 'button', textContent: texte });
      b.setAttribute('aria-label', aria);
      b.addEventListener('click', () => {
        const tout = collection.lire(), q = Math.min(999, Math.max(0, (tout[cle] ?? 0) + pas));
        if (q) tout[cle] = q; else delete tout[cle];
        if (!collection.garder(tout)) alert('Ton navigateur bloque l’enregistrement : la collection ne peut pas être gardée.');
      });
      return b;
    };
    boite.dataset.version = cle;
    boite.append(changer('−', `Retirer un exemplaire, ${nom}`, -1), n, changer('+', `Ajouter un exemplaire, ${nom}`, 1));
    afficher(boite, collection.lire());
    return boite;
  }
  function afficher(boite, tout) {
    const n = tout[boite.dataset.version] ?? 0;
    boite.querySelector('output').textContent = n;
    boite.classList.toggle('oui', n > 0);
    boite.firstChild.disabled = n === 0;
  }
  document.addEventListener('collection', () => {
    const tout = collection.lire();
    for (const b of document.querySelectorAll('.possede')) afficher(b, tout);
  });
  addEventListener('storage', ev => { if (ev.key === 'lorcana-collection') document.dispatchEvent(new Event('collection')); });

  let base = { images: '', sets: {} }, liste = [], position = 0, choix = 0;

  const image = creer('img', { alt: '' });
  const details = creer('div', { className: 'details' });
  const bouton = (texte, aria, action, classe = 'second') => {
    const b = creer('button', { type: 'button', textContent: texte, className: classe });
    if (aria) b.setAttribute('aria-label', aria);
    b.addEventListener('click', action);
    return b;
  };
  const fenetre = creer('dialog', { id: 'apercu' },
    creer('div', { className: 'contenu' }, image, details),
    creer('div', { className: 'commandes' },
      bouton('←', 'Carte précédente', () => aller(-1)),
      bouton('→', 'Carte suivante', () => aller(1)),
      bouton('Fermer', '', () => fenetre.close(), '')));
  fenetre.setAttribute('aria-label', 'Détail de la carte');
  document.body.append(fenetre);

  function dessiner() {
    const c = liste[position], v = c.imp[choix];
    image.src = base.images + v.img;
    image.alt = c.nom;
    const stats = [`Coût ${c.cout}`, c.encrable ? 'encrable' : 'non encrable',
      c.force != null && `force ${c.force}`, c.volonte != null && `volonté ${c.volonte}`,
      c.lore != null && `Lore ${c.lore}`, c.depl != null && `déplacement ${c.depl}`].filter(Boolean).join(', ');
    const versions = creer('ul', { className: 'versions' }, ...c.imp.map((i, n) => {
      const b = bouton(`${base.sets[i.set] ?? i.set}, n° ${i.num} (${i.rarete})`, '', () => { choix = n; dessiner(); }, 'lien');
      b.setAttribute('aria-pressed', n === choix);
      const prix = [i.prix != null && euros(i.prix), i.foil != null && `${euros(i.foil)} en brillant`].filter(Boolean).join(', ') || 'prix inconnu';
      const ligne = creer('li', {}, quantite(i, `${c.nom}, ${base.sets[i.set] ?? i.set}`), b, creer('span', {}, prix));
      if (i.cm) ligne.append(creer('a', { href: i.cm, target: '_blank', rel: 'noopener', textContent: 'Cardmarket' }));
      return ligne;
    }));
    const legalite = [c.ban?.Core ? `Bannie en Core depuis le ${jour(c.ban.Core)}` : c.core ? 'Légale en Core' : 'Pas légale en Core',
      c.ban?.Infinity && `Bannie en Infinity depuis le ${jour(c.ban.Infinity)}`, c.univers && `Univers : ${c.univers}`].filter(Boolean).join('. ');
    const errata = (c.errata ?? []).map(t => creer('details', { open: true }, creer('summary', { textContent: 'Texte corrigé (errata)' }), creer('p', { className: 'effet', textContent: t })));
    const faq = c.faq ? [creer('details', {}, creer('summary', { textContent: `Questions de règles (${c.faq.length})` }),
      ...c.faq.flatMap(([q, r]) => [creer('p', { className: 'question', textContent: q }), creer('p', { textContent: r })]))] : [];
    details.replaceChildren(
      creer('h2', { textContent: c.nom }),
      c.en !== c.nom ? creer('p', { className: 'info', textContent: c.en }) : null ?? '',
      creer('p', { textContent: [c.encres.join(' / '), c.type, ...c.sous].filter(Boolean).join(', ') }),
      creer('p', { textContent: stats }),
      creer('p', { className: 'effet', textContent: c.texte || 'Pas de texte d’effet.' }),
      ...errata, ...faq,
      creer('p', { className: 'info', textContent: legalite }),
      creer('h3', { textContent: c.imp.length > 1 ? 'Versions, prix et exemplaires que tu as' : 'Version, prix et exemplaires que tu as' }), versions);
  }
  function aller(pas) {
    position = (position + pas + liste.length) % liste.length;
    choix = 0;
    dessiner();
    fenetre.scrollTop = 0;
  }
  function ouvrir(cartes, i, version = 0) {
    liste = cartes; position = i; choix = version;
    dessiner();
    fenetre.showModal();
  }
  fenetre.addEventListener('click', ev => { if (ev.target === fenetre) fenetre.close(); });   // clic hors de la fenêtre
  fenetre.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowLeft') aller(-1);
    if (ev.key === 'ArrowRight') aller(1);
  });

  return { creer, euros, plat, charger, collection, quantite, ouvrir, configurer: d => { base = d; } };
})();

// Decks, comparaison, matchups : les cartes citées sont dans la page, rien à télécharger
const donnees = document.getElementById('donnees');
if (donnees) {
  const d = JSON.parse(donnees.textContent);
  Lorcana.configurer(d);
  for (const b of document.querySelectorAll('[data-i]'))
    b.addEventListener('click', () => Lorcana.ouvrir(d.cartes, Number(b.dataset.i)));
}

for (const b of document.querySelectorAll('.copier')) {
  const libelle = b.textContent;
  b.hidden = false;
  b.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(b.dataset.texte);
      b.textContent = 'Copié';
    } catch {
      b.textContent = 'Copie refusée par le navigateur';
    }
    setTimeout(() => { b.textContent = libelle; }, 2500);
  });
}
