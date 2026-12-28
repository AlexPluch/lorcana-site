// Antisèche : une fiche par deck, une seule visible à la fois (choix gardé dans le navigateur, ou ?deck=… dans l'adresse).
// Sans JavaScript, toutes les fiches restent visibles.
(() => {
  const boutons = [...document.querySelectorAll('.choix-antiseche button')];
  const fiches = [...document.querySelectorAll('.antiseche')];
  if (!boutons.length) return;
  const CLE = 'lorcana-antiseche';

  function choisir(id, garder = true) {
    if (!fiches.some(f => f.dataset.deck === id)) id = fiches[0].dataset.deck;
    fiches.forEach(f => { f.hidden = f.dataset.deck !== id; });
    boutons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.deck === id)));
    if (garder) { try { localStorage.setItem(CLE, id); } catch { /* navigation privée */ } }
    const u = new URL(location.href);
    u.searchParams.set('deck', id);
    history.replaceState(null, '', u);
  }

  document.querySelector('.choix-antiseche').classList.add('pret');   // avant ce script, style.css ne montre que Leviathan
  boutons.forEach(b => b.addEventListener('click', () => choisir(b.dataset.deck)));
  let depart = new URLSearchParams(location.search).get('deck');
  try { depart = depart || localStorage.getItem(CLE); } catch { /* rien */ }
  choisir(depart || 'leviathan', false);

  const imprimer = document.getElementById('imprimer');
  imprimer.hidden = false;
  imprimer.addEventListener('click', () => print());
})();
