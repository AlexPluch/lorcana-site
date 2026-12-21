// Puzzles « gagne ce tour » : un clic sur une ligne de jeu montre sa correction. Une mauvaise réponse se barre et
// laisse réessayer ; la bonne montre aussi la leçon. Les puzzles résolus sont gardés dans le navigateur.
(() => {
  const CLE = 'lorcana-puzzles';
  const lire = () => { try { return JSON.parse(localStorage.getItem(CLE)) ?? {}; } catch { return {}; } };
  const resolus = lire();
  const articles = [...document.querySelectorAll('.puzzle')];
  const score = document.getElementById('score-puzzles');

  function afficherScore() {
    const n = articles.filter(a => resolus[a.id]).length;
    score.textContent = n ? `${n} puzzle${n > 1 ? 's' : ''} résolu${n > 1 ? 's' : ''} sur ${articles.length}.` : '';
  }

  function resoudre(article) {
    article.classList.add('resolu');
    article.querySelector('.lecon').hidden = false;
    for (const b of article.querySelectorAll('.choix-puzzle')) b.disabled = true;
  }

  for (const article of articles) {
    for (const b of article.querySelectorAll('.choix-puzzle')) {
      b.addEventListener('click', ev => {
        const juste = b.dataset.juste === 'true';
        b.classList.add(juste ? 'juste' : 'faux');
        const correction = b.nextElementSibling;
        correction.hidden = false;
        if (juste) {
          resoudre(article);
          resolus[article.id] = true;
          try { localStorage.setItem(CLE, JSON.stringify(resolus)); } catch { /* navigation privée */ }
          afficherScore();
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
})();
