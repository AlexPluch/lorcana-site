// Magie de l'encre : poussière de Glimmers dans le bandeau, traînée d'étincelles, gerbes au clic.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// « Magie » allumée ou éteinte : <html data-magie>, posé dans <head> (choix gardé, sinon réglage « animations réduites » du système).
const Magie = (() => {
  const racine = document.documentElement;
  const OR = '#ffc24a';
  const active = () => racine.dataset.magie === 'on';

  // Une étincelle est dessinée une fois par couleur sur un petit canvas, puis recopiée : bien moins coûteux qu'un flou par image.
  const sprites = new Map();
  function sprite(couleur, etoile) {
    const cle = couleur + etoile;
    if (sprites.has(cle)) return sprites.get(cle);
    const t = 64, c = Object.assign(document.createElement('canvas'), { width: t, height: t }), g = c.getContext('2d');
    const halo = g.createRadialGradient(t / 2, t / 2, 0, t / 2, t / 2, t / 2);
    halo.addColorStop(0, '#fff'); halo.addColorStop(0.12, couleur); halo.addColorStop(0.4, couleur + '55'); halo.addColorStop(1, couleur + '00');
    g.fillStyle = halo; g.fillRect(0, 0, t, t);
    if (etoile) {   // l'étoile à quatre branches du logo
      g.fillStyle = '#fff';
      g.beginPath(); g.moveTo(t / 2, 4);
      for (const [x, y] of [[36, 28], [60, 32], [36, 36], [32, 60], [28, 36], [4, 32], [28, 28]]) g.lineTo(x, y);
      g.closePath(); g.globalAlpha = 0.85; g.fill();
    }
    sprites.set(cle, c);
    return c;
  }

  // Un « feu » : un canvas et ses particules. fond = poussière permanente (bandeau) ; sans fond, il s'éteint quand tout est retombé.
  function feu(canvas, { fond = false, couleurs = () => [OR], textes = '' } = {}) {
    const g = canvas.getContext('2d');
    let largeur = 0, hauteur = 0, parts = [], boucle = 0, avant = 0, visible = true, trace = [], couleurTrace = OR, calmes = [];
    // Zones de texte du bandeau (titre, phrase, sous-menu) : les particules y passent presque effacées, pour ne pas gêner la lecture.
    const mesurer = () => {
      const o = canvas.getBoundingClientRect(), m = 10;
      calmes = textes ? [...canvas.parentElement.querySelectorAll(textes)].map(el => el.getBoundingClientRect())
        .filter(r => r.width && r.height).map(r => [r.left - o.left - m, r.top - o.top - m, r.right - o.left + m, r.bottom - o.top + m]) : [];
    };
    const auCalme = (x, y) => calmes.some(([a, b, c, d]) => x > a && x < c && y > b && y < d);
    const taille = () => {
      const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
      largeur = r.width; hauteur = r.height;
      canvas.width = Math.round(largeur * dpr); canvas.height = Math.round(hauteur * dpr);
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (fond) semer();
      mesurer();
    };
    const hasard = (a, b) => a + Math.random() * (b - a);
    const choisir = l => hexa(l[Math.floor(Math.random() * l.length)]);
    function poussiere(y = hasard(0, hauteur)) {
      return { x: hasard(0, largeur), y, vx: 0, vy: -hasard(6, 22), r: hasard(5, 13), phase: hasard(0, 7), vitesse: hasard(1, 3),
               couleur: choisir(couleurs()), vie: Infinity, age: 0, derive: hasard(8, 26), etoile: Math.random() < 0.12, fond: true };
    }
    function semer() {
      const n = Math.max(12, Math.min(largeur < 700 ? 22 : 56, Math.round(largeur * hauteur / 9000)));   // moins de poussière sur téléphone : la batterie d'abord
      parts = parts.filter(p => !p.fond);
      for (let i = 0; i < n; i++) parts.push(poussiere());
    }
    function etincelles(x, y, n, { force = 120, gravite = 60, cols = couleurs(), grand = 1 } = {}) {
      for (let i = 0; i < n; i++) {
        const angle = Math.random() * Math.PI * 2, v = hasard(0.25, 1) * force;
        parts.push({ x, y, vx: Math.cos(angle) * v, vy: Math.sin(angle) * v - force * 0.3, r: hasard(6, 16) * grand, phase: 0, vitesse: 0,
                     couleur: choisir(cols), vie: hasard(0.6, 1.3), age: 0, gravite, etoile: Math.random() < 0.4 });
      }
      lancer();
    }
    function image(t) {
      boucle = 0;
      const dt = Math.min(0.05, (t - (avant || t)) / 1000); avant = t;
      g.clearRect(0, 0, largeur, hauteur);
      ruban(t);
      g.globalCompositeOperation = 'lighter';
      for (const p of parts) {
        p.age += dt;
        if (p.fond) {
          p.y += p.vy * dt; p.x += Math.sin(t / 1000 * 0.6 + p.phase) * p.derive * dt;
          if (p.y < -20) Object.assign(p, poussiere(hauteur + 10));
          g.globalAlpha = 0.35 + 0.45 * (0.5 + 0.5 * Math.sin(t / 1000 * p.vitesse + p.phase));
        } else {
          p.vy += (p.gravite ?? 0) * dt; p.vx *= 0.98; p.x += p.vx * dt; p.y += p.vy * dt;
          g.globalAlpha = Math.max(0, 1 - p.age / p.vie);
        }
        if (auCalme(p.x, p.y)) g.globalAlpha *= 0.12;
        const s = p.r * (p.etoile ? 2.2 : 1);
        g.drawImage(sprite(p.couleur, p.etoile), p.x - s / 2, p.y - s / 2, s, s);
      }
      parts = parts.filter(p => p.age < p.vie);
      if ((parts.length || trace.length) && visible && !document.hidden && active()) lancer();
      else {   // boucle arrêtée (onglet caché, canvas hors écran, magie éteinte) : jamais d'étincelle figée à l'écran
        parts = parts.filter(p => p.fond); trace = []; avant = 0;   // avant = 0 ici seulement : dans lancer(), appelé à chaque image, il figerait tout (dt = 0)
        g.clearRect(0, 0, largeur, hauteur);
      }
    }
    // Traînée : un ruban d'encre lissé qui suit les 420 dernières ms du pointeur, s'affine et s'efface par la queue.
    const DUREE = 420;
    function ruban(t) {
      const maintenant = performance.now();
      trace = trace.filter(q => maintenant - q.t < DUREE);
      if (trace.length < 2) return;
      g.globalCompositeOperation = 'source-over';
      g.lineCap = 'round'; g.lineJoin = 'round';
      for (const [largeurMax, couleur, opacite] of [[16, couleurTrace, 0.16], [7, couleurTrace, 0.5], [2.4, couleurTrace === OR ? '#fff8e0' : '#ffe9b0', 0.95]]) {
        g.strokeStyle = couleur;
        for (let i = 1; i < trace.length - 1; i++) {   // milieu à milieu, courbe par le point : pas d'angle visible
          const a = trace[i - 1], b = trace[i], c = trace[i + 1];
          const jeunesse = 1 - (maintenant - b.t) / DUREE;    // 1 à la tête, 0 à la queue
          g.globalAlpha = opacite * jeunesse;
          g.lineWidth = Math.max(0.5, largeurMax * jeunesse);
          g.beginPath();
          g.moveTo((a.x + b.x) / 2, (a.y + b.y) / 2);
          g.quadraticCurveTo(b.x, b.y, (b.x + c.x) / 2, (b.y + c.y) / 2);
          g.stroke();
        }
      }
    }
    function suivre(x, y) {
      const der = trace[trace.length - 1];
      if (der && Math.hypot(x - der.x, y - der.y) < 3) return;
      trace.push({ x, y, t: performance.now() });
      if (trace.length > 64) trace.shift();
      lancer();
    }
    function lancer() { if (!boucle && active()) boucle = requestAnimationFrame(image); }
    new ResizeObserver(taille).observe(canvas);
    addEventListener('resize', mesurer);
    new IntersectionObserver(([x]) => { visible = x.isIntersecting; if (visible) lancer(); }).observe(canvas);
    document.addEventListener('visibilitychange', lancer);
    taille();
    return { etincelles, suivre, teinte: c => { couleurTrace = hexa(c); }, lancer, effacer: () => { trace = []; g.clearRect(0, 0, largeur, hauteur); } };
  }

  // Couleurs de la rubrique : texte du bandeau, fin du dégradé, et l'or du logo
  const hexa = v => /^#[0-9a-f]{6}$/i.test(v) ? v : '#ffffff';   // les sprites ajoutent une opacité en suffixe
  const rubrique = el => [OR, OR, hexa(getComputedStyle(el).getPropertyValue('--ad').trim()), '#ffffff'];

  let bandeau = null, voile = null;
  // Page outil (compteur) : pas de poussière ni de gerbe au clic pendant la partie, seulement la gerbe de victoire
  const sobre = !!document.getElementById('table');
  const tete = sobre ? null : document.querySelector('.tete');
  // La poussière attend que la page soit affichée et le navigateur au repos : elle ne retarde ni la lecture ni le premier clic.
  const auRepos = f => { const g = () => (window.requestIdleCallback ?? (h => setTimeout(h, 600)))(f, { timeout: 3000 }); document.readyState === 'complete' ? g() : addEventListener('load', g, { once: true }); };
  if (tete) auRepos(() => {
    const c = Object.assign(document.createElement('canvas'), { className: 'poussiere' });
    c.setAttribute('aria-hidden', 'true');
    tete.prepend(c);
    bandeau = feu(c, { fond: true, couleurs: () => rubrique(document.body), textes: 'h1, p, nav, form' });
    document.fonts?.ready.then(() => dispatchEvent(new Event('resize')));
    bandeau.teinte(document.body.classList.contains('ambre') ? '#7a2e0e' : OR);   // bandeau ambre clair : encre brune, sinon or
    let dernier = 0;
    tete.addEventListener('pointermove', ev => {   // ruban d'encre qui suit la souris ou le doigt, et quelques paillettes qui s'en détachent
      if (!active()) return;
      const r = c.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
      bandeau.suivre(x, y);
      if (ev.timeStamp - dernier < 90) return;
      dernier = ev.timeStamp;
      bandeau.etincelles(x, y, 1, { force: 18, gravite: 25, grand: 0.55 });
    });
    tete.addEventListener('pointerleave', () => bandeau.lancer());
    bandeau.lancer();
  });

  // Gerbes au-dessus de toute la page (clic, victoire au compteur) : un canvas posé seulement le temps qu'il faut
  function gerbe(x, y, { n = 18, couleurs, force = 160, grand = 1 } = {}) {
    if (!active()) return;
    if (!voile) {
      const c = Object.assign(document.createElement('canvas'), { className: 'voile-magie' });
      c.setAttribute('aria-hidden', 'true');
      document.body.append(c);
      voile = feu(c);
    }
    voile.etincelles(x, y, n, { force, gravite: 220, cols: couleurs ?? rubrique(document.body), grand });
  }
  if (!sobre) document.addEventListener('pointerdown', ev => {
    // Seulement les boutons et liens de navigation : un clic dans le contenu ne doit pas faire passer d'étincelles sur le texte
    const cible = ev.target.closest('.tete button, .tete a, nav a, .tuile');
    if (cible && !cible.disabled) gerbe(ev.clientX, ev.clientY, { n: 10, force: 110 });
  });

  // Interrupteur dans l'en-tête
  const bouton = document.getElementById('magie');
  function appliquer(oui, garder) {
    racine.dataset.magie = oui ? 'on' : 'off';
    if (garder) try { localStorage.setItem('lorcana-magie', racine.dataset.magie); } catch {}
    if (bouton) {
      bouton.setAttribute('aria-pressed', oui);
      bouton.title = oui ? 'Éteindre la magie de l’encre' : 'Allumer la magie de l’encre';
    }
    if (oui) bandeau?.lancer(); else bandeau?.effacer();
    document.dispatchEvent(new Event('magie'));
  }
  if (bouton) {
    bouton.hidden = false;
    bouton.addEventListener('click', ev => {
      appliquer(!active(), true);
      if (active() && !sobre) { const r = bouton.getBoundingClientRect(); gerbe(r.left + r.width / 2, r.top + r.height / 2, { n: 28, force: 200, couleurs: [OR, '#fff'] }); }
    });
  }
  appliquer(active(), false);

  return { active, gerbe };
})();
