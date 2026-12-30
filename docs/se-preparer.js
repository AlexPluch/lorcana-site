// « Se préparer » : le sac à cocher (gardé sur l'appareil) et les heures du jour J calculées depuis la première ronde.
// Sans JavaScript, la liste se lit et s'imprime, et les heures sont celles d'un tournoi de 7 rondes à 10 h.
(() => {
  const CLE = 'lorcana-se-preparer';
  let etat = {};
  try { etat = JSON.parse(localStorage.getItem(CLE)) || {}; } catch { /* navigation privée ou contenu illisible */ }
  if (typeof etat !== 'object' || Array.isArray(etat)) etat = {};
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch { /* rien */ } };

  // Le sac
  const cases = [...document.querySelectorAll('#sac input[type=checkbox]')];
  const bilan = document.getElementById('bilan-sac');
  const compter = () => {
    const n = cases.filter(c => c.checked).length;
    bilan.textContent = n === cases.length ? 'Tout est dans le sac. Bon tournoi !' : `${n} sur ${cases.length} dans le sac`;
  };
  const coches = new Set(Array.isArray(etat.sac) ? etat.sac : []);
  cases.forEach(c => {
    c.checked = coches.has(c.value);
    c.addEventListener('change', () => { etat.sac = cases.filter(x => x.checked).map(x => x.value); garder(); compter(); });
  });
  compter();
  document.getElementById('vider-sac').addEventListener('click', () => {
    cases.forEach(c => { c.checked = false; });
    etat.sac = []; garder(); compter();
  });
  document.getElementById('imprimer-sac').addEventListener('click', () => print());

  // Le jour J
  const RONDE = 70;                    // 50 minutes de jeu au moins, plus la fin des matchs et l'appariement
  const debut = document.getElementById('heure-debut'), rondes = document.getElementById('nombre-rondes'), coucher = document.getElementById('heure-coucher');
  const liste = document.getElementById('horaires');
  const minutes = t => { const [h, m] = t.split(':').map(Number); return h * 60 + m; };
  const heure = m => { const x = ((Math.round(m / 5) * 5) % 1440 + 1440) % 1440; return `${Math.floor(x / 60)} h${x % 60 ? ' ' + String(x % 60).padStart(2, '0') : ''}`; };

  function calculer() {
    if (!debut.value || !coucher.value) return;     // champ vidé : on garde les dernières heures
    const d = minutes(debut.value), n = Number(rondes.value), fin = d + n * RONDE;
    let nuit = minutes(coucher.value);
    if (nuit <= d) nuit += 1440;
    let repas = null;                               // la pause la plus proche de 13 h
    for (let k = 1; k < n; k++) { const t = d + k * RONDE; if (repas === null || Math.abs(t - 780) < Math.abs(repas - 780)) repas = t; }
    if (repas !== null && Math.abs(repas - 780) > 90) repas = null;
    liste.querySelector('[data-cafe]').hidden = d - 45 > nuit - 480;   // arrivée après la dernière caféine : pas de café conseillé
    const bases = { debut: d, fin, repas, coucher: nuit };
    [...liste.children].map(li => {
      const base = bases[li.dataset.base];
      const t = base === null ? null : base + Number(li.dataset.min);
      li.hidden = t === null || (li.dataset.moment && li.dataset.moment !== (d < 720 ? 'matin' : 'soir'));
      if (!li.hidden) li.querySelector('.heure').textContent = heure(t);
      return [t ?? 0, li];
    }).sort((a, b) => a[0] - b[0]).forEach(([, li]) => liste.append(li));
  }
  const reglages = [debut, rondes, coucher];
  reglages.forEach((c, i) => {
    const garde = Array.isArray(etat.jour) ? etat.jour[i] : null;
    if (garde) { const avant = c.value; c.value = garde; if (!c.value) c.value = avant; }
    c.addEventListener('input', () => { etat.jour = reglages.map(x => x.value); garder(); calculer(); });
  });
  document.getElementById('reglages-jour').addEventListener('submit', ev => ev.preventDefault());
  calculer();
})();
