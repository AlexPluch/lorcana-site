// Championnats de set en boutique : filtres et carte. La carte est tirée de la liste de la page. Copié de assets/ vers docs/ par site.py.
{
  const $ = id => document.getElementById(id);
  const champ = $('filtre-boutique'), region = $('filtre-region'), dates = $('filtre-date'), lq = $('filtre-lq'), places = $('filtre-places');
  const compte = $('compte-boutiques'), carte = $('carte-boutiques'), choix = $('choix-carte'), svg = carte.querySelector('svg'), points = svg.querySelector('.points-carte');
  const invite = choix.innerHTML, entiere = svg.getAttribute('viewBox').split(' ').map(Number);
  const plat = t => t.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, "'").trim();
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
  const groupes = [...document.querySelectorAll('h2[id="nord"], h2[id="sud"], h2[id="autres"]')].map(h => {
    const intro = h.nextElementSibling.matches('p') ? h.nextElementSibling : null;
    return { h, intro, bloc: intro ? intro.nextElementSibling : h.nextElementSibling };
  });
  const boutiques = groupes.flatMap(({ h, bloc }) => [...bloc.children].flatMap(r => {
    const nom = plat(r.querySelector('h3').firstChild.textContent);
    return [...r.querySelectorAll(':scope > ul > li')].map(li => ({
      li, lq: h.id, region: r.id.slice(h.id.length + 1), texte: `${nom} ${plat(li.textContent)}`, x: Number(li.dataset.x), y: Number(li.dataset.y), jours: [...li.querySelectorAll('[data-jour]')],
    }));
  }));
  let ouverte = null;

  function filtrer() {
    const q = plat(champ.value), limite = new Date();
    const aujourdhui = iso(limite);
    limite.setDate(limite.getDate() + Number(dates.value));
    const fin = dates.value ? iso(limite) : '9999';
    let n = 0;
    for (const b of boutiques) {
      b.ouvertes = 0;
      for (const j of b.jours) {
        j.hidden = j.dataset.jour < aujourdhui || j.dataset.jour > fin || (places.checked && j.dataset.reste === '0');
        b.ouvertes += !j.hidden;
      }
      b.vue = (!q || b.texte.includes(q)) && (!region.value || b.region === region.value) && (!lq.value || b.lq === lq.value)
        && (b.ouvertes > 0 || !(dates.value || places.checked || b.lq === 'autres'));
      b.li.hidden = !b.vue;
      n += b.vue;
    }
    for (const { h, intro, bloc } of groupes) {
      for (const r of bloc.children) r.hidden = !r.querySelector(':scope > ul > li:not([hidden])');
      h.hidden = bloc.hidden = ![...bloc.children].some(r => !r.hidden);
      if (intro) intro.hidden = h.hidden;
    }
    const actif = q || region.value || dates.value || lq.value || places.checked;
    compte.textContent = !actif ? '' : n ? `${pluriel(n, 'boutique')} trouvée${n > 1 ? 's' : ''}.` : 'Aucune boutique ne correspond.';
    ouverte = null;
    choix.innerHTML = invite;
    cadrer();
    dessiner();
  }

  function cadrer() {
    let vue = entiere;
    for (const p of svg.querySelectorAll('.regions-carte path')) {
      const choisie = p.dataset.region === region.value;
      p.classList.toggle('choisie', choisie);
      if (choisie) {
        const b = p.getBBox(), cote = Math.max(b.width, b.height * entiere[2] / entiere[3]) * 1.12, haut = cote * entiere[3] / entiere[2];
        vue = [b.x + b.width / 2 - cote / 2, b.y + b.height / 2 - haut / 2, cote, haut];
      }
    }
    svg.setAttribute('viewBox', vue.map(v => v.toFixed(1)).join(' '));
  }

  // Les tailles sont en pixels d'écran : on les convertit selon le zoom et la largeur affichée
  function dessiner() {
    const v = svg.viewBox.baseVal, boite = svg.getBoundingClientRect();
    if (!boite.width) return;
    const px = Math.max(v.width / boite.width, v.height / boite.height), amas = [];
    for (const b of boutiques) {
      if (!b.vue || !b.ouvertes || Number.isNaN(b.x)) continue;
      const proche = amas.find(a => Math.hypot(a.x - b.x, a.y - b.y) < 24 * px);
      if (proche) proche.b.push(b); else amas.push({ x: b.x, y: b.y, b: [b] });
    }
    points.replaceChildren(...amas.map(a => {
      const ns = 'http://www.w3.org/2000/svg', g = document.createElementNS(ns, 'g'), c = document.createElementNS(ns, 'circle'), t = document.createElementNS(ns, 'title');
      t.textContent = a.b.length > 1 ? `${a.b.length} boutiques` : a.b[0].li.querySelector('strong').textContent;
      c.setAttribute('cx', a.x); c.setAttribute('cy', a.y); c.setAttribute('r', (a.b.length > 1 ? 11 : 8) * px);
      g.append(t, c);
      if (a.b.length > 1) {
        const n = document.createElementNS(ns, 'text');
        n.setAttribute('x', a.x); n.setAttribute('y', a.y); n.setAttribute('font-size', 12 * px); n.textContent = a.b.length;
        g.append(n);
      }
      g.classList.toggle('lq', a.b.some(b => b.lq !== 'autres'));
      g.classList.toggle('ouvert', a.b.includes(ouverte));
      g.addEventListener('click', () => ouvrir(a, g));
      return g;
    }));
  }

  function ouvrir(a, g) {
    ouverte = a.b[0];
    for (const x of points.children) x.classList.toggle('ouvert', x === g);
    const ul = document.createElement('ul');
    ul.append(...a.b.map(b => b.li.cloneNode(true)));
    choix.replaceChildren(ul);
    choix.scrollTop = 0;
    choix.scrollIntoView({ block: 'nearest' });      // sur téléphone, le panneau est sous la carte
  }

  for (const c of [champ, region, dates, lq, places]) c.addEventListener('input', filtrer);
  champ.form.addEventListener('submit', ev => ev.preventDefault());
  carte.hidden = false;
  new ResizeObserver(dessiner).observe(svg);
  filtrer();
}
