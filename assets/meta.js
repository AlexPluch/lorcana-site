// Page Méta : dans le schéma « qui bat qui », survoler ou toucher un deck ne garde que ses flèches.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const svg = document.querySelector('.schema-meta svg');
  if (!svg) return;
  const fleches = [...svg.querySelectorAll('.fleche')];
  function montrer(id) {
    svg.classList.toggle('focus', !!id);
    for (const f of fleches) {
      f.classList.toggle('gagne', f.dataset.de === id);
      f.classList.toggle('perd', f.dataset.vers === id);
    }
    for (const n of svg.querySelectorAll('.noeud')) n.classList.toggle('choisi', n.dataset.id === id);
  }
  let fixe = null;
  for (const n of svg.querySelectorAll('.noeud')) {
    n.addEventListener('pointerenter', ev => { if (ev.pointerType === 'mouse') montrer(n.dataset.id); });
    n.addEventListener('pointerleave', ev => { if (ev.pointerType === 'mouse') montrer(fixe); });
    n.addEventListener('focus', () => montrer(n.dataset.id));
    n.addEventListener('blur', () => montrer(fixe));
    // Au doigt : un premier toucher montre les flèches, le second ouvre le guide
    n.addEventListener('click', ev => {
      if (ev.pointerType === 'mouse' || ev.detail === 0 || fixe === n.dataset.id) return;
      ev.preventDefault();
      fixe = n.dataset.id;
      montrer(fixe);
    });
  }
})();
