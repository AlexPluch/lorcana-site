// Compteur de Lore et minuteur de ronde. Copié de assets/ vers docs/ par site.py.
// L'état reste dans ce navigateur (localStorage) : rien n'est envoyé.
(() => {
  const CLE = 'lorcana-compteur', TOURS = 5;
  const $ = id => document.getElementById(id);
  const neuf = () => ({ lore: [0, 0], parties: [0, 0], but: 20, minutes: 50, reste: 50 * 60e3, fin: null, tour: null, retour: false, avant: [] });
  let e = neuf(), verrou = null;
  try { e = { ...e, ...JSON.parse(localStorage.getItem(CLE)) }; } catch { /* stockage bloqué ou illisible : on repart de zéro */ }

  const restant = () => e.fin === null ? e.reste : Math.max(0, e.fin - Date.now());
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(e)); } catch { /* navigation privée */ } };
  const noter = () => { e.avant.push([[...e.lore], [...e.parties]]); e.avant = e.avant.slice(-50); };

  // Empêche l'écran de s'éteindre pendant que le minuteur tourne (si le navigateur le permet)
  async function veiller() {
    if (e.fin !== null && !verrou && document.visibilityState === 'visible') {
      try { verrou = await navigator.wakeLock?.request('screen') ?? null; verrou?.addEventListener('release', () => { verrou = null; }); } catch { /* refusé : sans gravité */ }
    } else if (e.fin === null) verrou?.release();
  }

  function temps() {
    if (e.fin !== null && restant() === 0) {                 // fin du temps : début des 5 derniers tours
      e.fin = null; e.reste = 0; e.tour = 0; if (navigator.userActivation?.hasBeenActive) navigator.vibrate?.([400, 200, 400]); garder(); veiller(); }
    const s = Math.ceil(restant() / 1000);
    $('temps').textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    $('marche').textContent = e.fin !== null ? 'Pause' : e.reste < e.minutes * 60e3 ? 'Reprendre' : 'Démarrer';
    $('marche').hidden = e.tour !== null;
    $('tour').hidden = e.tour === null || e.tour > TOURS;
    $('tour').textContent = e.tour === TOURS ? 'Finir la ronde' : 'Tour suivant';
    const [a, b] = e.parties;
    const consigne = e.tour === null ? '' : e.tour === 0 ? 'Temps écoulé. Finis le tour en cours, puis il reste 5 tours.'
      : e.tour <= TOURS ? `Tour ${e.tour} sur ${TOURS}`
      : `Ronde terminée : ${a === b ? 'match nul' : a > b ? 'tu gagnes le match' : 'ton adversaire gagne le match'}.`;
    if ($('consigne').textContent !== consigne) $('consigne').textContent = consigne;   // évite de répéter l'annonce vocale
  }

  function dessiner() {
    e.lore.forEach((n, i) => {
      const bloc = $(`joueur${i}`), gagne = n >= e.but;
      bloc.classList.toggle('gagne', gagne);
      bloc.querySelector('output').textContent = n;
      bloc.querySelector('.parties').textContent = `${e.parties[i]} partie${e.parties[i] > 1 ? 's' : ''} gagnée${e.parties[i] > 1 ? 's' : ''}`;
      bloc.querySelector('[data-pas="-1"]').disabled = n === 0;
      bloc.querySelector('.compter').hidden = !gagne;
    });
    $('joueur1').classList.toggle('retour', e.retour);
    $('retour').checked = e.retour;
    $('but').value = e.but; $('minutes').value = e.minutes;
    $('annuler').disabled = !e.avant.length;
    temps(); garder();
  }

  $('table').addEventListener('click', ev => {
    const b = ev.target.closest('button'), bloc = ev.target.closest('.joueur');
    if (!b) return;
    if (bloc) {
      const i = Number(bloc.id.at(-1));
      noter();
      if (b.dataset.pas) e.lore[i] = Math.max(0, e.lore[i] + Number(b.dataset.pas));
      else { e.parties[i]++; e.lore = [0, 0]; }
    } else if (b.id === 'marche') {
      if (e.fin === null) e.fin = Date.now() + e.reste; else { e.reste = restant(); e.fin = null; }
      veiller();
    } else if (b.id === 'tour') e.tour++;
    else if (b.id === 'annuler') [e.lore, e.parties] = e.avant.pop();
    dessiner();
  });
  $('reglages').addEventListener('click', ev => {
    if (ev.target.id === 'partie') { noter(); e.lore = [0, 0]; }
    else if (ev.target.id === 'ronde') {
      if ((e.fin !== null || e.lore.some(Boolean) || e.parties.some(Boolean)) && !confirm('Remettre les scores et le minuteur à zéro ?')) return;
      e = { ...neuf(), but: e.but, minutes: e.minutes, reste: e.minutes * 60e3, retour: e.retour };
      veiller();
    } else if (ev.target.id === 'plein') { $('table').requestFullscreen(); return; }
    else return;
    dessiner();
  });
  $('reglages').addEventListener('change', ev => {
    if (ev.target.id === 'retour') e.retour = ev.target.checked;
    if (ev.target.id === 'but') e.but = Number(ev.target.value);
    if (ev.target.id === 'minutes') {                        // garde le temps déjà écoulé
      const ecart = (Number(ev.target.value) - e.minutes) * 60e3;
      e.minutes = Number(ev.target.value);
      if (e.tour === null) { if (e.fin !== null) e.fin += ecart; else e.reste = Math.max(0, e.reste + ecart); }
    }
    dessiner();
  });
  $('plein').hidden = !document.fullscreenEnabled;
  document.addEventListener('visibilitychange', () => { veiller(); temps(); });
  setInterval(temps, 250);
  veiller(); dessiner();
})();
