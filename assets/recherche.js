// Recherche dans tout le site : la loupe du bandeau (ou la touche « / » sur une page sans champ de recherche)
// ouvre une fenêtre qui cherche dans les pages, leurs sections, l'encyclopédie et les mots-clés (recherche.json,
// généré par site.py et chargé au premier usage). Les cartes ont leur page : un lien y mène avec la requête.
(() => {
  const bouton = document.getElementById('chercher');
  if (!bouton || typeof Lorcana === 'undefined') return;
  const { creer, plat } = Lorcana;
  let index = null, dialogue, champ, liste, etat, actif = -1;

  async function charger() {
    if (index) return index;
    const r = await fetch('recherche.json');
    index = (await r.json()).map(([titre, url, contexte, mots]) => ({ titre, url, contexte, t: plat(titre), c: plat(contexte), m: ' ' + (mots || '') }));
    return index;
  }

  function construire() {
    champ = creer('input', { type: 'search', id: 'recherche-site', autocomplete: 'off', placeholder: 'Mulligan, Shere Khan, Insaisissable, compteur…' });
    champ.setAttribute('aria-controls', 'resultats-site');
    liste = creer('ul', { id: 'resultats-site', className: 'resultats-site' });
    etat = creer('p', { className: 'etat-recherche', role: 'status' });
    const fermer = creer('button', { type: 'button', className: 'fermer-recherche', ariaLabel: 'Fermer' }, '×');
    dialogue = creer('dialog', { className: 'recherche-site', ariaLabel: 'Chercher dans le site' },
      creer('form', { method: 'dialog', role: 'search' },
        creer('label', { htmlFor: 'recherche-site' }, 'Chercher dans le site'), champ, fermer),
      etat, liste);
    document.body.append(dialogue);
    fermer.addEventListener('click', () => dialogue.close());
    dialogue.addEventListener('click', ev => { if (ev.target === dialogue) dialogue.close(); });   // clic hors de la fenêtre
    champ.addEventListener('input', () => chercher(champ.value));
    champ.addEventListener('keydown', ev => {
      const liens = [...liste.querySelectorAll('a')];
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        ev.preventDefault();
        if (!liens.length) return;
        actif = (actif + (ev.key === 'ArrowDown' ? 1 : -1) + liens.length) % liens.length;
        liens.forEach((a, k) => a.classList.toggle('actif', k === actif));
        liens[actif].scrollIntoView({ block: 'nearest' });
      } else if (ev.key === 'Escape') {
        ev.preventDefault();   // sinon le champ se vide d'abord et il faut un deuxième Échap
        dialogue.close();
      } else if (ev.key === 'Enter') {
        ev.preventDefault();
        (liens[Math.max(actif, 0)] || null)?.click();
      }
    });
  }

  // Tous les mots (3 lettres ou plus) doivent se trouver dans le titre, le contexte ou le texte de la section ;
  // le titre compte le plus, son début encore plus
  function chercher(q) {
    const mots = plat(q).split(/[^a-z0-9]+/).filter(m => m.length > 2 || /^\d+$/.test(m));
    actif = -1;
    if (!index) return;   // l'index arrive : ouvrir() relance la recherche une fois chargé
    if (!mots.length) { liste.replaceChildren(); etat.textContent = ''; return; }
    const trouves = index.map(x => {
      let score = 0;
      for (const m of mots) {
        if (x.t.startsWith(m)) score += 6;
        else if (x.t.includes(' ' + m)) score += 4;
        else if (x.t.includes(m)) score += 3;
        else if (x.c.includes(m)) score += 1;
        else if (x.m.includes(' ' + m)) score += 0.6;   // dans le texte de la section (début de mot)
        else return null;
      }
      return { x, score: score - (x.url.includes('#') ? 0.5 : 0) };
    }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 12);
    const cartes = creer('li', { className: 'vers-cartes' },
      creer('a', { href: 'cartes.html?q=' + encodeURIComponent(q.trim()) }, creer('strong', {}, `Chercher « ${q.trim()} » parmi les cartes`)));
    liste.replaceChildren(...trouves.map(({ x }) => creer('li', {},
      creer('a', { href: x.url }, creer('strong', {}, x.titre), x.contexte ? creer('span', {}, x.contexte) : null))), cartes);
    etat.textContent = trouves.length ? `${trouves.length} résultat${trouves.length > 1 ? 's' : ''} dans le site` : 'Rien dans les pages : essaie les cartes.';
  }

  async function ouvrir() {
    if (!dialogue) construire();
    dialogue.showModal();
    champ.select();
    try { await charger(); if (champ.value) chercher(champ.value); }
    catch { etat.textContent = 'La recherche ne se charge pas (hors ligne ?).'; }
  }

  bouton.hidden = false;
  bouton.addEventListener('click', ouvrir);
  window.ouvrirRecherche = ouvrir;   // pour la touche « / » de site.js
})();
