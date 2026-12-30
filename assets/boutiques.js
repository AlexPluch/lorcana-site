// Championnats de set en boutique : filtres et carte. La carte est tirée de la liste de la page. Copié de assets/ vers docs/ par site.py.
{
  const $ = id => document.getElementById(id);
  const champ = $('filtre-boutique'), region = $('filtre-region'), dates = $('filtre-date'), lq = $('filtre-lq'), places = $('filtre-places'), rayon = $('filtre-rayon');
  const compte = $('compte-boutiques'), carte = $('carte-boutiques'), choix = $('choix-carte'), svg = carte.querySelector('svg'), points = svg.querySelector('.points-carte'), repere = svg.querySelector('.moi-carte');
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
  const { ouest, nord, kx, ky } = Object.fromEntries(Object.entries(svg.dataset).map(([c, v]) => [c, Number(v)]));
  let ouverte = null, moi = null;      // moi : position donnée par le navigateur, jamais envoyée ni enregistrée

  function distance(b) {               // kilomètres à vol d'oiseau, depuis la position sur la carte
    const rad = Math.PI / 180, lat = (nord - b.y / ky) * rad, lng = (b.x / kx + ouest) * rad, a = moi.lat * rad, o = moi.lng * rad;
    return 12742 * Math.asin(Math.sqrt(Math.sin((lat - a) / 2) ** 2 + Math.cos(a) * Math.cos(lat) * Math.sin((lng - o) / 2) ** 2));
  }

  function situer() {
    if (!rayon.value || moi) return filtrer();
    const echec = texte => { rayon.value = ''; filtrer(); compte.textContent = texte; };
    if (!navigator.geolocation) return echec('Ton navigateur ne donne pas ta position. Choisis plutôt ta région.');
    compte.textContent = 'Recherche de ta position…';
    navigator.geolocation.getCurrentPosition(p => {
      moi = { lat: p.coords.latitude, lng: p.coords.longitude };
      for (const b of boutiques) b.km = Number.isNaN(b.x) ? Infinity : distance(b);
      filtrer();
    }, e => echec(e.code === 1 ? "Position refusée : autorise-la dans ton navigateur, ou choisis ta région." : 'Position introuvable. Réessaie, ou choisis ta région.'), { timeout: 15000, maximumAge: 600000 });
  }

  function fiches(liste) {
    const ul = document.createElement('ul');
    ul.append(...(moi && rayon.value ? [...liste].sort((a, b) => a.km - b.km) : liste).map(b => {
      const li = b.li.cloneNode(true);
      if (moi && rayon.value) {
        const s = document.createElement('span');
        s.className = 'distance';
        s.textContent = b.km < 1 ? ' · moins de 1 km' : ` · ${Math.round(b.km)} km`;
        (li.querySelector(':scope > .info:not(.bloc)') ?? li.querySelector('strong')).after(s);
      }
      return li;
    }));
    return ul;
  }

  function filtrer() {
    const q = plat(champ.value), limite = new Date();
    const aujourdhui = iso(limite);
    limite.setDate(limite.getDate() + Number(dates.value));
    const pres = moi && rayon.value ? Number(rayon.value) : 0;
    const fin = dates.value ? iso(limite) : '9999';
    let n = 0;
    for (const b of boutiques) {
      b.ouvertes = 0;
      for (const j of b.jours) {
        j.hidden = j.dataset.jour < aujourdhui || j.dataset.jour > fin || (places.checked && j.dataset.reste === '0');
        b.ouvertes += !j.hidden;
      }
      b.vue = (!q || b.texte.includes(q)) && (!region.value || b.region === region.value) && (!lq.value || b.lq === lq.value) && (!pres || b.km <= pres)
        && (b.ouvertes > 0 || !(dates.value || places.checked || pres || b.lq === 'autres'));
      b.li.hidden = !b.vue;
      n += b.vue;
    }
    for (const { h, intro, bloc } of groupes) {
      for (const r of bloc.children) r.hidden = !r.querySelector(':scope > ul > li:not([hidden])');
      h.hidden = bloc.hidden = ![...bloc.children].some(r => !r.hidden);
      if (intro) intro.hidden = h.hidden;
    }
    const actif = q || region.value || dates.value || lq.value || places.checked || pres;
    compte.textContent = !actif ? '' : n ? `${pluriel(n, 'boutique')} trouvée${n > 1 ? 's' : ''}.` : 'Aucune boutique ne correspond.';
    ouverte = null;
    if (pres && n) choix.replaceChildren(fiches(boutiques.filter(b => b.vue))); else choix.innerHTML = invite;
    choix.scrollTop = 0;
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
    repere.replaceChildren();
    if (moi && rayon.value) {
      const ns = 'http://www.w3.org/2000/svg', x = (moi.lng - ouest) * kx, y = (nord - moi.lat) * ky, ry = rayon.value / 111.195 * ky, rx = rayon.value / 111.195 / Math.cos(moi.lat * Math.PI / 180) * kx;
      const cercle = document.createElementNS(ns, 'ellipse'), croix = document.createElementNS(ns, 'path'), t = Math.max(rx, ry) / 25;
      for (const [c, v] of Object.entries({ cx: x, cy: y, rx, ry })) cercle.setAttribute(c, v.toFixed(1));
      croix.setAttribute('d', `M${x - t} ${y}h${2 * t}M${x} ${y - t}v${2 * t}`);
      repere.append(cercle, croix);
      if (!region.value) {
        const haut = Math.max(2 * ry, 2 * rx * entiere[3] / entiere[2]) * 1.08, large = haut * entiere[2] / entiere[3];
        vue = [x - large / 2, y - haut / 2, large, haut];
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
    choix.replaceChildren(fiches(a.b));
    choix.scrollTop = 0;
    choix.scrollIntoView({ block: 'nearest' });      // sur téléphone, le panneau est sous la carte
  }

  for (const c of [champ, region, dates, lq, places]) c.addEventListener('input', filtrer);
  rayon.addEventListener('input', situer);
  champ.form.addEventListener('submit', ev => ev.preventDefault());
  carte.hidden = false;
  new ResizeObserver(dessiner).observe(svg);
  filtrer();
}
