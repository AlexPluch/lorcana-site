// Quiz des mots-clés : une définition, quatre noms possibles, dix questions par partie.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/. Données : <script id="mots"> (assets/mots-cles.json).
(() => {
  const $ = id => document.getElementById(id);
  const mots = JSON.parse($('mots').textContent);
  const QUESTIONS = Math.min(10, mots.length);
  const melanger = t => { const x = [...t]; for (let i = x.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [x[i], x[j]] = [x[j], x[i]]; } return x; };
  const record = () => { try { return Number(localStorage.getItem('lorcana-quiz')) || 0; } catch { return 0; } };
  let ordre, n, score, repondu;

  function afficherScore() {
    $('score').textContent = `${score} bonne${score > 1 ? 's' : ''} réponse${score > 1 ? 's' : ''}`;
  }

  function poser() {
    const bon = ordre[n];
    repondu = false;
    $('numero').textContent = `Question ${n + 1} sur ${QUESTIONS}`;
    // Le nom du mot-clé ne doit pas apparaître dans sa propre définition (« … avec Rempart … »)
    const motif = new RegExp(bon.nom.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    $('definition').textContent = bon.definition.replace(motif, '…');
    $('retour').textContent = ''; $('detail').replaceChildren();
    $('suivante').hidden = true;
    const propositions = melanger([bon, ...melanger(mots.filter(m => m !== bon)).slice(0, 3)]);
    $('choix').replaceChildren(...propositions.map(m => {
      const b = Lorcana.creer('button', { type: 'button', className: 'second', textContent: m.nom });
      b.addEventListener('click', () => repondre(m, b));
      return b;
    }));
    $('choix').querySelector('button').focus({ preventScroll: true });
  }

  function repondre(m, bouton) {
    if (repondu) return;
    repondu = true;
    const bon = ordre[n], juste = m === bon;
    if (juste) score++;
    for (const b of $('choix').children) {
      b.disabled = true;
      if (b.textContent === bon.nom) b.classList.add('juste');
    }
    if (!juste) bouton.classList.add('faux');
    $('retour').textContent = juste ? 'Bien vu !' : `Non : c'était ${bon.nom}.`;
    $('detail').append(`${bon.nom} se dit « ${bon.en} » en anglais. ${bon.detail} `,
      Lorcana.creer('a', { href: `regles.html#${bon.ancre}`, textContent: 'Voir la règle' }));
    afficherScore();
    if (juste) document.dispatchEvent(new CustomEvent('son', { detail: 'lore' }));
    if (juste && typeof Magie !== 'undefined') {
      const r = bouton.getBoundingClientRect();
      Magie.gerbe(r.left + r.width / 2, r.top + r.height / 2, { n: 24, force: 220 });
    }
    const fin = n + 1 >= QUESTIONS;
    $('suivante').textContent = fin ? 'Voir mon score' : 'Question suivante';
    $('suivante').hidden = false;
    $('suivante').focus({ preventScroll: true });
  }

  function terminer() {
    const avant = record();
    try { if (score > avant) localStorage.setItem('lorcana-quiz', score); } catch {}
    $('numero').textContent = 'Partie terminée';
    $('definition').textContent = score === QUESTIONS ? 'Parfait : tu es un vrai Illumineur !'
      : score >= QUESTIONS * 0.7 ? 'Très bien : encore un peu de lecture et ce sera parfait.'
      : 'Les règles t’attendent : chaque mot-clé y a son exemple.';
    $('choix').replaceChildren();
    $('retour').textContent = `${score} sur ${QUESTIONS}${score > avant ? ', ton nouveau record !' : `. Ton record : ${Math.max(avant, score)} sur ${QUESTIONS}.`}`;
    $('detail').replaceChildren();
    $('suivante').textContent = 'Rejouer';
    n = -1;
  }

  function nouvellePartie() { ordre = melanger(mots).slice(0, QUESTIONS); n = 0; score = 0; afficherScore(); poser(); }

  $('suivante').addEventListener('click', () => {
    if (n === -1) return nouvellePartie();
    n++;
    if (n >= QUESTIONS) terminer(); else poser();
  });
  nouvellePartie();
})();
