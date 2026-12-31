// Tournois en boutique : filtres, tri, chiffres et carte, tous tirés des lignes de la page. Copié de assets/ vers docs/ par site.py.
{
  const $ = id => document.getElementById(id);
  const champ = $('filtre-boutique'), region = $('filtre-region'), dates = $('filtre-date'), lq = $('filtre-lq'), places = $('filtre-places'), rayon = $('filtre-rayon'), tri = $('tri-champs'), liste = $('champs');
  const compte = $('compte-boutiques'), carte = $('carte-boutiques'), choix = $('choix-carte'), svg = carte.querySelector('svg'), points = svg.querySelector('.points-carte'), repere = svg.querySelector('.moi-carte');
  const invite = choix.innerHTML, entiere = svg.getAttribute('viewBox').split(' ').map(Number);
  const plat = t => t.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, "'").trim();
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
  // Une ligne par championnat ; une boutique (un point de la carte) peut en avoir plusieurs
  const lignes = [...liste.children].map((li, rang) => ({
    li, rang, lq: li.dataset.lq, genre: li.dataset.genre, region: li.dataset.region, jour: li.dataset.jour, reste: li.dataset.reste === '' ? null : Number(li.dataset.reste),
    nom: li.querySelector('.ou strong').textContent, ville: li.querySelector('.ville').textContent, texte: plat(li.querySelector('.ou').textContent),
  }));
  const parId = new Map();
  for (const l of lignes) {
    const id = l.li.dataset.boutique;
    if (!parId.has(id)) parId.set(id, { nom: l.nom, lq: l.lq, x: parseFloat(l.li.dataset.x), y: parseFloat(l.li.dataset.y), km: Infinity, lignes: [] });
    l.b = parId.get(id);
    l.b.lignes.push(l);
  }
  const boutiques = [...parId.values()];
  const alpha = new Intl.Collator('fr', { sensitivity: 'base', numeric: true });
  const ordres = {
    date: () => 0, places: (a, b) => (b.reste ?? -1) - (a.reste ?? -1), ville: (a, b) => alpha.compare(a.ville, b.ville),
    boutique: (a, b) => alpha.compare(a.nom, b.nom), km: (a, b) => a.b.km - b.b.km,
  };
  const { ouest, nord, kx, ky } = Object.fromEntries(Object.entries(svg.dataset).map(([c, v]) => [c, Number(v)]));
  const boutons = document.querySelectorAll('.vue-champs button');
  // 426 tournois faisaient 118 écrans de téléphone : la liste en montre 20, puis 40 de plus à chaque fois. Filtres, chiffres et carte portent toujours sur tous
  const PREMIERS = 20, SUITE = 40, plus = $('plus-champs');
  let montres = PREMIERS;
  let ouverte = null, moi = null;      // moi : position donnée par le navigateur, jamais envoyée ni enregistrée

  function distance(b) {               // kilomètres à vol d'oiseau, depuis la position sur la carte
    const rad = Math.PI / 180, lat = (nord - b.y / ky) * rad, lng = (b.x / kx + ouest) * rad, a = moi.lat * rad, o = moi.lng * rad;
    return 12742 * Math.asin(Math.sqrt(Math.sin((lat - a) / 2) ** 2 + Math.cos(a) * Math.cos(lat) * Math.sin((lng - o) / 2) ** 2));
  }

  function situer() {
    const parDistance = actif => {
      const o = tri.querySelector('[value="km"]');
      o.hidden = o.disabled = !actif;
      if (actif) tri.value = 'km'; else if (tri.value === 'km' || !tri.value) tri.value = 'date';
      filtrer();
    };
    if (!rayon.value) return parDistance(false);
    if (moi) return parDistance(true);
    const echec = texte => { rayon.value = ''; parDistance(false); compte.textContent = texte; };
    if (!navigator.geolocation) return echec('Ton navigateur ne donne pas ta position. Choisis plutôt ta région.');
    compte.textContent = 'Recherche de ta position…';
    navigator.geolocation.getCurrentPosition(p => {
      moi = { lat: p.coords.latitude, lng: p.coords.longitude };
      for (const b of boutiques) {
        if (Number.isNaN(b.x)) continue;
        b.km = distance(b);
        for (const l of b.lignes) {
          const s = document.createElement('span');
          s.className = 'distance';
          s.textContent = b.km < 1 ? ' · moins de 1 km' : ` · ${Math.round(b.km)} km`;
          l.li.querySelector('.ou .info').append(s);
        }
      }
      parDistance(Boolean(rayon.value));
    }, e => echec(e.code === 1 ? "Position refusée : autorise-la dans ton navigateur, ou choisis ta région." : 'Position introuvable. Réessaie, ou choisis ta région.'), { timeout: 15000, maximumAge: 600000 });
  }

  function fiches(choisies) {
    const ul = document.createElement('ul');
    ul.className = 'champs';
    ul.append(...choisies.map(l => { const li = l.li.cloneNode(true); li.hidden = false; return li; }));   // hors des premiers de la liste : cachée là-bas, pas ici
    return ul;
  }

  // Rappel d'agenda : un fichier .ics fait dans le navigateur, avec une alerte la veille. Heure locale, sans fuseau ; Play Hub ne donne pas l'heure de fin
  for (const { li } of lignes) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'lien agenda'; b.textContent = 'Ajouter à l’agenda';
    b.setAttribute('aria-label', `Ajouter à l’agenda : ${li.querySelector('.ou strong').textContent}, ${li.querySelector('.quand strong').textContent}`);
    li.querySelector('.quand').append(b);
  }
  function agenda(li) {
    const t = s => li.querySelector(s)?.textContent.trim() ?? '', heure = t('.quand .info').match(/^(\d+) h (\d\d)/), url = li.querySelector('.inscription').href;
    const echappe = x => x.replace(/[\\;,]/g, '\\$&'), jour = li.dataset.jour.replaceAll('-', ''), genre = t('.lq');
    const titre = `Lorcana, ${/^LQ|^$/.test(genre) ? 'championnat de set' : genre.toLowerCase()} : ${t('.ou strong')}`;
    // 75 octets au plus par ligne (RFC 5545) : 35 caractères, accentués ou non, y tiennent toujours
    const plier = x => x.match(/.{1,35}/gu).join('\r\n ');
    const texte = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//19 Lore//Boutiques//FR', 'BEGIN:VEVENT', `UID:playhub-${url.split('/').pop()}@19lore.fr`,
      `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, '')}`, `DTSTART:${jour}T${heure[1].padStart(2, '0')}${heure[2]}00`, `SUMMARY:${echappe(titre)}`,
      `LOCATION:${echappe([t('.ou strong'), t('.ville')].filter(Boolean).join(', '))}`, `DESCRIPTION:${echappe('Inscription et adresse : ' + url)}`, `URL:${url}`,
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-P1D', `DESCRIPTION:${echappe(titre)}`, 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'].map(plier).join('\r\n') + '\r\n';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([texte], { type: 'text/calendar' }));
    a.download = `lorcana-${li.dataset.jour}.ics`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  }
  document.addEventListener('click', ev => { const b = ev.target.closest('.agenda'); if (b) agenda(b.closest('li')); });   // aussi les copies affichées sous la carte

  const visibles = () => lignes.filter(l => l.vue);

  function filtrer() {
    const q = plat(champ.value), limite = new Date(), aujourdhui = iso(limite);
    limite.setDate(limite.getDate() + Number(dates.value));
    const pres = moi && rayon.value ? Number(rayon.value) : 0, fin = dates.value ? iso(limite) : '9999';
    for (const l of lignes) {
      l.vue = l.jour >= aujourdhui && l.jour <= fin && !(places.checked && l.reste === 0) && (!q || l.texte.includes(q))
        && (!region.value || l.region === region.value) && (!lq.value || l.lq === lq.value || l.genre.split(' ').includes(lq.value)) && (!pres || l.b.km <= pres);
    }
    const vues = visibles();
    $('n-champs').textContent = vues.length.toLocaleString('fr-FR');
    $('n-boutiques').textContent = new Set(vues.map(l => l.b)).size.toLocaleString('fr-FR');
    $('n-libres').textContent = vues.reduce((n, l) => n + (l.reste ?? 0), 0).toLocaleString('fr-FR');
    $('n-complets').textContent = vues.filter(l => l.reste === 0).length.toLocaleString('fr-FR');
    compte.textContent = vues.length ? pluriel(vues.length, 'tournoi') : 'Aucun tournoi ne correspond. Enlève un filtre ou élargis la distance.';
    ouverte = null;
    trier();
    montres = PREMIERS;
    limiter();
    if (!carte.hidden) montrerCarte();
  }

  function trier() {
    lignes.sort((a, b) => ordres[tri.value](a, b) || a.rang - b.rang);
    if (lignes.some((l, i) => liste.children[i] !== l.li)) liste.append(...lignes.map(l => l.li));   // même ordre : rien à redessiner
  }

  function limiter() {                 // après le tri : les premiers sont les plus proches, les plus tôt… selon le choix
    let n = 0;
    for (const l of lignes) l.li.hidden = !l.vue || ++n > montres;
    const reste = n - montres;
    plus.hidden = reste <= 0 || liste.hidden;
    plus.textContent = reste > SUITE ? `Afficher ${SUITE} tournois de plus (reste ${reste})` : reste > 1 ? `Afficher les ${reste} derniers tournois` : 'Afficher le dernier tournoi';
  }
  plus.addEventListener('click', () => {
    const premier = visibles()[montres];
    montres += SUITE;
    limiter();
    premier.li.querySelector('.agenda').focus({ preventScroll: true });      // clavier et lecteur d'écran : on reprend à la première ligne ajoutée
  });

  function montrerCarte() {
    const vues = visibles();
    if (moi && rayon.value && vues.length) choix.replaceChildren(fiches(vues)); else choix.innerHTML = invite;
    choix.scrollTop = 0;
    cadrer();
    dessiner();
  }

  function changerVue(vue) {
    carte.hidden = vue !== 'carte';
    liste.hidden = !carte.hidden;
    limiter();
    for (const b of boutons) b.setAttribute('aria-pressed', b.dataset.vue === vue);
    if (!carte.hidden) montrerCarte();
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
    if (region.value && vue === entiere) {                    // Suisse romande : pas de contour sur la carte, on cadre sur ses boutiques
      const points = lignes.filter(l => l.region === region.value && !Number.isNaN(l.b.x)).map(l => l.b);
      if (points.length) {
        const xs = points.map(b => b.x), ys = points.map(b => b.y), [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
        const cote = Math.max(x1 - x0, (y1 - y0) * entiere[2] / entiere[3], entiere[2] / 12) * 1.4, haut = cote * entiere[3] / entiere[2];
        vue = [(x0 + x1 - cote) / 2, (y0 + y1 - haut) / 2, cote, haut];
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
      if (Number.isNaN(b.x) || !b.lignes.some(l => l.vue)) continue;
      const proche = amas.find(a => Math.hypot(a.x - b.x, a.y - b.y) < 24 * px);
      if (proche) proche.b.push(b); else amas.push({ x: b.x, y: b.y, b: [b] });
    }
    points.replaceChildren(...amas.map(a => {
      const ns = 'http://www.w3.org/2000/svg', g = document.createElementNS(ns, 'g'), c = document.createElementNS(ns, 'circle'), t = document.createElementNS(ns, 'title');
      t.textContent = a.b.length > 1 ? `${a.b.length} boutiques` : a.b[0].nom;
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
    choix.replaceChildren(fiches(visibles().filter(l => a.b.includes(l.b))));
    choix.scrollTop = 0;
    choix.scrollIntoView({ block: 'nearest' });      // sur téléphone, le panneau est sous la carte
  }

  for (const c of [champ, region, dates, lq, places]) c.addEventListener('input', filtrer);
  const type = new URLSearchParams(location.search).get('type');                 // lien direct : boutiques.html?type=avant
  if ([...lq.options].some(o => o.value === type)) lq.value = type;
  rayon.addEventListener('input', situer);
  tri.addEventListener('input', filtrer);
  for (const b of boutons) b.addEventListener('click', () => changerVue(b.dataset.vue));
  champ.form.addEventListener('submit', ev => ev.preventDefault());
  new ResizeObserver(dessiner).observe(svg);
  filtrer();
}
