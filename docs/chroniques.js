// Histoire de Lorcana : chaque chapitre s'illumine quand il arrive à l'écran.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
{
  const etapes = document.querySelectorAll('.chronique .etape');
  const vue = new IntersectionObserver(entrees => {
    for (const x of entrees) {
      if (!x.isIntersecting) continue;
      x.target.classList.add('eclaire');
      vue.unobserve(x.target);
      const astre = x.target.querySelector('.astre');
      if (typeof Magie !== 'undefined' && astre) {
        const r = astre.getBoundingClientRect();
        Magie.gerbe(r.left + r.width / 2, r.top + r.height / 2, { n: 12, force: 90, couleurs: ['#ffc24a', '#ffffff', '#84cdf2'] });
      }
    }
  }, { rootMargin: '0px 0px -15% 0px' });
  etapes.forEach(x => vue.observe(x));
  // En bas de page, les derniers chapitres n'entrent jamais dans la zone : on les allume tous
  addEventListener('scroll', () => {
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4)
      etapes.forEach(x => { x.classList.add('eclaire'); vue.unobserve(x); });
  }, { passive: true });
}
