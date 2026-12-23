// La carte mystère : on voit d'abord un coin flou de l'illustration ; chaque erreur ou indice éclaircit l'encre.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// Carte du jour : la même pour tout le monde, tirée de la date. Série et record gardés dans ce navigateur.
(async () => {
  const $ = id => document.getElementById(id);
  const { plat } = Lorcana;
  const ETAPES = 6;   // indices possibles avant que la carte se révèle seule
  const message = t => { $('message').textContent = t; };
  let base;
  try { base = await Lorcana.charger($('jeu').dataset.source); }
  catch { message('Impossible de charger les cartes. Recharge la page.'); return; }
  Lorcana.configurer(base);

  // Une version « normale » de chaque carte (pas de promo), avec son image
  const versionDe = c => c.imp.find(i => !i.promo && /^\d+$/.test(i.set)) ?? c.imp[0];
  const tous = base.cartes.filter(c => versionDe(c)?.img);
  const reserve = toutes => tous.filter(c => toutes || (c.type === 'Personnage' && c.core)).sort((a, b) => a.cle < b.cle ? -1 : 1);

  const lire = () => { try { return JSON.parse(localStorage.getItem('lorcana-jeu')) ?? {}; } catch { return {}; } };
  const garder = x => { try { localStorage.setItem('lorcana-jeu', JSON.stringify({ ...lire(), ...x })); } catch {} };
  const aujourdhui = () => new Date().toLocaleDateString('sv');   // AAAA-MM-JJ, heure locale

  // Tirage déterministe à partir d'un texte (la date) : même carte du jour pour tout le monde
  function hasardDe(texte) {
    let h = 2166136261;
    for (const ch of texte) h = Math.imul(h ^ ch.codePointAt(0), 16777619);
    return (h >>> 0) / 2 ** 32;
  }

  let carte, etape, finie, duJour;
  const personnage = c => c.nom.split(' - ')[0];

  function indices(c) {
    const chap = versionDe(c).set;
    return [
      ['Encre', c.encres.join(' et ')],
      ['Coût', String(c.cout)],
      ['Type', [c.type, ...c.sous].join(', ')],
      ['Univers', c.univers || 'inconnu'],
      ['Chapitre', `${chap}. ${base.sets[chap] ?? ''}`],
      ['Nom', personnage(c)],
    ];
  }

  function dessiner() {
    const img = $('image'), cadre = $('cadre');
    const part = finie ? 1 : etape / ETAPES;
    // L'encre s'éclaircit : moins de flou, plus de lumière, une ouverture plus grande
    cadre.style.setProperty('--flou', `${finie ? 0 : 16 - part * 13}px`);
    cadre.style.setProperty('--ouverture', `${finie ? 150 : 22 + part * 70}%`);
    cadre.classList.toggle('revelee', finie);
    img.alt = finie ? carte.nom : 'Illustration de la carte mystère, encore floue';
    $('indices').replaceChildren(...indices(carte).slice(0, finie ? ETAPES : etape)
      .map(([t, v]) => Lorcana.creer('li', {}, Lorcana.creer('strong', { textContent: `${t} : ` }), v)));
    $('indice').hidden = $('abandon').hidden = finie;
    $('deviner').hidden = finie;
    $('encore').hidden = !finie || duJour;
    $('partager').hidden = !(duJour && finie && lire().jour === aujourdhui() && lire().partage);
    $('du-jour').setAttribute('aria-pressed', duJour); $('libre').setAttribute('aria-pressed', !duJour);
    const s = lire();
    $('bilan').textContent = `Série de cartes du jour : ${s.serie ?? 0}. Meilleur score : ${s.record ?? 0} sur ${ETAPES}.`;
  }

  function nouvelle(jour) {
    duJour = jour;
    const pool = reserve($('toutes').checked && !jour);
    carte = pool[Math.floor((jour ? hasardDe(`lorcana-${aujourdhui()}`) : Math.random()) * pool.length)];
    $('image').src = base.images + versionDe(carte).img;
    $('noms').replaceChildren(...[...new Set(pool.map(c => c.nom))].sort().map(n => Lorcana.creer('option', { value: n })));
    etape = 0; finie = false;
    const deja = jour && lire().jour === aujourdhui() ? lire().resultat : null;
    if (deja) { finie = true; message(`Carte du jour déjà jouée : ${deja}. Reviens demain, ou essaie une partie libre.`); }
    else message(jour ? 'La carte du jour t’attend. Une idée ?' : 'Nouvelle carte. Une idée ?');
    $('reponse').value = '';
    dessiner();
  }

  function finir(gagne) {
    finie = true;
    const score = gagne ? ETAPES - etape : 0;
    message(gagne ? `Bravo ! C’était ${carte.nom}. Score : ${score} sur ${ETAPES}.` : `C’était ${carte.nom}.`);
    const s = lire(), maj = { record: Math.max(s.record ?? 0, score) };
    const carres = gagne ? '🟨'.repeat(etape) + '🟩' : '🟥'.repeat(ETAPES);
    const adresse = document.querySelector('link[rel=canonical]')?.href ?? location.href.split(/[?#]/)[0];
    const partage = `19 Lore, carte mystère du ${Lorcana.jourCourt()} : ${gagne ? (etape ? `trouvée avec ${etape} indice${etape > 1 ? 's' : ''}` : 'trouvée sans indice') : 'pas trouvée'} ${carres}\n${adresse}`;
    if (duJour) Object.assign(maj, { jour: aujourdhui(), partage, resultat: gagne ? `trouvée, ${score} sur ${ETAPES}` : 'pas trouvée',
                                     serie: gagne ? (s.dernier === hier() ? (s.serie ?? 0) + 1 : 1) : 0, dernier: gagne ? aujourdhui() : s.dernier });
    garder(maj);
    if (gagne) document.dispatchEvent(new CustomEvent('son', { detail: 'victoire' }));
    if (gagne && typeof Magie !== 'undefined') {
      const r = $('cadre').getBoundingClientRect();
      for (const k of [0, 1, 2]) setTimeout(() => Magie.gerbe(r.left + r.width / 2, r.top + r.height * (0.3 + 0.2 * k), { n: 36, force: 300, grand: 1.4 }), k * 160);
    }
    dessiner();
  }
  const hier = () => { const d = new Date(); d.setDate(d.getDate() - 1); return d.toLocaleDateString('sv'); };

  function avancer() {
    etape++;
    if (etape >= ETAPES) finir(false); else dessiner();
  }

  $('deviner').addEventListener('submit', ev => {
    ev.preventDefault();
    if (finie) return;
    // Comparaison sans accents, espaces ni ponctuation : « Stitch-Surfeur » ou « stitch – surfeur » comptent aussi
    const serrer = t => plat(t).replace(/[^\p{L}\p{N}]/gu, '');
    const brut = $('reponse').value.trim(), r = serrer(brut);
    if (!r) return;
    if (r === serrer(carte.nom) || r === serrer(carte.en)) return finir(true);
    if (r === serrer(personnage(carte)) || serrer(personnage(carte)) === serrer(brut.split(/\s[-–—]\s/)[0])) {
      message('Bon personnage ! Mais pas la bonne version.');
    } else message('Ce n’est pas elle. L’encre s’éclaircit un peu…');
    $('reponse').value = '';
    avancer();
  });
  $('indice').addEventListener('click', () => { message('Un indice de plus.'); avancer(); });
  $('abandon').addEventListener('click', () => finir(false));
  $('encore').addEventListener('click', () => nouvelle(false));
  $('du-jour').addEventListener('click', () => nouvelle(true));
  $('libre').addEventListener('click', () => nouvelle(false));
  $('toutes').addEventListener('change', () => { if (!duJour) nouvelle(false); });
  $('partager').addEventListener('click', ev => Lorcana.partager(lire().partage, ev.currentTarget));
  $('cadre').addEventListener('click', () => { if (finie) Lorcana.ouvrir([carte], 0); });
  nouvelle(true);
})();
