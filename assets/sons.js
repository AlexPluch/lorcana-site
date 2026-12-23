// Sons d'encre et de papier, fabriqués par le navigateur (Web Audio) : aucun fichier à télécharger, rien de Disney.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// Éteints par défaut. Les autres scripts demandent un son par l'événement « son » : detail = carte, lore, moins, victoire ou cloche.
(() => {
  const CLE = 'lorcana-sons', bouton = document.getElementById('sons');
  if (!bouton || !window.AudioContext) return;
  let actifs = false, ctx = null, sortie = null;
  try { actifs = localStorage.getItem(CLE) === 'on'; } catch { /* navigation privée */ }

  function ouvrir() {
    if (!ctx) {
      ctx = new AudioContext(); sortie = ctx.createGain(); sortie.gain.value = 0.5;
      const doux = ctx.createDynamicsCompressor(); sortie.connect(doux).connect(ctx.destination);
    }
    return ctx.resume();
  }
  // Une note de célesta : le son et son harmonique, attaque brève puis extinction
  function note(midi, quand = 0, volume = 0.2, duree = 0.5) {
    const t = ctx.currentTime + quand, f = 440 * 2 ** ((midi - 69) / 12);
    for (const [k, v] of [[1, 1], [3, 0.18]]) {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'sine'; o.frequency.value = f * k;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(volume * v, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + duree / k);
      o.connect(g).connect(sortie); o.start(t); o.stop(t + duree + 0.05);
    }
  }
  // Une carte qu'on retourne : un souffle de papier, du grave à l'aigu
  function papier() {
    const t = ctx.currentTime, d = 0.16, b = ctx.createBuffer(1, ctx.sampleRate * d, ctx.sampleRate), x = b.getChannelData(0);
    for (let i = 0; i < x.length; i++) x[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / x.length) ** 2;
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = b; f.type = 'bandpass'; f.Q.value = 0.8; f.frequency.setValueAtTime(1200, t); f.frequency.exponentialRampToValueAtTime(4200, t + d); g.gain.value = 0.35;
    s.connect(f).connect(g).connect(sortie); s.start(t);
  }
  const SONS = {
    carte: papier,
    lore: () => { note(76, 0, 0.16, 0.35); note(83, 0.07, 0.14, 0.5); },
    moins: () => note(64, 0, 0.14, 0.3),
    victoire: () => [67, 71, 74, 79, 83].forEach((n, i) => note(n, i * 0.09, 0.18, 0.9)),
    cloche: () => [0, 0.7, 1.4].forEach(q => { note(72, q, 0.3, 1.2); note(79, q, 0.18, 1.2); }),
  };
  const jouer = nom => { if (actifs && SONS[nom]) ouvrir().then(() => SONS[nom]()).catch(() => {}); };
  document.addEventListener('son', ev => jouer(ev.detail));

  function afficher() {
    bouton.setAttribute('aria-pressed', actifs);
    bouton.querySelector('span').textContent = actifs ? 'Couper les sons' : 'Activer les sons';
  }
  bouton.hidden = false;
  bouton.addEventListener('click', () => {
    actifs = !actifs;
    try { localStorage.setItem(CLE, actifs ? 'on' : 'off'); } catch { /* navigation privée */ }
    afficher(); jouer('lore');
  });
  afficher();
})();
