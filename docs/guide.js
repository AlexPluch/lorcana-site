// Page « Jouer le deck » : coût du tour de combo et cases d'entraînement.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
{
  const id = x => document.getElementById(x);
  const encres = n => `${n} encre${n > 1 ? 's' : ''}`;

  // cout : encres payées ; actions : actions ajoutées à la défausse avant Olaf ; cartes : cartes mises en défausse.
  const PREMIERES = {
    improviser: { cout: 1, actions: 1, cartes: 1, nom: 'Improviser 1' },
    chanson: { cout: 0, actions: 1, cartes: 1, nom: 'chanson chantée 0' },
    defi: { cout: 0, actions: 0, cartes: 1, nom: 'défi 0' },
    aucune: { cout: 0, actions: 0, cartes: 0, nom: '' },
  };
  function calculer() {
    const n = Number(id('actions').value), p = PREMIERES[id('premiere').value];
    const olaf = Math.max(0, 9 - n - p.actions), pose = id('retro').checked ? 0 : 3;
    const total = p.cout + olaf + pose + 1;
    id('actions-n').textContent = n;
    id('cout').textContent = p.cartes + 1 >= 2
      ? `Il te faut ${encres(total)}, et le Léviathan balaie.`
      : `Il te faut ${encres(total)}, mais le Léviathan ne balaie pas.`;
    id('detail').textContent = [p.nom, `Olaf ${olaf}`, pose && `poser Retro ${pose}`, 'activer Retro 1'].filter(Boolean).join(' + ')
      + (p.cartes ? '.' : '. Olaf est la seule carte mise en défausse ce tour-ci : il en faut deux.');
  }
  id('calcul').addEventListener('input', calculer);
  id('calcul').addEventListener('submit', ev => ev.preventDefault());
  calculer();

  const CLE = 'leviathan-entrainement';
  let faits = {};
  try { faits = JSON.parse(localStorage.getItem(CLE)) || {}; } catch { /* stockage indisponible : cases vides */ }
  for (const c of id('suivi').querySelectorAll('input')) c.checked = Boolean(faits[c.id]);
  id('suivi').addEventListener('change', ev => {
    faits[ev.target.id] = ev.target.checked;
    try { localStorage.setItem(CLE, JSON.stringify(faits)); } catch { /* idem */ }
  });
}
