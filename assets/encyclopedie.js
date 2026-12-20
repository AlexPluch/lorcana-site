// Encyclopédie : filtre des termes pendant la frappe, sans accent ni majuscule (« sec » trouve « Sec », « aggro » trouve « Aggro »).
// Copié de assets/ vers docs/ par site.py.
(() => {
  const champ = document.getElementById('terme'), aucun = document.getElementById('aucun');
  if (!champ) return;
  const termes = [...document.querySelectorAll('.encyclo .terme')].map(t => ({ t, texte: Lorcana.plat(t.textContent) }));
  const familles = [...document.querySelectorAll('.famille-encyclo')];
  function filtrer() {
    const q = Lorcana.plat(champ.value.trim());
    let n = 0;
    for (const { t, texte } of termes) { const ok = !q || texte.includes(q); t.hidden = !ok; n += ok; }
    for (const f of familles) f.hidden = !f.querySelector('.terme:not([hidden])');
    aucun.textContent = !q ? '' : n ? `${n} terme${n > 1 ? 's' : ''} trouvé${n > 1 ? 's' : ''}.` : 'Aucun terme ne correspond. Essaie le mot anglais, ou cherche une carte avec la touche « / » sur la page Cartes.';
    history.replaceState(null, '', q ? `?q=${encodeURIComponent(champ.value.trim())}` : location.pathname);
  }
  champ.value = new URLSearchParams(location.search).get('q') ?? '';
  champ.addEventListener('input', filtrer);
  if (champ.value) filtrer();
})();
