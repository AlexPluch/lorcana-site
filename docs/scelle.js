// Entraînement au scellé : six boosters tirés au hasard dans un chapitre, un deck de 40 cartes à construire.
// Copié de assets/ vers docs/ par site.py. Rien n'est envoyé ; le tirage en cours reste dans ce navigateur.
const Scelle = (() => {
  const PARTS = { rare: { Rare: 68, 'Très Rare': 24, Légendaire: 8 }, brillante: { Commune: 50, Inhabituelle: 25, Rare: 15, 'Très Rare': 7, Légendaire: 3 } };   // voir la note de la page
  const tirer = (poids, hasard) => {
    let x = hasard() * Object.values(poids).reduce((a, b) => a + b, 0);
    for (const [k, p] of Object.entries(poids)) if ((x -= p) < 0) return k;
    return Object.keys(poids).at(-1);
  };
  const plusieurs = (liste, n, hasard) => { const l = [...liste]; return Array.from({ length: Math.min(n, l.length) }, () => l.splice(Math.floor(hasard() * l.length), 1)[0]); };
  function booster(par, hasard = Math.random) {
    const une = r => plusieurs(par[r], 1, hasard)[0];
    return [...plusieurs(par.Commune, 6, hasard), ...plusieurs(par.Inhabituelle, 3, hasard), une(tirer(PARTS.rare, hasard)), une(tirer(PARTS.rare, hasard)), une(tirer(PARTS.brillante, hasard))];
  }
  /* Deck proposé : les trois encres qui ont le plus de cartes jouables, puis les 40 meilleures notes.
     La note ne lit que ce qui est imprimé : solidité pour le coût, encrable, petit coût. */
  function note(c, tirage) {
    let n = c.encrable ? 1 : -1;
    if (c.type === 'Personnage') n += 2 + ((c.force ?? 0) + (c.volonte ?? 0) + (c.lore ?? 0)) / (c.cout + 2);
    if (/bannissez|infligez|dommage/i.test(c.texte ?? '')) n += 1;
    if (/pioche/i.test(c.texte ?? '')) n += .7;
    if (c.cout <= 2 && c.type === 'Personnage') n += 1;
    if (c.cout >= 7) n -= 1;
    const nom = c.nom.split(' - ')[0];
    if ((c.mots ?? []).some(m => /^Alter/.test(m[0])) && !tirage.some(x => x !== c && x.nom.split(' - ')[0] === nom && x.cout < c.cout)) n -= 2;
    return n;
  }
  function proposer(tirage) {
    const encres = [...new Set(tirage.flatMap(c => c.encres))], notes = tirage.map(c => note(c, tirage));
    let mieux = null;
    for (let a = 0; a < encres.length; a++) for (let b = a + 1; b < encres.length; b++) for (let d = b + 1; d < encres.length; d++) {
      const trio = [encres[a], encres[b], encres[d]];
      const k = tirage.map((c, i) => i).filter(i => tirage[i].encres.every(x => trio.includes(x))).sort((x, y) => notes[y] - notes[x]).slice(0, 40);
      const total = k.reduce((s, i) => s + notes[i], 0) - (40 - k.length) * 3;
      if (!mieux || total > mieux.total) mieux = { total, k };
    }
    const reste = tirage.map((c, i) => i).filter(i => !mieux.k.includes(i)).sort((x, y) => notes[y] - notes[x]);
    return [...mieux.k, ...reste.slice(0, 40 - mieux.k.length)];        // trois encres trop courtes : on complète avec les meilleures des autres
  }
  // Un tirage dans un lien : le numéro de chaque carte dans le chapitre, un octet par carte, en base64 pour adresse web
  const ecrire = nums => btoa(String.fromCharCode(...nums)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '');
  function lire(code) {
    try { return [...atob(code.replaceAll('-', '+').replaceAll('_', '/'))].map(x => x.charCodeAt(0)); } catch { return []; }
  }
  return { booster, proposer, ecrire, lire };
})();

