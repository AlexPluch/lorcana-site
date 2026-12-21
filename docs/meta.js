// Page Méta : schéma « qui bat qui ». Un deck choisi (bouton, survol ou toucher dans le schéma) ne garde que ses flèches,
// et une phrase résume ses matchups. Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const svg = document.querySelector('.schema-meta svg');
  if (!svg) return;
  const fleches = [...svg.querySelectorAll('.fleche')], boutons = [...document.querySelectorAll('.choix-schema button')];
  const etat = document.querySelector('.etat-schema');
  const ligne = id => document.querySelector(`.schema-texte li[data-id="${CSS.escape(id)}"]`);
  const liste = el => [...el.querySelectorAll('.contre-qui')].map(x => x.textContent).join(', ') || 'personne';
  let fixe = '';
  function montrer(id) {
    svg.classList.toggle('focus', !!id);
    for (const f of fleches) {
      f.classList.toggle('gagne', f.dataset.de === id);
      f.classList.toggle('perd', f.dataset.vers === id);
    }
    for (const n of svg.querySelectorAll('.noeud')) n.classList.toggle('choisi', n.dataset.id === id);
    for (const l of document.querySelectorAll('.schema-texte li')) l.classList.toggle('choisi', l.dataset.id === id);
    const li = id && ligne(id);
    etat.textContent = li ? `${li.querySelector('strong').textContent} bat ${liste(li.querySelector('.ligne-bat'))} ; perd contre ${liste(li.querySelector('.ligne-perd'))}.` : '';
  }
  function choisir(id) {
    fixe = id;
    for (const b of boutons) b.setAttribute('aria-pressed', b.dataset.id === id);
    montrer(id);
  }
  for (const b of boutons) b.addEventListener('click', () => choisir(b.dataset.id));
  for (const n of svg.querySelectorAll('.noeud')) {
    n.addEventListener('pointerenter', ev => { if (ev.pointerType === 'mouse') montrer(n.dataset.id); });
    n.addEventListener('pointerleave', ev => { if (ev.pointerType === 'mouse') montrer(fixe); });
    n.addEventListener('focus', () => montrer(n.dataset.id));
    n.addEventListener('blur', () => montrer(fixe));
    // Au doigt : un premier toucher choisit le deck, le second ouvre son guide
    n.addEventListener('click', ev => {
      if (ev.pointerType === 'mouse' || ev.detail === 0 || fixe === n.dataset.id) return;
      ev.preventDefault();
      choisir(n.dataset.id);
    });
  }
})();
