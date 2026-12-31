// Teams francophones : recherche et filtre par région. Copié de assets/ vers docs/ par site.py.
{
  const $ = id => document.getElementById(id);
  const champ = $('filtre-team'), region = $('region-team'), compte = $('compte-teams');
  const plat = t => t.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, "'").trim();
  const noms = Object.fromEntries([...region.options].map(o => [o.value, plat(o.textContent)]));
  const teams = [...document.querySelectorAll('.team')].map(li => ({
    li, region: li.dataset.region,
    texte: `${noms[li.dataset.region] ?? ''} ${[...li.children].filter(x => !x.matches('.liens-team')).map(x => plat(x.textContent)).join(' ')}`,
  }));
  const blocs = [...document.querySelectorAll('.bloc-teams'), ...document.querySelectorAll('.groupe-teams')];

  let avant = false;

  function filtrer() {
    const q = plat(champ.value);
    let n = 0;
    for (const t of teams) {
      const vue = (!region.value || t.region === region.value) && t.texte.includes(q);
      t.li.hidden = !vue;
      n += vue;
    }
    for (const b of blocs) b.hidden = !b.querySelector('.team:not([hidden])');
    // Une recherche ouvre les régions trouvées ; l'effacer les referme
    const cherche = !!(q || region.value);
    if (cherche || avant) for (const b of document.querySelectorAll('.region-teams')) b.open = cherche;
    avant = cherche;
    compte.textContent = !q && !region.value ? '' : n ? `${n} équipe${n > 1 ? 's' : ''}` : 'Aucune équipe trouvée. Essaie un autre nom, ou une autre région.';
  }
  champ.addEventListener('input', filtrer);
  region.addEventListener('change', filtrer);
  champ.form.addEventListener('submit', e => e.preventDefault());
  filtrer();
}
