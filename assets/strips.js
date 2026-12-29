// Les gardiens en mouvement : le bouton lance l'épisode ; avec « réduire les animations », il montre la dernière image. Copié de assets/ vers docs/ par site.py.
for (const bouton of document.querySelectorAll('.lancer-anime')) {
  const scene = document.getElementById(bouton.getAttribute('aria-controls'));
  bouton.addEventListener('click', () => {
    scene.classList.remove('joue', 'fini');
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
      scene.classList.add('fini');
    } else {
      void scene.offsetWidth;                     // relance l'animation depuis le début
      scene.classList.add('joue');
    }
    bouton.textContent = "Revoir l'épisode";
  });
}
