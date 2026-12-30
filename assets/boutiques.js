// Championnats de set en boutique : filtre sans accent sur le nom et la région. Copié de assets/ vers docs/ par site.py.
{
  const champ = document.getElementById('filtre-boutique');
  const compte = document.getElementById('compte-boutiques');
  const regions = [...document.querySelectorAll('.region-lq')];
  const plat = t => t.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, "'").trim();
  function filtrer() {
    const q = plat(champ.value);
    let n = 0;
    for (const r of regions) {
      const region = plat(r.querySelector('h3').firstChild.textContent);
      let vus = 0;
      for (const li of r.querySelectorAll(":scope > ul > li")) {
        const ok = !q || region.includes(q) || plat(li.textContent).includes(q);
        li.hidden = !ok;
        vus += ok;
      }
      r.hidden = !vus;
      n += vus;
    }
    for (const h of document.querySelectorAll('h2[id="nord"], h2[id="sud"], h2[id="autres"]')) {
      const intro = h.nextElementSibling.matches('p') ? h.nextElementSibling : null;
      const bloc = intro ? intro.nextElementSibling : h.nextElementSibling;
      const vide = ![...bloc.children].some(x => !x.hidden);
      h.hidden = vide; bloc.hidden = vide;
      if (intro) intro.hidden = vide;
    }
    compte.textContent = q ? (n ? `${n} boutique${n > 1 ? 's' : ''} trouvée${n > 1 ? 's' : ''}.` : 'Aucune boutique ne correspond.') : '';
  }
  champ.addEventListener('input', filtrer);
  champ.form.addEventListener('submit', ev => ev.preventDefault());
}
