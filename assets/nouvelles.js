// Page des nouvelles vidéos : filtres, « Voir plus » et repère des vidéos arrivées depuis la dernière visite.
// Sans JavaScript, toutes les vidéos restent visibles. Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const PAS = 40, CLE = 'lorcana-videos-vues';
  const boutons = [...document.querySelectorAll('.filtre-replays button')];
  if (!boutons.length) return;
  const videos = [...document.querySelectorAll('.nouvelles li')], etat = document.querySelector('.etat-replays'), plus = document.querySelector('.plus-videos');
  let type = '', fr = false, limite = PAS, vues = [];
  try { vues = JSON.parse(localStorage.getItem(CLE)) || []; } catch { /* stockage refusé : pas de repère */ }
  const connues = new Set(vues);
  let neuves = 0;
  if (connues.size) for (const v of videos) {
    if (connues.has(v.dataset.id)) continue;
    neuves++;
    const b = document.createElement('b');
    b.className = 'neuve';
    b.textContent = 'Nouveau';
    v.querySelector('.info').prepend(b, ' ');
  }
  try { localStorage.setItem(CLE, JSON.stringify(videos.map(v => v.dataset.id))); } catch { /* idem */ }
  function montrer() {
    let n = 0;
    for (const v of videos) {
      const oui = (!type || v.dataset.type === type) && (!fr || v.dataset.langue === 'fr');
      v.hidden = !oui || ++n > limite;
    }
    for (const ul of document.querySelectorAll('.nouvelles')) {
      const vide = ![...ul.children].some(li => !li.hidden);
      ul.hidden = ul.previousElementSibling.hidden = vide;
    }
    for (const b of boutons) b.setAttribute('aria-pressed', 'fr' in b.dataset ? fr : b.dataset.type === type);
    plus.hidden = n <= limite;
    plus.textContent = `Voir plus de vidéos (${Math.max(0, n - limite)})`;
    etat.textContent = type || fr ? `${n} vidéo${n > 1 ? 's' : ''} dans ce choix.` : neuves ? `${neuves} nouvelle${neuves > 1 ? 's' : ''} depuis ta dernière visite.` : '';
  }
  for (const b of boutons) b.addEventListener('click', () => {
    if ('fr' in b.dataset) fr = !fr; else type = b.dataset.type;
    limite = PAS;
    montrer();
  });
  plus.addEventListener('click', () => {
    const suivante = videos.filter(v => (!type || v.dataset.type === type) && (!fr || v.dataset.langue === 'fr'))[limite];
    limite += PAS;
    montrer();
    suivante?.querySelector('a').focus();
  });
  montrer();
})();
