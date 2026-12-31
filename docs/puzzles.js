// Puzzles « gagne ce tour » : un clic sur une ligne de jeu montre sa correction. Une mauvaise réponse se barre et
// laisse réessayer ; la bonne montre aussi la leçon. Les puzzles résolus sont gardés dans le navigateur.
(() => {
  const CLE = 'lorcana-puzzles';
  const lire = () => { try { return JSON.parse(localStorage.getItem(CLE)) ?? {}; } catch { return {}; } };
  const resolus = lire();
  const articles = [...document.querySelectorAll('.puzzle')];
  const score = document.getElementById('score-puzzles');

  // La page montre la liste des puzzles : un toucher sur un titre ouvre la situation. Sans JavaScript, tout reste ouvert.
  // « until-found » : la recherche du navigateur (Ctrl+F) trouve le texte replié et l'ouvre.
  const titres = new Map(articles.map(a => [a, a.querySelector('h2').textContent.trim()]));
  const plis = new Map();
  for (const a of articles) {
    const h2 = a.querySelector('h2'), info = a.querySelector(':scope > .info'), corps = Lorcana.creer('div', { className: 'corps-puzzle', id: 'corps-' + a.id });
    corps.append(...[...a.children].filter(x => x !== h2 && x !== info));
    a.append(corps);
    const b = Lorcana.creer('button', { type: 'button', className: 'titre-puzzle' }, ...h2.childNodes);
    b.setAttribute('aria-controls', corps.id);
    h2.replaceChildren(b);
    b.addEventListener('click', () => plier(a, !corps.hidden));
    corps.addEventListener('beforematch', () => plier(a, false));
    plis.set(a, { b, corps });
    plier(a, true);
  }
  function plier(a, ferme) {
    const { b, corps } = plis.get(a);
    if (ferme) corps.setAttribute('hidden', 'until-found'); else corps.removeAttribute('hidden');
    b.setAttribute('aria-expanded', String(!ferme));
    a.classList.toggle('plie', ferme);
  }
  function aller(a, focus = false) {
    if (a.hidden) choisir('');                                  // le filtre en cours le cachait
    plier(a, false);
    a.scrollIntoView({ block: 'start' });
    if (focus) plis.get(a).b.focus({ preventScroll: true });
  }
  const selonAdresse = () => { const a = articles.find(x => '#' + x.id === location.hash); if (a) aller(a); };
  addEventListener('hashchange', selonAdresse);

  const marquer = a => { if (!a.querySelector('.fait')) a.querySelector(':scope > .info').append(Lorcana.creer('span', { className: 'fait', textContent: ' · ✔ résolu' })); };
  for (const a of articles) if (resolus[a.id]) marquer(a);

  function afficherScore() {
    const n = articles.filter(a => resolus[a.id]).length;
    score.textContent = n ? `${n} puzzle${n > 1 ? 's' : ''} résolu${n > 1 ? 's' : ''} sur ${articles.length}.` : '';
  }

  function resoudre(article) {
    article.classList.add('resolu');
    marquer(article);
    const suivant = [...articles.slice(articles.indexOf(article) + 1), ...articles].find(a => !a.hidden && !resolus[a.id] && a !== article);
    if (suivant && !article.querySelector('.puzzle-suivant')) {
      const b = Lorcana.creer('button', { type: 'button', className: 'second puzzle-suivant', textContent: 'Puzzle suivant : ' + titres.get(suivant).replace(/^\d+\. /, '') });
      b.addEventListener('click', () => { plier(article, true); aller(suivant, true); });
      plis.get(article).corps.append(b);
    }
    for (const l of article.querySelectorAll('.lecon')) l.hidden = false;   // la leçon et, s'il y en a une, la règle
    for (const b of article.querySelectorAll('.choix-puzzle')) b.disabled = true;
  }

  // Puzzle du jour : le même pour tout le monde, la liste tourne d'un puzzle par jour. Série gardée dans ce navigateur.
  const DEFI = 'lorcana-defi';
  const lireDefi = () => { try { return JSON.parse(localStorage.getItem(DEFI))?.puzzle ?? {}; } catch { return {}; } };
  const auj = Lorcana.dateDuJour();
  const duJour = articles[Lorcana.numeroDuJour() % articles.length];
  const bandeau = document.getElementById('puzzle-du-jour');
  let essais = 0;
  duJour.classList.add('du-jour');
  plis.get(duJour).b.append(' ', Lorcana.creer('span', { className: 'etiquette-jour', textContent: 'Puzzle du jour' }));

  function texteDuPartage(d) {
    const adresse = (document.querySelector('link[rel=canonical]')?.href ?? location.href.split(/[?#]/)[0]) + '#' + duJour.id;
    const comment = d.essais === 1 ? 'trouvé du premier coup' : `trouvé en ${d.essais} essais`;
    return `19 Lore, puzzle du ${Lorcana.jourCourt()} : ${comment} ${'🟥'.repeat(d.essais - 1)}🟩\n${adresse}`;
  }
  function afficherBandeau() {
    const d = lireDefi(), fait = d.jour === auj;
    const titre = titres.get(duJour);
    const lien = Lorcana.creer('a', { href: '#' + duJour.id, textContent: titre });
    lien.addEventListener('click', () => { if (location.hash === '#' + duJour.id) aller(duJour); });   // déjà dans l'adresse : pas de hashchange
    const etat = fait ? ` Fait : ${d.essais === 1 ? 'du premier coup' : `en ${d.essais} essais`}${d.serie > 1 ? `, série de ${d.serie} jours` : ''}.` : ' Un nouveau chaque jour, le même pour tout le monde.';
    bandeau.replaceChildren(Lorcana.creer('strong', { textContent: 'Puzzle du jour : ' }), lien, etat);
    if (fait) {
      const b = Lorcana.creer('button', { type: 'button', className: 'second', textContent: 'Partager mon résultat' });
      b.addEventListener('click', () => Lorcana.partager(texteDuPartage(d), b));
      bandeau.append(' ', b);
    }
    bandeau.hidden = false;
  }
  function noterDuJour() {
    const d = lireDefi();
    if (d.jour === auj) return;                                  // déjà joué aujourd'hui : on ne compte qu'une fois
    const serie = d.dernier === Lorcana.dateDuJour(-1) ? (d.serie ?? 0) + 1 : 1;
    try {
      const tout = JSON.parse(localStorage.getItem(DEFI)) ?? {};
      localStorage.setItem(DEFI, JSON.stringify({ ...tout, puzzle: { jour: auj, id: duJour.id, essais: essais + 1, serie, dernier: auj } }));
    } catch { /* navigation privée */ }
    afficherBandeau();
  }

  for (const article of articles) {
    for (const b of article.querySelectorAll('.choix-puzzle')) {
      b.addEventListener('click', ev => {
        const juste = b.dataset.juste === 'true';
        if (article === duJour) { if (juste) noterDuJour(); else essais++; }
        b.classList.add(juste ? 'juste' : 'faux');
        const correction = b.nextElementSibling;
        correction.hidden = false;
        if (juste) {
          resoudre(article);
          resolus[article.id] = true;
          try { localStorage.setItem(CLE, JSON.stringify(resolus)); } catch { /* navigation privée */ }
          afficherScore();
          document.dispatchEvent(new CustomEvent('son', { detail: 'victoire' }));
          if (typeof Magie !== 'undefined') {                    // gerbe de victoire (rien si la magie est coupée)
            const r = b.getBoundingClientRect();
            Magie.gerbe(r.left + r.width / 2, r.top + r.height / 2, { n: 36, force: 260, grand: 1.3 });
          }
        } else {
          b.disabled = true;
        }
        correction.focus({ preventScroll: true });   // la lecture d'écran annonce la correction
      });
    }
  }
  afficherScore();
  afficherBandeau();

  // Filtre par thème (deck ou règles), gardé dans l'adresse : puzzles.html?theme=Detectives
  const filtre = document.querySelector('.filtre-puzzles');
  function choisir(theme) {
    for (const b of filtre.querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.theme === theme));
    for (const a of articles) a.hidden = !!theme && a.dataset.theme !== theme;
    const url = new URL(location.href);
    if (theme) url.searchParams.set('theme', theme); else url.searchParams.delete('theme');
    history.replaceState(null, '', url);
  }
  if (filtre) {
    filtre.hidden = false;
    filtre.addEventListener('click', ev => { const b = ev.target.closest('button'); if (b) choisir(b.dataset.theme); });
    const demande = new URLSearchParams(location.search).get('theme') ?? '';
    if (filtre.querySelector(`button[data-theme="${CSS.escape(demande)}"]`)) choisir(demande);
  }
  selonAdresse();                                              // lien direct vers un puzzle
})();
