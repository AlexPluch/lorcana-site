// Best of : les moments de la page joués à la suite dans le lecteur YouTube, chacun de son début à sa fin.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// Rien n'est demandé au lecteur YouTube avant le clic, et aucune vidéo n'est copiée : le site donne seulement les secondes.
(() => {
  const $ = id => document.getElementById(id), bloc = $('best-of');
  if (!bloc) return;
  const moments = [...document.querySelectorAll('.moment')].map(m => ({ id: m.id, video: m.dataset.video, debut: +m.dataset.debut, fin: +m.dataset.fin,
    titre: m.querySelector('h2').textContent, situation: m.querySelector('.situation').textContent, chaine: m.dataset.chaine }));
  const boutons = [...bloc.querySelectorAll('[data-moment]')];
  let lecteur = null, pret = false, ici = 0, garde = 0, fini = false;
  bloc.hidden = false;

  function dire(texte, ...suite) { $('best-of-texte').replaceChildren(texte, ...suite); }
  function montrer() {
    const m = moments[ici];
    const lien = Object.assign(document.createElement('a'), { href: `#${m.id}`, textContent: "Lire l'explication" });
    dire(`${m.situation} `, lien, `. Vidéo de ${m.chaine}.`);
    boutons.forEach((b, i) => i === ici ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'));
    $('avant').disabled = ici === 0; $('apres').disabled = ici === moments.length - 1;
  }
  function jouer(i) {
    ici = i; fini = false; montrer();
    if (!lecteur) charger();
    else if (pret) lecteur.loadVideoById({ videoId: moments[i].video, startSeconds: moments[i].debut });
  }
  function suivant() {
    if (fini) return;
    fini = true;
    if (ici < moments.length - 1) jouer(ici + 1); else { lecteur.pauseVideo(); dire("C'est fini. Choisis un moment pour le revoir."); }
  }
  function surveiller() {                          // la fin de l'extrait : on passe au suivant ; si on a avancé soi-même bien plus loin, on laisse regarder
    const t = lecteur.getCurrentTime?.() ?? 0, m = moments[ici];
    if (lecteur.getVideoData?.().video_id === m.video && t >= m.fin && t < m.fin + 3) suivant();
  }
  function echec() {
    const m = moments[ici];
    dire('La vidéo ne se lance pas ici. ', Object.assign(document.createElement('a'), { href: `https://www.youtube.com/watch?v=${m.video}&t=${m.debut}s`, target: '_blank', rel: 'noopener', textContent: 'La voir sur YouTube' }), '.');
  }
  function charger() {
    const m = moments[ici], cadre = document.createElement('iframe');
    cadre.id = 'lecteur'; cadre.title = 'Lecteur YouTube : le best of'; cadre.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; cadre.allowFullscreen = true;
    cadre.referrerPolicy = 'strict-origin-when-cross-origin';          // YouTube refuse de lire (erreur 153) sans l'adresse du site
    cadre.src = `https://www.youtube-nocookie.com/embed/${m.video}?${new URLSearchParams({ enablejsapi: 1, origin: location.origin, autoplay: 1, playsinline: 1, rel: 0, hl: 'fr', start: m.debut })}`;
    $('ecran').replaceChildren(cadre); cadre.focus();
    lecteur = {};
    const init = () => { lecteur = new YT.Player(cadre, { events: {
      onReady: () => { pret = true; if (ici !== moments.indexOf(m)) jouer(ici); clearInterval(garde); garde = setInterval(surveiller, 400); },
      onStateChange: ev => { if (ev.data === 0) suivant(); },
      onError: echec } }); };
    if (window.YT?.Player) return init();
    window.onYouTubeIframeAPIReady = init;
    const s = Object.assign(document.createElement('script'), { src: 'https://www.youtube.com/iframe_api' });
    s.onerror = echec; document.head.append(s);
  }
  $('lancer').addEventListener('click', () => jouer(0));
  $('avant').addEventListener('click', () => jouer(ici - 1));
  $('apres').addEventListener('click', () => jouer(ici + 1));
  boutons.forEach((b, i) => b.addEventListener('click', () => { jouer(i); bloc.scrollIntoView({ block: 'nearest' }); }));
})();
