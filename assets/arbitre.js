// Arbitre de poche : filtre des situations, et phrases à montrer à l'adversaire. Copié de assets/ vers docs/ par site.py.
(() => {
  const plat = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const champ = document.getElementById('cherche-cas'), cas = [...document.querySelectorAll('.cas')], etat = document.getElementById('etat-cas');
  const textes = new Map(cas.map(c => [c, plat(c.textContent)]));
  document.getElementById('filtre-cas').hidden = false;
  champ.addEventListener('input', () => {
    const mots = plat(champ.value).split(/\s+/).filter(Boolean);
    let n = 0;
    for (const c of cas) { c.hidden = !mots.every(m => textes.get(c).includes(m)); n += !c.hidden; }
    for (const s of document.querySelectorAll('.theme-cas')) s.hidden = !s.querySelector('.cas:not([hidden])');
    etat.textContent = !mots.length ? '' : n ? `${n} situation${n > 1 ? 's' : ''}` : 'Aucune situation ne correspond. Dans le doute, appelle un Guide de Lore.';
  });
  // Un lien direct (#retard) ouvre sa fiche
  const ouvrir = () => { const c = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (c?.classList.contains('cas')) { c.open = true; c.scrollIntoView(); } };
  addEventListener('hashchange', ouvrir); ouvrir();

  // Phrases : une langue à la fois, et la phrase en grand quand on la touche
  const bloc = document.getElementById('phrases'), langues = document.getElementById('langues'), CLE = 'lorcana-langue';
  const fenetre = document.getElementById('grande-phrase'), grand = fenetre.querySelector('.grand'), petit = fenetre.querySelector('.petit-fr'), dire = document.getElementById('dire');
  let langue = 'en';
  try { const l = localStorage.getItem(CLE); if (['en', 'de', 'it'].includes(l)) langue = l; } catch { /* stockage refusé : anglais */ }
  langues.hidden = false; bloc.classList.add('active');
  function choisir(l) {
    langue = l; bloc.dataset.langue = l;
    for (const b of langues.querySelectorAll('button')) b.setAttribute('aria-pressed', b.value === l);
    try { localStorage.setItem(CLE, l); } catch { /* rien à garder */ }
  }
  langues.addEventListener('click', ev => { const b = ev.target.closest('button'); if (b) choisir(b.value); });
  choisir(langue);

  // Voix installées sur l'appareil seulement : une voix distante enverrait la phrase à un serveur
  const voix = l => ('speechSynthesis' in window) ? speechSynthesis.getVoices().find(v => v.localService && v.lang.toLowerCase().startsWith(l)) : null;
  for (const li of bloc.querySelectorAll('li')) li.addEventListener('click', () => {
    const t = li.querySelector(`[lang="${langue}"]`);
    grand.textContent = t.textContent; grand.lang = langue; petit.textContent = li.querySelector('.fr').textContent;
    fenetre.classList.remove('retourne'); dire.hidden = !voix(langue);
    fenetre.showModal();
  });
  document.getElementById('tourner').addEventListener('click', () => fenetre.classList.toggle('retourne'));
  document.getElementById('fermer-phrase').addEventListener('click', () => fenetre.close());
  dire.addEventListener('click', () => {
    const v = voix(langue); if (!v) return;
    const u = new SpeechSynthesisUtterance(grand.textContent); u.voice = v; u.lang = v.lang; u.rate = .9;
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  });
})();
