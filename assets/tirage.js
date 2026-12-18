// Tirage au sort du premier joueur. Copié de assets/ vers docs/ par site.py.
// Au doigt : chacun pose un doigt, une encre est choisie. Sans écran tactile : une roulette passe d'un joueur à l'autre.
// Usage : tirage(joueurs, fin) avec joueurs = [{ nom, encre }] ; fin(i) est appelé seulement par la roulette, qui connaît les noms.
const tirage = (() => {
  const ATTENTE = 2500;
  // Symboles redessinés pour ce site d'après les motifs des encres du jeu. p = forme pleine, t = ruban, f = son contour, couleur de l'encre
  const FORMES = {
    ambre: '<path class="f" stroke-width="6.4" d="M20.5 22.5L18.5 24V30L23 36"/><path class="t" stroke-width="3.4" d="M20.5 22.5L18.5 24V30L23 36"/><path class="f" stroke-width="6.4" d="M43.5 22.5L45.5 24V30L41 36"/><path class="t" stroke-width="3.4" d="M43.5 22.5L45.5 24V30L41 36"/><path class="f" stroke-width="6.8" d="M19.5 45.5L36.5 29.5C40.5 25 37.5 18.5 32 14.5C26.5 18.5 23.5 25 27.5 29.5L44.5 45.5"/><path class="t" stroke-width="3.8" d="M19.5 45.5L36.5 29.5C40.5 25 37.5 18.5 32 14.5C26.5 18.5 23.5 25 27.5 29.5L44.5 45.5"/><path class="f" stroke-width="6.8" d="M25.5 39.850L36.5 29.5"/><path class="t" stroke-width="3.8" d="M25.5 39.850L36.5 29.5"/><path class="f" stroke-width="6.4" d="M25.5 43.5L32 49.5L38.5 43.5"/><path class="t" stroke-width="3.4" d="M25.5 43.5L32 49.5L38.5 43.5"/><path class="p" d="M32 22l3 3.5-3 3-3-3Z"/>',
    amethyste: '<path class="p" d="M32 32C25 29 24 18 33 14.5C40 12 47 17 48.5 24C44 19.5 38 19 36 23C34.5 26 35.5 29.5 32 32Z" transform="rotate(0 32 32)"/><path class="p" d="M32 32C25 29 24 18 33 14.5C40 12 47 17 48.5 24C44 19.5 38 19 36 23C34.5 26 35.5 29.5 32 32Z" transform="rotate(90 32 32)"/><path class="p" d="M32 32C25 29 24 18 33 14.5C40 12 47 17 48.5 24C44 19.5 38 19 36 23C34.5 26 35.5 29.5 32 32Z" transform="rotate(180 32 32)"/><path class="p" d="M32 32C25 29 24 18 33 14.5C40 12 47 17 48.5 24C44 19.5 38 19 36 23C34.5 26 35.5 29.5 32 32Z" transform="rotate(270 32 32)"/>',
    emeraude: '<path class="p" d="M32 12.5C32.600 17 34 18.5 38 19.5C34 20.5 32.600 22 32 27C31.400 22 30 20.5 26 19.5C30 18.5 31.400 17 32 12.5Z"/><path class="p" d="M17 30C24 26 31 30 31 39V50.5L24 46.5C29 43 29 35 23.5 34.5C20 34.5 18.5 38 20 43.5L17 42Z"/><path class="p" d="M47 24.5V42L33.5 50V39C33.5 33 36 30.5 40.5 30C38 34 41 37 44 35.5C47 33 44.5 25.5 39.5 22.5C42 22 45 22.5 47 24.5Z"/>',
    rubis: '<path class="p" d="M32 13.5L48 22.7V41.300L30 51.5C37 47 41.5 42.5 43.5 36.5C34 36.5 25 39 17 44.5C21 37.5 28.5 32 34 23.5C28 22.5 22 23.5 16.5 26.5V22.7Z"/><path class="p" d="M36.5 40.5C33.5 45 30 47.5 25.5 48.800L21.5 46.300C26 43 31 41.200 36.5 40.5Z"/>',
    saphir: '<path class="p" d="M32 11.5L36.5 18.5L32 21L27.5 18.5Z"/><path class="p" d="M32 52.5L36.5 45.5L32 43L27.5 45.5Z"/><path class="f" stroke-width="6.2" d="M19.200 23C23 17.5 34 21.5 40.5 29C47 36.5 48.5 44 44.800 46C41 48 30 43 23.5 35.5C18.5 29.5 17 25.5 19.200 23Z"/><path class="t" stroke-width="3.2" d="M19.200 23C23 17.5 34 21.5 40.5 29C47 36.5 48.5 44 44.800 46C41 48 30 43 23.5 35.5C18.5 29.5 17 25.5 19.200 23Z"/><path class="f" stroke-width="6.2" d="M44.800 23C41 17.5 30 21.5 23.5 29C17 36.5 15.5 44 19.200 46C23 48 34 43 40.5 35.5C45.5 29.5 47 25.5 44.800 23Z"/><path class="t" stroke-width="3.2" d="M44.800 23C41 17.5 30 21.5 23.5 29C17 36.5 15.5 44 19.200 46C23 48 34 43 40.5 35.5C45.5 29.5 47 25.5 44.800 23Z"/><path class="p" d="M32 25.5C32.600 30.5 33.5 31.5 37 32.5C33.5 33.5 32.600 34.5 32 39.5C31.400 34.5 30.5 33.5 27 32.5C30.5 31.5 31.400 30.5 32 25.5Z"/>',
    acier: '<path class="p" d="M30.7 14.5V31L28.7 38.5L21 33.5L25.5 41.5L30.7 44.5V50.5L17 42.5V36L19 34V29L17 27V21L22.5 18V33H25V17Z"/><path class="p" d="M30.7 14.5V31L28.7 38.5L21 33.5L25.5 41.5L30.7 44.5V50.5L17 42.5V36L19 34V29L17 27V21L22.5 18V33H25V17Z" transform="matrix(-1 0 0 1 64 0)"/>',
  };
  const NOMS = { ambre: 'Ambre', amethyste: 'Améthyste', emeraude: 'Émeraude', rubis: 'Rubis', saphir: 'Saphir', acier: 'Acier' };
  const embleme = encre => `<svg viewBox="0 0 64 64" aria-hidden="true"><path class="hexa" d="M32 4l24 14v28L32 60 8 46V18Z"/>${FORMES[encre]}</svg>`;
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
  function inonder(encre, x, y, texte) {                       // l'encre gagnante envahit l'écran depuis le gagnant
    etat = 'fini';
    flaque.style.background = `var(--f-${encre})`;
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
    inonder(elu.encre, elu.x, elu.y, `L’encre ${NOMS[elu.encre]} commence !`);
  }
  arene.addEventListener('pointerdown', ev => {
    if (etat !== 'doigts' || doigts.has(ev.pointerId)) return;
    const prises = [...doigts.values()].map(d => d.encre), libres = Object.keys(FORMES).filter(x => !prises.includes(x));
    if (!libres.length) return;                                // six encres, donc six doigts au plus
    const encre = libres[hasard(libres.length)], rond = document.createElement('div');
    rond.className = 'rond';
    rond.style.setProperty('--e', `var(--n-${encre})`);
    rond.innerHTML = embleme(encre);
    const d = { encre, rond };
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
      x.style.setProperty('--e', `var(--n-${j.encre})`);
      x.innerHTML = embleme(j.encre);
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
        inonder(joueurs[elu].encre, r.x + r.width / 2, r.y + r.height / 2, `Premier joueur : ${joueurs[elu].nom}`);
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
    boite.showModal();
    (mode = principal ? auDoigt : roulette)();
  };
})();
