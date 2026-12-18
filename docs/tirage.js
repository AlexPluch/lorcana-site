// Tirage au sort du premier joueur. Copié de assets/ vers docs/ par site.py.
// Au doigt : chacun pose un doigt, une encre est choisie. Sans écran tactile : une roulette passe d'un joueur à l'autre.
// Usage : tirage(joueurs, fin) avec joueurs = [{ nom, encre }] ; fin(i) est appelé seulement par la roulette, qui connaît les noms.
const tirage = (() => {
  const ATTENTE = 2500;
  // Symboles dessinés pour ce site (pas ceux du jeu), dans un hexagone
  const FORMES = {
    ambre: 'M32 17v6M32 41v6M17 32h6M41 32h6M21.5 21.5l4 4M38.500 38.500l4 4M42.500 21.500l-4 4M25.500 38.500l-4 4M26 32a6 6 0 1 0 12 0a6 6 0 1 0-12 0',
    amethyste: 'M32 32c0-3 5-3 5 1 0 6-11 6-11-1 0-10 17-10 17 1 0 8-6 13-13 13',
    emeraude: 'M20 44c-1-16 8-25 25-25 0 17-9 26-25 25ZM20 44l14-14',
    rubis: 'M32 17c2 8 11 11 11 20a11 11 0 0 1-22 0c0-5 3-7 5-11 1 3 2 4 4 5 2-4 3-8 2-14Z',
    saphir: 'M22 21h20l6 8-16 18-16-18ZM16 29h32M26 29l6 18 6-18',
    acier: 'M32 17l13 5v9c0 8-5 13-13 16-8-3-13-8-13-16v-9ZM32 17v30',
  };
  const NOMS = { ambre: 'Ambre', amethyste: 'Améthyste', emeraude: 'Émeraude', rubis: 'Rubis', saphir: 'Saphir', acier: 'Acier' };
  const embleme = encre => `<svg viewBox="0 0 64 64" aria-hidden="true"><path class="hexa" d="M32 4l24 14v28L32 60 8 46V18Z"/><path d="${FORMES[encre]}"/></svg>`;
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
