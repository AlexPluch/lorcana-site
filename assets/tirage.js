// Tirage au sort du premier joueur. Copié de assets/ vers docs/ par site.py.
// Au doigt : chacun pose un doigt et reçoit les deux encres d'un deck. Sans écran tactile : une roulette passe d'un joueur à l'autre.
// Usage : tirage(joueurs, fin) avec joueurs = [{ nom, encres }] (une ou deux) ; fin(i) est appelé seulement par la roulette, qui connaît les noms.
const tirage = (() => {
  const ATTENTE = 2500;
  // Symboles redessinés d'après les icônes d'encre du jeu. p = plein blanc, e = creux, t = ruban, f = rainure (e et f : couleur de l'encre)
  const FORMES = {
    ambre: '<g transform="translate(0 1.3)"><path class="p" d="M24 36L27.6 39.3L29 38L31 40.2L36 39L40 36L43.2 40L32 51.3L20.8 40ZM32 40.9L29.3 43.6L32 46.3L34.7 43.6Z" fill-rule="evenodd"/><path class="p" d="M13.6 20.6L19.4 17.3L20.2 21.2L18 22L20.4 29.4L17.2 32.7Z"/><path class="p" d="M13.6 20.6L19.4 17.3L20.2 21.2L18 22L20.4 29.4L17.2 32.7Z" transform="matrix(-1 0 0 1 64 0)"/><path class="p" d="M22.3 29L24.4 32.7L19.6 39.8L23.6 46.2L14 40.5Z"/><path class="p" d="M22.3 29L24.4 32.7L19.6 39.8L23.6 46.2L14 40.5Z" transform="matrix(-1 0 0 1 64 0)"/><path class="t" stroke-width="4" d="M33.5 35.6C38 31 41.3 25 41.5 17.5L32 12.4L22.5 17.5"/><path class="f" stroke-width="6.6" d="M22.6 20C23.5 27 27.5 32.5 33 37.5"/><path class="t" stroke-width="4" d="M32 12.4L22.5 17.5C22.7 26 27 32 33 37.5L38 41.8"/><path class="p" d="M32 20L36.3 22.5L35 27.5L32 25L29 27.5L27.7 22.5Z"/></g>',
    amethyste: '<g transform="translate(0 1.3)"><path class="p" d="M32 12.6A18.4 18.4 0 1 1 31.99 12.6Z"/><path class="e" d="M39 12C28 12 19.3 19 20.2 27C20.8 31.5 24 33.2 26.7 31.6C28 30.7 27.8 29.5 26.3 29.7C24 28.5 23.8 25 25 22C27.5 16.5 32.5 13.5 39 12Z" transform="rotate(0 32 31)"/><path class="e" d="M39 12C28 12 19.3 19 20.2 27C20.8 31.5 24 33.2 26.7 31.6C28 30.7 27.8 29.5 26.3 29.7C24 28.5 23.8 25 25 22C27.5 16.5 32.5 13.5 39 12Z" transform="rotate(120 32 31)"/><path class="e" d="M39 12C28 12 19.3 19 20.2 27C20.8 31.5 24 33.2 26.7 31.6C28 30.7 27.8 29.5 26.3 29.7C24 28.5 23.8 25 25 22C27.5 16.5 32.5 13.5 39 12Z" transform="rotate(240 32 31)"/></g>',
    emeraude: '<g transform="translate(0 1.3)"><path class="p" d="M32 9.8C33 13.5 35 15.3 38 16.2C34.5 17.5 32.8 19.5 32 24.5C31.2 19.5 29.5 17.5 26 16.2C29 15.3 31 13.5 32 9.8Z"/><path class="p" d="M14 27C18 22.5 25 23 29 26.8C33 30.5 37 34 42 34.5C45 34.7 47.5 34.2 49.8 33.3V40.5L32 51L14 40.5Z"/><path class="p" d="M33.5 22C35.5 18.5 38 16.5 40.5 15.8C46.5 19 49.6 25 49.8 32.3C47.5 33 45 33.2 42.7 32.9C44.5 28.5 43 23.8 39.5 21.8C37.3 20.7 35.2 21 33.5 22Z"/><path class="e" d="M23.5 33C28 32.5 31.6 36 31.8 41.5C26.5 41.2 22.8 38 23.5 33Z"/><path class="f" stroke-width="1.2" d="M25.8 23.8C30.5 28 32.5 35 32.2 42V52"/><path class="f" stroke-width="1.2" d="M30 27C35 35.5 41 40.5 50.5 41"/><path class="f" stroke-width="1.2" d="M13.5 35.5C18 30.5 26 30.5 30 35.5"/><path class="f" stroke-width="1.2" d="M24 33C18.5 35.5 18.5 42 24 47"/><path class="f" stroke-width="1.2" d="M40.5 21.5C45 22.5 48 25.5 50 29.5"/></g>',
    rubis: '<g transform="translate(0 1.3)"><path class="p" d="M32 10.3L49.7 20.5V40.5L31 50.7C39 45 43.5 40 46.3 33C35 32.5 24 35 13.5 41.3C19 35.5 31 28 37 17C29 16.5 22 17.5 15 20.2Z"/><path class="p" d="M16 23.5C21 20.5 27 19.5 33 19.5C29 27 22 32 13.5 36.5C18 31.5 23 27 24.5 24C22 23 19 23 16 23.5Z"/><path class="p" d="M18.5 42.7C25 38 33 35.5 42.5 35C39 41 36 44.5 29.5 47.8C32.5 45 34 43 34 40.5C29 39.5 24 40.5 18.5 42.7Z"/></g>',
    saphir: '<g transform="translate(0 1.3)"><path class="p" d="M32 10.2L37.3 16.3L32 19.5L26.7 16.3Z"/><path class="p" d="M32 50.8L37.3 44.7L32 41.5L26.7 44.7Z"/><path class="p" d="M32 21.5L34.3 27.7L37 30.5L34.3 33.3L32 39.5L29.7 33.3L27 30.5L29.7 27.7Z"/><path class="f" stroke-width="5.4" d="M47.7 21.5L48.1 22.6L48.1 24.0L47.7 25.5L47.0 27.1L45.8 28.9L44.4 30.6L42.6 32.4L40.6 34.1L38.3 35.8L35.9 37.3L33.4 38.6L30.9 39.7L28.4 40.6L25.9 41.3L23.7 41.7L21.6 41.8L19.8 41.6L18.3 41.2L17.1 40.5L16.3 39.5L15.9 38.4L15.9 37.0L16.3 35.5L17.0 33.9L18.2 32.1L19.6 30.4L21.4 28.6L23.4 26.9L25.7 25.2L28.1 23.7L30.6 22.4L33.1 21.3L35.6 20.4L38.1 19.7L40.3 19.3L42.4 19.2L44.2 19.4L45.7 19.8L46.9 20.5L47.7 21.5Z"/><path class="t" stroke-width="3.3" d="M47.7 21.5L48.1 22.6L48.1 24.0L47.7 25.5L47.0 27.1L45.8 28.9L44.4 30.6L42.6 32.4L40.6 34.1L38.3 35.8L35.9 37.3L33.4 38.6L30.9 39.7L28.4 40.6L25.9 41.3L23.7 41.7L21.6 41.8L19.8 41.6L18.3 41.2L17.1 40.5L16.3 39.5L15.9 38.4L15.9 37.0L16.3 35.5L17.0 33.9L18.2 32.1L19.6 30.4L21.4 28.6L23.4 26.9L25.7 25.2L28.1 23.7L30.6 22.4L33.1 21.3L35.6 20.4L38.1 19.7L40.3 19.3L42.4 19.2L44.2 19.4L45.7 19.8L46.9 20.5L47.7 21.5Z"/><path class="f" stroke-width="5.4" d="M47.7 39.5L46.9 40.5L45.7 41.2L44.2 41.6L42.4 41.8L40.3 41.7L38.1 41.3L35.6 40.6L33.1 39.7L30.6 38.6L28.1 37.3L25.7 35.8L23.4 34.1L21.4 32.4L19.6 30.6L18.2 28.9L17.0 27.1L16.3 25.5L15.9 24.0L15.9 22.6L16.3 21.5L17.1 20.5L18.3 19.8L19.8 19.4L21.6 19.2L23.7 19.3L25.9 19.7L28.4 20.4L30.9 21.3L33.4 22.4L35.9 23.7L38.3 25.2L40.6 26.9L42.6 28.6L44.4 30.4L45.8 32.1L47.0 33.9L47.7 35.5L48.1 37.0L48.1 38.4L47.7 39.5Z"/><path class="t" stroke-width="3.3" d="M47.7 39.5L46.9 40.5L45.7 41.2L44.2 41.6L42.4 41.8L40.3 41.7L38.1 41.3L35.6 40.6L33.1 39.7L30.6 38.6L28.1 37.3L25.7 35.8L23.4 34.1L21.4 32.4L19.6 30.6L18.2 28.9L17.0 27.1L16.3 25.5L15.9 24.0L15.9 22.6L16.3 21.5L17.1 20.5L18.3 19.8L19.8 19.4L21.6 19.2L23.7 19.3L25.9 19.7L28.4 20.4L30.9 21.3L33.4 22.4L35.9 23.7L38.3 25.2L40.6 26.9L42.6 28.6L44.4 30.4L45.8 32.1L47.0 33.9L47.7 35.5L48.1 37.0L48.1 38.4L47.7 39.5Z"/><path class="f" stroke-width="5.4" d="M23.9 26.5L25.2 25.6L26.5 24.7L27.8 23.9L29.2 23.1L30.6 22.4L32.0 21.8L33.4 21.2L34.8 20.6L36.2 20.2L37.5 19.8L38.8 19.6L40.1 19.4"/><path class="t" stroke-width="3.3" d="M23.9 26.5L25.2 25.6L26.5 24.7L27.8 23.9L29.2 23.1L30.6 22.4L32.0 21.8L33.4 21.2L34.8 20.6L36.2 20.2L37.5 19.8L38.8 19.6L40.1 19.4"/><path class="f" stroke-width="5.4" d="M40.1 34.5L38.8 35.4L37.5 36.3L36.2 37.1L34.8 37.9L33.4 38.6L32.0 39.2L30.6 39.8L29.2 40.4L27.8 40.8L26.5 41.2L25.2 41.4L23.9 41.6"/><path class="t" stroke-width="3.3" d="M40.1 34.5L38.8 35.4L37.5 36.3L36.2 37.1L34.8 37.9L33.4 38.6L32.0 39.2L30.6 39.8L29.2 40.4L27.8 40.8L26.5 41.2L25.2 41.4L23.9 41.6"/></g>',
    acier: '<g transform="translate(0 1.3)"><path class="p" d="M32 10.2L23 14.5V30.5H20.8V16.2L14 20V26L15.5 28V33.5L13.5 35.2V41L32 51.3Z"/><path class="p" d="M32 10.2L23 14.5V30.5H20.8V16.2L14 20V26L15.5 28V33.5L13.5 35.2V41L32 51.3Z" transform="matrix(-1 0 0 1 64 0)"/><path class="f" stroke-width="1.7" d="M32 9V39"/><path class="e" d="M32.2 46L19.5 39.6L27.6 41L24 34.2L30.4 39.2L32.2 37Z"/><path class="e" d="M32.2 46L19.5 39.6L27.6 41L24 34.2L30.4 39.2L32.2 37Z" transform="matrix(-1 0 0 1 64 0)"/></g>',
  };
  const NOMS = { ambre: 'Ambre', amethyste: 'Améthyste', emeraude: 'Émeraude', rubis: 'Rubis', saphir: 'Saphir', acier: 'Acier' };
  // Un joueur = un deck : ses deux encres côte à côte (une seule si le compteur n'en a qu'une)
  const embleme = encres => `<svg viewBox="0 0 ${16 + 48 * encres.length} 64" aria-hidden="true">${encres.map((x, i) => `<g transform="translate(${48 * i})" style="--e:var(--n-${x})"><path class="hexa" d="M32 4l24 14v28L32 60 8 46V18Z"/>${FORMES[x]}</g>`).join('')}</svg>`;
  const nomPaire = encres => encres.map(x => NOMS[x]).join('/');
  const TOUTES = Object.keys(FORMES), PAIRES = TOUTES.flatMap((a, i) => TOUTES.slice(i + 1).map(b => [a, b]));
  const hasard = n => crypto.getRandomValues(new Uint32Array(1))[0] % n;

  const boite = document.createElement('dialog');
  boite.id = 'tirage';
  boite.setAttribute('aria-label', 'Tirage au sort du premier joueur');
  boite.innerHTML = `<div class="flaque"></div><div class="arene"></div><p class="annonce" role="status"></p>
<p class="actions"><button type="button" data-a="encore" hidden>Recommencer</button><button type="button" data-a="roulette">Tirer sans les doigts</button><button type="button" data-a="fermer">Fermer</button></p>`;
  document.body.append(boite);
  const arene = boite.querySelector('.arene'), flaque = boite.querySelector('.flaque'), annonce = boite.querySelector('.annonce');
  const bouton = a => boite.querySelector(`[data-a=${a}]`);

  let joueurs = [], fin = null, doigts = new Map(), minuterie = null, etat = 'doigts';

  function vider() {
    clearTimeout(minuterie);
    doigts = new Map();
    arene.replaceChildren();
    boite.classList.remove('compte');
    flaque.classList.remove('monte');
    bouton('encore').hidden = true;
  }
  function inonder(encres, x, y, texte) {                      // les encres du gagnant envahissent l'écran depuis le gagnant
    etat = 'fini';
    flaque.style.background = `linear-gradient(115deg, var(--f-${encres[0]}) 50%, var(--f-${encres.at(-1)}) 50%)`;
    flaque.style.setProperty('--px', `${x}px`); flaque.style.setProperty('--py', `${y}px`);
    void flaque.offsetWidth;
    flaque.classList.add('monte');
    annonce.textContent = texte;
    bouton('encore').hidden = false;
    if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.([60, 60, 220]);
  }

  // --- Au doigt
  function auDoigt() {
    vider();
    etat = 'doigts';
    annonce.textContent = 'Posez chacun un doigt sur l’écran';
    bouton('roulette').hidden = false; bouton('roulette').textContent = 'Tirer sans les doigts';
  }
  function relancer() {                                        // un doigt arrive ou part : le compte à rebours repart
    clearTimeout(minuterie);
    boite.classList.remove('compte');
    const n = doigts.size;
    annonce.textContent = n === 0 ? 'Posez chacun un doigt sur l’écran' : n === 1 ? 'Il faut au moins deux doigts' : 'Ne bougez plus…';
    if (n < 2) return;
    void arene.offsetWidth;                                    // relance l'animation des anneaux
    boite.classList.add('compte');
    minuterie = setTimeout(choisir, ATTENTE);
  }
  function choisir() {
    const tous = [...doigts.values()], elu = tous[hasard(tous.length)];
    for (const d of tous) d.rond.classList.add(d === elu ? 'elu' : 'perdu');
    boite.classList.remove('compte');
    inonder(elu.encres, elu.x, elu.y, `${nomPaire(elu.encres)} commence !`);
  }
  arene.addEventListener('pointerdown', ev => {
    if (etat !== 'doigts' || doigts.has(ev.pointerId)) return;
    if (doigts.size >= 6) return;                              // six doigts au plus, comme avant : l'écran d'un téléphone est plein
    const prises = [...doigts.values()].map(d => d.encres), libres = PAIRES.filter(p => !prises.includes(p));
    const neuves = libres.filter(p => !prises.flat().some(x => p.includes(x)));   // jusqu'à trois joueurs, aucune encre en commun si possible
    const choix = neuves.length ? neuves : libres, encres = choix[hasard(choix.length)], rond = document.createElement('div');
    rond.className = 'rond';
    rond.style.setProperty('--e', `var(--n-${encres[0]})`); rond.style.setProperty('--e2', `var(--n-${encres[1]})`);
    rond.innerHTML = embleme(encres);
    const d = { encres, rond };
    doigts.set(ev.pointerId, d);
    placer(d, ev);
    arene.append(rond);
    relancer();
  });
  function placer(d, ev) {
    d.x = ev.clientX; d.y = ev.clientY;
    d.rond.style.left = `${d.x}px`; d.rond.style.top = `${d.y}px`;
  }
  arene.addEventListener('pointermove', ev => { const d = doigts.get(ev.pointerId); if (d && etat === 'doigts') placer(d, ev); });
  const lever = ev => {
    const d = doigts.get(ev.pointerId);
    if (!d || etat !== 'doigts') return;                       // après le tirage, les doigts peuvent partir
    doigts.delete(ev.pointerId);
    d.rond.remove();
    relancer();
  };
  arene.addEventListener('pointerup', lever);
  arene.addEventListener('pointercancel', lever);
  arene.addEventListener('contextmenu', ev => ev.preventDefault());   // appui long sur Android

  // --- Roulette
  function roulette() {
    vider();
    etat = 'roulette';
    bouton('roulette').hidden = !tactile; bouton('roulette').textContent = 'Tirer avec les doigts';
    annonce.textContent = 'L’encre choisit…';
    const ligne = document.createElement('div');
    ligne.className = 'ligne';
    const jetons = joueurs.map(j => {
      const x = document.createElement('div'), nom = document.createElement('strong');
      x.className = 'jeton';
      x.innerHTML = embleme(j.encres);
      nom.textContent = j.nom;
      x.append(nom);
      return x;
    });
    ligne.append(...jetons);
    arene.append(ligne);
    const elu = hasard(joueurs.length), pas = joueurs.length * Math.ceil(14 / joueurs.length) + elu;   // le gagnant est tiré avant ; la roulette s'arrête dessus
    const avancer = k => {
      jetons.forEach((x, i) => x.classList.toggle('vise', i === k % joueurs.length));
      if (k < pas) { minuterie = setTimeout(avancer, 70 + 330 * (k / pas) ** 3, k + 1); return; }
      minuterie = setTimeout(() => {
        const r = jetons[elu].querySelector('svg').getBoundingClientRect();
        jetons.forEach((x, i) => x.classList.add(i === elu ? 'elu' : 'perdu'));
        inonder(joueurs[elu].encres, r.x + r.width / 2, r.y + r.height / 2, `Premier joueur : ${joueurs[elu].nom}`);
        fin(elu);
      }, 450);
    };
    avancer(0);
  }

  // Ordinateur à écran tactile : la souris reste le pointeur principal, donc roulette d'abord, doigts en option
  const tactile = navigator.maxTouchPoints > 1, principal = tactile && matchMedia('(pointer: coarse)').matches;
  let mode = auDoigt;
  boite.addEventListener('click', ev => {
    const a = ev.target.closest('button')?.dataset.a;
    if (a === 'fermer') boite.close();
    else if (a === 'roulette') (mode = mode === roulette ? auDoigt : roulette)();
    else if (a === 'encore') mode();
  });
  boite.addEventListener('close', vider);
  return (liste, rappel) => {
    joueurs = liste; fin = rappel;
    boite.showModal(); Lorcana.retour(boite);
    (mode = principal ? auDoigt : roulette)();
  };
})();
