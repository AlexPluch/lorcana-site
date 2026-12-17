// Calendrier (événements passés masqués) et rondes suisses. Copié de assets/ vers docs/ par site.py.
const Suisse = (() => {
  // Nombre de joueurs maximum, rondes, top cut : barème conseillé du règlement de tournoi
  const bareme = [[8, 3, 0], [16, 4, 4], [32, 5, 8], [64, 6, 8], [128, 7, 8], [226, 8, 8], [Infinity, 9, 8]];
  const conseil = joueurs => { const [, rondes, top] = bareme.find(([max]) => joueurs <= max); return { rondes, top }; };

  /* Joueurs attendus à chaque score, sans match nul. À chaque ronde, la moitié de chaque groupe gagne :
     joueurs × C(rondes, défaites) / 2^rondes. */
  function scores(joueurs, rondes) {
    const lignes = [];
    let c = 1, devant = 0;
    for (let d = 0; d <= rondes; d++) {
      const n = joueurs * c / 2 ** rondes;
      lignes.push({ victoires: rondes - d, defaites: d, points: 3 * (rondes - d), joueurs: n, devant });
      devant += n;
      c = c * (rondes - d) / (d + 1);
    }
    return lignes;
  }
  return { conseil, scores };
})();

if (typeof document !== 'undefined') (() => {
  // Calendrier : la page est générée une fois, la date du jour vient donc du navigateur
  const ici = new Date(), jour = `${ici.getFullYear()}-${String(ici.getMonth() + 1).padStart(2, '0')}-${String(ici.getDate()).padStart(2, '0')}`;
  for (const li of document.querySelectorAll('[data-debut]')) {
    const { debut, fin } = li.dataset, jours = Math.round((Date.parse(debut) - Date.parse(jour)) / 864e5);
    li.hidden = fin < jour;
    li.querySelector('.delai').textContent = jours > 1 ? `dans ${jours} jours` : jours === 1 ? 'demain' : debut === fin ? 'aujourd’hui' : 'en cours';
  }
  for (const liste of document.querySelectorAll('.agenda')) liste.nextElementSibling.hidden = Boolean(liste.querySelector('li:not([hidden])'));

  const form = document.getElementById('suisse'), corps = document.querySelector('#scores tbody'), phrase = document.getElementById('phrase');
  const { joueurs, rondes, top } = form.elements;
  const environ = n => n < 0.5 ? 'moins de 1' : Math.round(n).toLocaleString('fr-FR');

  function calculer() {
    corps.replaceChildren();
    const n = joueurs.valueAsNumber, r = Number(rondes.value), t = Number(top.value);
    if (!Number.isInteger(n) || n < 8 || n > 5000) { phrase.textContent = 'Indique un nombre de joueurs entre 8 et 5 000.'; return; }
    let limite = null, dernier = null;
    for (const s of Suisse.scores(n, r)) {
      // 0,5 joueur de marge : le calcul donne une moyenne, pas un compte exact
      const places = t - s.devant, sort = !t ? '' : places >= s.joueurs - 0.5 ? 'Oui' : places < 0.5 ? 'Non' : 'Au départage';
      if (sort === 'Oui') dernier = s;
      if (sort === 'Au départage') limite = { ...s, places };
      const ligne = corps.insertRow();
      ligne.append(Object.assign(document.createElement('th'), { scope: 'row', textContent: `${s.victoires}-${s.defaites}` }));
      for (const v of [s.points, environ(s.joueurs), sort || '–']) ligne.insertCell().textContent = v;
    }
    phrase.textContent = !t ? `${n} joueurs, ${r} rondes, sans top cut.`
      : limite ? `Pour le top ${t}, tout se joue à ${limite.victoires}-${limite.defaites} : environ ${environ(limite.places)} place${limite.places >= 1.5 ? 's' : ''} pour ${environ(limite.joueurs)} joueurs.`
      : `Pour le top ${t}, vise au moins ${dernier.victoires}-${dernier.defaites}.`;
  }
  function conseiller() {
    if (!(joueurs.valueAsNumber >= 8)) return;
    const c = Suisse.conseil(joueurs.valueAsNumber);
    rondes.value = c.rondes; top.value = c.top;
  }
  form.addEventListener('input', ev => { if (ev.target === joueurs) conseiller(); calculer(); });
  form.addEventListener('submit', ev => ev.preventDefault());
  conseiller(); calculer();
})();
