// Page des replays : filtre par deck (replays.html?deck=<archétype>). Sans JavaScript, toutes les vidéos restent visibles.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const boutons = [...document.querySelectorAll('.filtre-replays button')];
  if (!boutons.length) return;
  const cartes = [...document.querySelectorAll('.replays .replay')], etat = document.querySelector('.etat-replays');
  function filtrer(deck, ecrire = true) {
    for (const b of boutons) b.setAttribute('aria-pressed', b.dataset.deck === deck);
    let n = 0;
    for (const c of cartes) {
      const oui = !deck || c.dataset.decks.split(' ').includes(deck);
      c.hidden = !oui;
      n += oui;
    }
    // Un groupe sans vidéo visible cache son titre
    for (const ul of document.querySelectorAll('.replays')) {
      const vide = ![...ul.children].some(li => !li.hidden);
      ul.hidden = vide;
      if (ul.previousElementSibling?.tagName === 'H2') ul.previousElementSibling.hidden = vide;
    }
    const nom = boutons.find(b => b.dataset.deck === deck);
    etat.textContent = deck ? `${n} vidéo${n > 1 ? 's' : ''} avec ${nom.textContent.replace(/ \(\d+\)$/, '')}.` : '';
    if (ecrire) history.replaceState(null, '', deck ? `?deck=${encodeURIComponent(deck)}` : location.pathname);
  }
  for (const b of boutons) b.addEventListener('click', () => filtrer(b.dataset.deck));
  const demande = new URLSearchParams(location.search).get('deck') ?? '';
  if (boutons.some(b => b.dataset.deck === demande)) filtrer(demande, false);
})();
