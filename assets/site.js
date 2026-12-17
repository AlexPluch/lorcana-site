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
      const ligne = creer('li', {}, b, creer('span', {}, prix));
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
      creer('h3', { textContent: c.imp.length > 1 ? 'Versions et prix' : 'Version et prix' }), versions);
  }
  function aller(pas) {
    position = (position + pas + liste.length) % liste.length;
    choix = 0;
    dessiner();
    fenetre.scrollTop = 0;
  }
  function ouvrir(cartes, i) {
    liste = cartes; position = i; choix = 0;
    dessiner();
    fenetre.showModal();
  }
  fenetre.addEventListener('click', ev => { if (ev.target === fenetre) fenetre.close(); });   // clic hors de la fenêtre
  fenetre.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowLeft') aller(-1);
    if (ev.key === 'ArrowRight') aller(1);
  });

  return { creer, euros, ouvrir, configurer: d => { base = d; } };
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
