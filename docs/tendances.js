// Page Tendances : le curseur, le survol ou le toucher d'une courbe montrent la même semaine sur tous les decks.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const curseur = document.getElementById('semaine');
  if (!curseur) return;
  const noms = JSON.parse(curseur.dataset.noms), pc = v => `${v.toFixed(1).replace('.', ',')} %`;
  const cartes = [...document.querySelectorAll('.tend-carte')].map(el => ({
    el, parts: JSON.parse(el.dataset.parts), gagnes: JSON.parse(el.dataset.gagnes),
    points: [...el.querySelectorAll('.tend-trait')].map(t => t.getAttribute('points').split(' ').map(p => p.split(','))),
    ronds: el.querySelectorAll('.tend-points circle'), trait: el.querySelector('.tend-curseur'), nombres: el.querySelectorAll('.tend-lecture strong'),
  }));
  function montrer(i) {
    curseur.value = i;
    curseur.setAttribute('aria-valuetext', noms[i]);
    document.getElementById('nom-semaine').textContent = noms[i];
    for (const c of cartes) {
      c.points.forEach((p, k) => { c.ronds[k].setAttribute('cx', p[i][0]); c.ronds[k].setAttribute('cy', p[i][1]); });
      c.trait.setAttribute('x1', c.points[0][i][0]); c.trait.setAttribute('x2', c.points[0][i][0]);
      c.nombres[0].textContent = pc(c.parts[i]); c.nombres[1].textContent = pc(c.gagnes[i]);
    }
  }
  curseur.closest('[hidden]').hidden = false;
  curseur.addEventListener('input', () => montrer(Number(curseur.value)));
  for (const type of ['pointerover', 'click']) document.addEventListener(type, ev => {
    const x = ev.target.closest?.('.tend-colonne');
    if (x) montrer(Number(x.dataset.i));
  });
  montrer(noms.length - 1);
})();
