// Calendrier : les événements passés sont masqués. Copié de assets/ vers docs/ par site.py.
(() => {
  // Anciennes sections de cette page, déplacées le 30/12/2026
  const ailleurs = { '#region': 'boutiques.html', '#rondes': 'se-preparer.html#rondes', '#temps-ecoule': 'arbitre.html#fin-du-temps' }[location.hash];
  if (ailleurs) location.replace(ailleurs);

  // Calendrier : la page est générée une fois, la date du jour vient donc du navigateur
  const ici = new Date(), jour = `${ici.getFullYear()}-${String(ici.getMonth() + 1).padStart(2, '0')}-${String(ici.getDate()).padStart(2, '0')}`;
  for (const li of document.querySelectorAll('[data-debut]')) {
    const { debut, fin } = li.dataset, jours = Math.round((Date.parse(debut) - Date.parse(jour)) / 864e5);
    li.hidden = fin < jour;
    li.querySelector('.delai').textContent = jours > 1 ? `dans ${jours} jours` : jours === 1 ? 'demain' : debut === fin ? 'aujourd’hui' : 'en cours';
  }
  for (const liste of document.querySelectorAll('.agenda')) liste.nextElementSibling.hidden = Boolean(liste.querySelector('li:not([hidden])'));
})();
