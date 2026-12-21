// Page Podcast : sauts de chapitre, vitesse, reprise là où on s'était arrêté,
// et commandes de l'écran verrouillé et de la voiture (Media Session).
(() => {
  const VITESSES = [1, 1.25, 1.5, 0.9];
  const cle = a => 'lorcana-podcast-' + a.getAttribute('src');

  document.querySelectorAll('.episode').forEach(ep => {
    const audio = ep.querySelector('audio');
    if (!audio) return;
    const sauts = [...ep.querySelectorAll('.saut')];
    const vitesse = ep.querySelector('.vitesse');

    // Reprise : la position est gardée dans le navigateur, effacée à la fin de l'épisode
    audio.addEventListener('loadedmetadata', () => {
      const t = Number(localStorage.getItem(cle(audio)) || 0);
      if (t > 5 && t < audio.duration - 5) audio.currentTime = t;
    }, { once: true });
    let dernier = 0;
    audio.addEventListener('timeupdate', () => {
      const t = audio.currentTime;
      if (Math.abs(t - dernier) > 5) { dernier = t; localStorage.setItem(cle(audio), String(Math.floor(t))); }
      // Chapitre en cours
      let i = -1;
      sauts.forEach((b, j) => { if (t + 0.5 >= Number(b.dataset.debut)) i = j; });
      sauts.forEach((b, j) => b.toggleAttribute('aria-current', j === i));
    });
    audio.addEventListener('ended', () => localStorage.removeItem(cle(audio)));

    sauts.forEach(b => b.addEventListener('click', () => {
      audio.currentTime = Number(b.dataset.debut);
      audio.play();
    }));

    vitesse.addEventListener('click', () => {
      const v = VITESSES[(VITESSES.indexOf(audio.playbackRate) + 1) % VITESSES.length] || 1;
      audio.playbackRate = v;
      vitesse.textContent = 'Vitesse ' + String(v).replace('.', ',') + '×';
    });

    // Un seul épisode à la fois, et les commandes du système pour celui qui joue
    audio.addEventListener('play', () => {
      document.querySelectorAll('.episode audio').forEach(x => { if (x !== audio) x.pause(); });
      if (!('mediaSession' in navigator)) return;
      navigator.mediaSession.metadata = new MediaMetadata({
        title: audio.dataset.titre, artist: "L'Encre du lundi", album: 'Lorcana, ' + audio.dataset.date,
        artwork: [{ src: 'icone-512.png', sizes: '512x512', type: 'image/png' }]
      });
      const bouger = d => () => { audio.currentTime = Math.max(0, Math.min(audio.duration, audio.currentTime + d)); };
      navigator.mediaSession.setActionHandler('seekbackward', bouger(-15));
      navigator.mediaSession.setActionHandler('seekforward', bouger(15));
      const chapitre = sens => () => {
        const debuts = sauts.map(b => Number(b.dataset.debut));
        const t = audio.currentTime;
        const cible = sens > 0 ? debuts.find(d => d > t + 1) : [...debuts].reverse().find(d => d < t - 3);
        audio.currentTime = cible ?? (sens > 0 ? audio.currentTime : 0);
      };
      navigator.mediaSession.setActionHandler('nexttrack', chapitre(1));
      navigator.mediaSession.setActionHandler('previoustrack', chapitre(-1));
    });
  });
})();