if (typeof document !== 'undefined' && document.getElementById('scelle')) (() => {
  const { creer } = Lorcana, CLE = 'lorcana-scelle', zone = document.getElementById('scelle'), $ = id => document.getElementById(id);
  const choix = $('scelle-set'), cartes = $('scelle-cartes'), avis = $('scelle-avis'), etat = $('scelle-etat'), filtres = $('scelle-filtres');
  const RARETES = ['Commune', 'Inhabituelle', 'Rare', 'Très Rare', 'Légendaire'];
  let base = null, chapitre = '', tirage = [], deck = new Set(), vue = '';
  const s = n => n > 1 ? 's' : '';
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify({ set: chapitre, tirage: tirage.map(c => c.cle), deck: [...deck] })); } catch { /* navigation privée */ } };
  async function donnees() {
    if (!base) { base = await Lorcana.charger(document.querySelector('meta[name=cartes]').content); Lorcana.configurer(base); }
    return base;
  }
  const version = (c, set) => c.imp.find(i => i.set === set && RARETES.includes(i.rarete)), visuel = c => (version(c, chapitre) ?? c.imp[0]).mini;
  async function partager(b) {
    const u = new URL('scelle.html', location.href);
    u.search = new URLSearchParams({ set: chapitre, tirage: Scelle.ecrire(tirage.map(c => version(c, chapitre).num)) });
    u.hash = 'entrainement';
    if (navigator.share && matchMedia('(pointer: coarse)').matches) { try { await navigator.share({ title: 'Mon tirage scellé Lorcana', url: u.href }); } catch { /* partage annulé */ } return; }
    try { await navigator.clipboard.writeText(u.href); b.textContent = 'Lien copié'; setTimeout(() => { b.textContent = 'Partager ce tirage'; }, 2500); } catch { prompt('Lien de ce tirage :', u.href); }
  }

  function compter() {
    const d = [...deck].map(i => tirage[i]), encres = [...new Set(d.flatMap(c => c.encres))], encrables = d.filter(c => c.encrable).length, petites = d.filter(c => c.cout <= 2).length;
    etat.textContent = `${d.length} carte${s(d.length)} sur 40 · ${encres.length ? encres.join(', ') : 'aucune encre'} · ${encrables} encrable${s(encrables)} · ${petites} à 1 ou 2 encres`;
    const dire = [];
    if (d.length >= 40) {
      if (d.length > 40) dire.push(`Enlève ${d.length - 40} carte${s(d.length - 40)} : à 40, tu pioches plus souvent les meilleures.`);
      if (petites < 8) dire.push('Peu de petites cartes : tes premiers tours risquent d’être vides.');
      if (encrables < 28) dire.push('Peu de cartes encrables : tu pourrais manquer d’encre.');
      const persos = d.filter(c => c.type === 'Personnage').length;
      if (persos < 24) dire.push(`Seulement ${persos} personnages : ce sont eux qui rapportent le Lore.`);
      if (!dire.length) dire.push('Ton deck est prêt, et il suit les repères de la page.');
    }
    avis.replaceChildren(...dire.map(t => creer('li', { textContent: t })));
    zone.querySelector('[data-scelle=vider]').disabled = !d.length;
  }
  function dessiner() {
    const groupes = [...new Set(tirage.map(c => c.encres.join(' et ')))].sort((a, b) => a.localeCompare(b, 'fr'));
    filtres.hidden = !tirage.length;
    filtres.replaceChildren(...[['', `Tout (${tirage.length})`], ['deck', 'Mon deck']].map(([v, t]) => { const b = creer('button', { type: 'button', className: 'second', textContent: t }); b.dataset.vue = v; b.setAttribute('aria-pressed', String(v === vue)); return b; }));
    cartes.replaceChildren(...groupes.flatMap(g => {
      const ici = tirage.map((c, i) => i).filter(i => tirage[i].encres.join(' et ') === g && (vue !== 'deck' || deck.has(i))).sort((a, b) => tirage[a].cout - tirage[b].cout || tirage[a].nom.localeCompare(tirage[b].nom, 'fr'));
      if (!ici.length) return [];
      return [creer('h3', { textContent: `${g} (${ici.length})` }), creer('ul', { className: 'main-essai tirage' }, ...ici.map(i => {
        const c = tirage[i], b = creer('button', { type: 'button', className: 'carte-essai' + (deck.has(i) ? ' prise' : '') }), lire = creer('button', { type: 'button', className: 'lire', textContent: 'Lire' });
        b.dataset.k = i; b.setAttribute('aria-pressed', String(deck.has(i))); b.setAttribute('aria-label', `${c.nom}, coût ${c.cout}${c.encrable ? ', encrable' : ''}`);
        lire.dataset.lire = i; lire.setAttribute('aria-label', `Lire ${c.nom}`);
        b.append(creer('img', { src: base.images + visuel(c), alt: '', width: 367, height: 512, loading: 'lazy', decoding: 'async' }));
        return creer('li', {}, b, lire);
      }))];
    }));
    zone.querySelector('[data-scelle=aide]').disabled = zone.querySelector('[data-scelle=partager]').disabled = !tirage.length;
    compter();
  }
  async function ouvrir() {
    const b = zone.querySelector('[data-scelle=ouvrir]');
    b.disabled = true; etat.textContent = 'Ouverture des boosters…';
    try {
      const d = await donnees(); chapitre = choix.value;
      const par = Object.fromEntries(RARETES.map(r => [r, d.cartes.filter(c => c.imp.some(i => i.set === choix.value && i.rarete === r))]));
      tirage = Array.from({ length: 6 }, () => Scelle.booster(par)).flat(); deck = new Set(); vue = '';
      if (location.search) history.replaceState(null, '', location.pathname + location.hash);   // le lien reçu ne décrit plus ce tirage
      dessiner(); garder();
    } catch { etat.textContent = 'Les cartes ne se chargent pas. Vérifie ta connexion, puis réessaie.'; }
    b.disabled = false;
  }
  zone.addEventListener('click', ev => {
    const b = ev.target.closest('button');
    if (!b) return;
    if (b.dataset.scelle === 'ouvrir') return ouvrir();
    if (b.dataset.scelle === 'partager') return partager(b);
    if (b.dataset.scelle === 'vider') { deck = new Set(); dessiner(); return garder(); }
    if (b.dataset.scelle === 'aide') { deck = new Set(Scelle.proposer(tirage)); vue = 'deck'; dessiner(); return garder(); }
    if ('vue' in b.dataset) { vue = b.dataset.vue; dessiner(); return filtres.querySelector('[aria-pressed=true]').focus(); }
    if (b.dataset.lire) return Lorcana.ouvrir([tirage[b.dataset.lire]], 0);
    if (b.dataset.k) {
      const k = Number(b.dataset.k), prise = !deck.has(k);
      if (prise) deck.add(k); else deck.delete(k);
      b.classList.toggle('prise', prise); b.setAttribute('aria-pressed', String(prise)); compter(); garder();
    }
  });
  // Lien reçu : on montre ce tirage. Celui de ce navigateur n'est remplacé qu'à la première carte choisie
  const recu = new URLSearchParams(location.search), nums = Scelle.lire(recu.get('tirage') ?? '');
  if (nums.length) {
    donnees().then(d => {
      const set = recu.get('set'), par = new Map();
      for (const c of d.cartes) for (const i of c.imp) if (i.set === set && RARETES.includes(i.rarete) && !par.has(i.num)) par.set(i.num, c);
      const lus = nums.map(n => par.get(n));
      if (nums.length !== 72 || lus.some(c => !c) || ![...choix.options].some(o => o.value === set)) { etat.textContent = 'Ce lien de tirage est incomplet. Demande-le à nouveau, ou ouvre tes propres boosters.'; return; }
      choix.value = chapitre = set; tirage = lus; deck = new Set(); dessiner();
    }).catch(() => { etat.textContent = 'Les cartes ne se chargent pas. Vérifie ta connexion, puis recharge la page.'; });
    return;
  }
  let garde = null;
  try { garde = JSON.parse(localStorage.getItem(CLE)); } catch { /* illisible : on repart de zéro */ }
  if (garde?.tirage?.length) donnees().then(d => {
    const par = new Map(d.cartes.map(c => [c.cle, c])), lus = garde.tirage.map(k => par.get(k));
    if (lus.some(c => !c) || ![...choix.options].some(o => o.value === garde.set)) return;
    choix.value = chapitre = garde.set; tirage = lus; deck = new Set(garde.deck.filter(i => i < lus.length)); dessiner();
  }).catch(() => {});
})();
if (typeof module !== 'undefined') module.exports = Scelle;
