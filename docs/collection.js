// Suivi de collection : une quantité par version de carte, gardée dans ce navigateur.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const { creer, euros, plat, collection, souhaits } = Lorcana, PAR_PAGE = innerWidth < 700 ? 60 : 250;
  const $ = id => document.getElementById(id);
  const form = $('classeur'), grille = $('cartes');
  const entier = n => n.toLocaleString('fr-FR');
  let base;
  try { base = await Lorcana.charger(form.dataset.source); } catch {
    $('compte').textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  const numero = i => parseInt(i.num) || 0;
  const versions = base.cartes.flatMap(c => c.imp.map((i, n) => ({ c, i, n, cle: collection.cle(i), groupe: i.promo ?? i.set, get noms() { return this.texte ??= plat(`${c.nom} ${c.en}`); } })))
    .sort((a, b) => numero(a.i) - numero(b.i) || !!a.i.vo - !!b.i.vo);
  const parCle = new Map(versions.map(v => [v.cle, v])), parNumero = new Map();
  for (const v of versions) if (v.i.num != null && !parNumero.has(`${v.groupe}-${v.i.num}`)) parNumero.set(`${v.groupe}-${v.i.num}`, v.cle);
  let montrees = [], limite = PAR_PAGE;

  function chiffres() {
    const tout = collection.lire();
    let exemplaires = 0, differentes = 0, valeur = 0;
    const parSet = {};
    for (const v of versions) {
      const s = parSet[v.groupe] ??= { total: 0, ai: 0 }, q = tout[v.cle] ?? 0;
      s.total++;
      if (q) { s.ai++; differentes++; exemplaires += q; valeur += q * (v.i.prix ?? v.i.foil ?? 0); }
    }
    const un = (nom, v) => creer('div', {}, creer('dt', { textContent: nom }), creer('dd', { textContent: v }));
    const voulues = versions.filter(v => v.cle in souhaits.lire()), prixVoulues = voulues.reduce((n, v) => n + (v.i.prix ?? v.i.foil ?? 0), 0);
    $('copier').hidden = !voulues.length;
    $('resume').replaceChildren(un('Exemplaires', entier(exemplaires)), un('Versions différentes', `${entier(differentes)} sur ${entier(versions.length)}`), un('Valeur Cardmarket', euros(valeur)),
      ...(voulues.length ? [un('Je cherche', `${entier(voulues.length)}, pour ${euros(prixVoulues)}`)] : []));
    $('chapitres').replaceChildren(...[...$('set').options].filter(o => parSet[o.value]).map(o => {
      const s = parSet[o.value], barre = creer('i'), b = creer('button', { type: 'button', className: 'lien', textContent: o.textContent });
      barre.style.width = `${s.ai / s.total * 100}%`;
      b.addEventListener('click', () => { $('set').value = o.value; $('voir').value = ''; $('q').value = ''; limite = PAR_PAGE; feuille = 0; dessiner(); form.scrollIntoView(); });
      return creer('div', { className: 'etage' }, b, creer('span', { className: 'jauge', ariaHidden: 'true' }, barre), creer('span', { textContent: `${s.ai} sur ${s.total}` }));
    }));
  }

  // ---------- classeur : des pages de 9 pochettes, dans l'ordre des numéros ----------
  const large = matchMedia('(min-width: 900px)'), rang = new Map([...$('set').options].map((o, k) => [o.value, k]));
  const ordre = (a, b) => (rang.get(a.groupe) ?? 999) - (rang.get(b.groupe) ?? 999) || numero(a.i) - numero(b.i) || !!a.i.vo - !!b.i.vo;
  let vue = 'grille', feuille = 0, rangees = [];                 // feuille : première page montrée, à partir de 0
  try { if (localStorage.getItem('lorcana-vue') === 'classeur') vue = 'classeur'; } catch { /* réglage non gardé */ }
  const nbPages = () => Math.ceil(rangees.length / 9), cote = () => large.matches ? 2 : 1;

  function pochette(v, n, trouvee) {
    const nom = `${v.c.nom}, n° ${v.i.num ?? ''}`, compte = creer('span', { className: 'fois' });
    const carte = creer('button', { type: 'button', className: 'carte' }, creer('span', { className: 'visuel' }, creer('img', { width: 367, height: 512, alt: '', src: base.images + v.i.mini })), compte);
    carte.addEventListener('click', () => Lorcana.ouvrir(rangees.map(x => x.c), n, v.n));
    const plus = creer('button', { type: 'button', className: 'ajout', textContent: '+' });
    plus.setAttribute('aria-label', `Ajouter un exemplaire, ${nom}`);
    plus.addEventListener('click', () => { const tout = collection.lire(); tout[v.cle] = Math.min(999, (tout[v.cle] ?? 0) + 1); if (!collection.garder(tout)) alert('Ton navigateur bloque l’enregistrement : rien ne peut être gardé.'); });
    const li = creer('li', { className: trouvee ? 'trouvee' : '' }, carte, creer('span', { className: 'dessous' }, creer('span', { textContent: v.i.num ?? '–' }), plus));
    li.maj = tout => {
      const q = tout[v.cle] ?? 0;
      li.classList.toggle('vide', !q);
      compte.textContent = q > 1 ? `×${q}` : '';
      carte.setAttribute('aria-label', `${nom}, ${q ? `${q} exemplaire${q > 1 ? 's' : ''}` : 'manquante'}`);
    };
    return li;
  }
  function majPages() {
    const tout = collection.lire();
    for (const p of $('pages').children) {
      const poches = [...p.querySelectorAll('li')];
      for (const x of poches) x.maj(tout);
      p.querySelector('.remplie').textContent = `${poches.filter(x => !x.classList.contains('vide')).length} sur ${poches.length}`;
    }
    $('trou').disabled = rangees.every(v => tout[v.cle] > 0);
  }
  function tourner(page, trouvee) {
    feuille = Math.max(0, Math.min(page, nbPages() - 1));
    feuille -= feuille % cote();
    $('avant').disabled = feuille === 0;
    $('apres').disabled = feuille + cote() >= nbPages();
    $('choix-page').value = feuille;
    $('pages').replaceChildren(...Array.from({ length: Math.min(cote(), nbPages() - feuille) }, (_, k) => {
      const debut = (feuille + k) * 9;
      return creer('div', { className: 'page-classeur' }, creer('p', {}, creer('strong', { textContent: `Page ${feuille + k + 1}` }), creer('span', { className: 'remplie' })),
        creer('ul', {}, ...rangees.slice(debut, debut + 9).map((v, n) => pochette(v, debut + n, v === trouvee))));
    }));
    majPages();
  }
  function ranger() {
    const set = $('set').value, q = plat($('q').value.trim());
    rangees = versions.filter(v => !set || v.groupe === set).sort(ordre);
    const pas = cote();
    $('ou').textContent = pas > 1 ? 'Pages' : 'Page';
    $('choix-page').replaceChildren(...Array.from({ length: Math.ceil(nbPages() / pas) }, (_, k) => {
      const a = k * pas + 1, b = Math.min(a + pas - 1, nbPages());
      return creer('option', { value: k * pas, textContent: `${a === b ? a : `${a}-${b}`} sur ${nbPages()}` });
    }));
    const n = q ? rangees.findIndex(v => convient(v, q)) : -1;   // chercher une carte ouvre la page où elle se range
    $('compte').textContent = q && n < 0 ? 'Aucune carte ne correspond.' : n >= 0 ? `${rangees[n].c.nom} : page ${Math.floor(n / 9) + 1}` : `${entier(rangees.length)} cartes, ${entier(nbPages())} pages de 9`;
    tourner(n < 0 ? feuille : Math.floor(n / 9), rangees[n]);
  }
  function montrer() {
    const livre = vue === 'classeur';
    for (const b of document.querySelectorAll('[data-vue]')) b.setAttribute('aria-pressed', b.dataset.vue === vue);
    for (const x of document.querySelectorAll('[data-grille]')) x.hidden = livre;
    $('livre').hidden = !livre;
    grille.hidden = livre;
    if (livre) { $('plus').hidden = true; grille.replaceChildren(); ranger(); } else dessiner();
  }
  for (const b of document.querySelectorAll('[data-vue]')) b.addEventListener('click', () => {
    vue = b.dataset.vue;
    try { localStorage.setItem('lorcana-vue', vue); } catch { /* réglage non gardé */ }
    montrer();
  });
  $('avant').addEventListener('click', () => tourner(feuille - cote()));
  $('apres').addEventListener('click', () => tourner(feuille + cote()));
  $('choix-page').addEventListener('change', () => tourner(Number($('choix-page').value)));
  $('trou').addEventListener('click', () => {                    // la prochaine page qui a une carte manquante ; après la dernière, on repart du début
    const tout = collection.lire(), trous = [...new Set(rangees.flatMap((v, n) => tout[v.cle] > 0 ? [] : [Math.floor(n / 9)]))];
    tourner(trous.find(p => p >= feuille + cote()) ?? trous[0]);
  });
  large.addEventListener('change', () => { if (vue === 'classeur') ranger(); });
  let doigt = null;                                              // glisser le doigt tourne la page
  $('pages').addEventListener('touchstart', ev => { doigt = ev.touches.length === 1 ? [ev.touches[0].clientX, ev.touches[0].clientY] : null; }, { passive: true });
  $('pages').addEventListener('touchend', ev => {
    if (!doigt) return;
    const x = ev.changedTouches[0].clientX - doigt[0], y = ev.changedTouches[0].clientY - doigt[1];
    doigt = null;
    if (Math.abs(x) > 60 && Math.abs(x) > 2 * Math.abs(y)) $(x < 0 ? 'apres' : 'avant').click();
  }, { passive: true });

  // ---------- liste d'échange : un ou plusieurs messages Discord ----------
  const DISCORD = 2000;                                          // longueur maximale d'un message sans abonnement
  function troquer() {
    const tout = collection.lire(), veux = souhaits.lire(), garder = Number($('garder').value), mini = Number($('mini').value);
    const prix = v => v.i.prix ?? v.i.foil, cher = (a, b) => (prix(b) ?? 0) - (prix(a) ?? 0) || ordre(a, b);
    const ou = v => `${Lorcana.numero(v.i) || 'sans numéro'}${v.i.promo ? v.i.vo ? `, ${Lorcana.enVo(v.i)}` : '' : `, ${/^\d/.test(v.groupe) ? `chapitre ${v.groupe}` : v.groupe}`}`;
    const ligne = (v, q) => `- ${q ? `${q}x ` : ''}${v.c.nom} (${ou(v)})${$('prix').checked && prix(v) != null ? ` : ${euros(prix(v))}` : ''}`;
    const doubles = versions.filter(v => (tout[v.cle] ?? 0) > garder && (!mini || (prix(v) ?? 0) >= mini)).sort(cher);
    const voulues = versions.filter(v => v.cle in veux).sort(cher);
    const n = doubles.reduce((s, v) => s + tout[v.cle] - garder, 0);
    const textes = [];
    for (const [titre, lignes] of [['J’échange', doubles.map(v => ligne(v, tout[v.cle] - garder))], ['Je cherche', voulues.map(v => ligne(v))]]) {
      lignes.forEach((l, k) => {
        const tete = k ? '' : `${textes.length ? '\n\n' : ''}**${titre}**`, dernier = textes.at(-1);
        if (dernier != null && dernier.length + tete.length + l.length + 1 <= DISCORD) textes[textes.length - 1] += `${tete}\n${l}`;
        else textes.push(`**${titre}${k ? ' (suite)' : ''}**\n${l}`);
      });
    }
    $('bilan-troc').textContent = textes.length ? `${entier(n)} exemplaire${n > 1 ? 's' : ''} à échanger, ${entier(voulues.length)} carte${voulues.length > 1 ? 's' : ''} recherchée${voulues.length > 1 ? 's' : ''}.${textes.length > 1 ? ` Discord limite la longueur : envoie ces ${textes.length} messages l’un après l’autre.` : ''}`
      : 'Rien à échanger pour l’instant. Compte tes cartes avec +, et touche le cœur de celles que tu cherches.';
    $('messages').replaceChildren(...textes.map((t, k) => {
      const nom = textes.length > 1 ? `le message ${k + 1}` : 'le message', b = creer('button', { type: 'button', textContent: `Copier ${nom}` });
      const zone = creer('textarea', { readOnly: true, value: t, rows: Math.min(12, t.split('\n').length + 1) });
      zone.setAttribute('aria-label', `Liste d’échange, ${nom}`);
      b.addEventListener('click', async () => {
        try { await navigator.clipboard.writeText(t); b.textContent = 'Copié'; } catch { zone.select(); b.textContent = 'Texte sélectionné : copie-le'; }
        setTimeout(() => { b.textContent = `Copier ${nom}`; }, 2500);
      });
      return creer('div', { className: 'envoi' }, zone, b);
    }));
  }
  $('troc').addEventListener('submit', ev => ev.preventDefault());
  $('troc').addEventListener('input', troquer);

  const convient = (v, q) => /^\d+$/.test(q) ? numero(v.i) === Number(q) : q.includes('/') ? plat(Lorcana.numero(v.i)) === q : q.split(' ').every(m => v.noms.includes(m));
  function dessiner() {
    if (vue === 'classeur') return ranger();
    const tout = collection.lire(), veux = souhaits.lire(), set = $('set').value, voir = $('voir').value, q = plat($('q').value.trim());
    montrees = versions.filter(v => (!set || v.groupe === set) && (!q || convient(v, q)) &&
      (voir === 'cherche' ? v.cle in veux : !voir || (voir === 'oui') === (tout[v.cle] > 0)));
    // Tri : par défaut, ordre des chapitres du menu puis numéro de la carte (comme dans un classeur)
    const prix = v => v.i.prix || v.i.foil || 0;
    const tri = $('tri').value, parNum = ordre;
    montrees.sort(tri === 'nom' ? (a, b) => a.c.nom.localeCompare(b.c.nom, 'fr') || parNum(a, b)
      : tri === 'prix' ? (a, b) => prix(b) - prix(a) || parNum(a, b)
      : tri === 'quantite' ? (a, b) => (tout[b.cle] ?? 0) - (tout[a.cle] ?? 0) || parNum(a, b) : parNum);
    $('compte').textContent = montrees.length ? `${entier(montrees.length)} carte${montrees.length > 1 ? 's' : ''}` :
      voir === 'cherche' && !q ? 'Aucun souhait ici. Touche le cœur d’une carte pour l’ajouter.' : voir === 'non' && !q ? 'Complet, bravo !' : voir === 'oui' && !q ? 'Tu n’as encore compté aucune carte ici.' : 'Aucune carte ne correspond.';
    grille.classList.toggle('commencee', !voir && Object.keys(tout).length > 0);   // griser ce qui manque, sauf si tout manque
    $('plus').hidden = montrees.length <= limite;
    grille.replaceChildren(...montrees.slice(0, limite).map(v => {
      const b = creer('button', { type: 'button', className: 'carte' },
        creer('span', { className: 'visuel' }, creer('img', { loading: 'lazy', width: 367, height: 512, alt: '', src: base.images + v.i.mini })),
        creer('span', { className: 'nom', textContent: v.c.nom }),
        creer('span', { className: 'info', textContent: `${v.i.promo ? `${Lorcana.numero(v.i)}${v.i.vo ? ` ${Lorcana.enVo(v.i)}` : ''}` : `${v.i.num == null ? '' : `${Lorcana.numero(v.i)}, `}${v.i.rarete}`}, ${euros(v.i.prix ?? v.i.foil)}` }));
      b.addEventListener('click', () => Lorcana.ouvrir(montrees.map(x => x.c), montrees.indexOf(v), v.n));
      const nom = `${v.c.nom}, n° ${v.i.num ?? ''}`;
      return creer('li', {}, b, creer('span', { className: 'outils-carte' }, Lorcana.quantite(v.i, nom), Lorcana.souhait(v.i, nom)));
    }));
  }

  // ---------- sauvegarde et import ----------
  $('exporter').addEventListener('click', () => {
    const champ = t => /[",\n]/.test(t) ? `"${t.replaceAll('"', '""')}"` : t;
    const tout = collection.lire(), veux = souhaits.lire();
    const lignes = [...new Set([...Object.keys(tout), ...Object.keys(veux)])].map(k => { const v = parCle.get(k); return v && [v.cle, v.groupe, v.i.num ?? '', tout[k] ?? 0, k in veux ? 1 : '', champ(v.c.nom), champ(v.c.en)].join(','); }).filter(Boolean);
    const url = URL.createObjectURL(new Blob(['\ufeffid,set,number,quantity,wish,nom,name\n' + lignes.join('\n') + '\n'], { type: 'text/csv' }));
    creer('a', { href: url, download: `collection-lorcana-${new Date().toLocaleDateString('sv')}.csv` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  function lireCsv(texte) {
    texte = texte.replace(/^\ufeff/, '');
    const premiere = texte.split('\n', 1)[0], sep = [',', ';', '\t'].sort((a, b) => premiere.split(b).length - premiere.split(a).length)[0];
    const lignes = [[]];
    let champ = '', dedans = false;
    for (let i = 0; i < texte.length; i++) {
      const x = texte[i];
      if (dedans) { if (x !== '"') champ += x; else if (texte[i + 1] === '"') { champ += x; i++; } else dedans = false; }
      else if (x === '"') dedans = true;
      else if (x === sep || x === '\n') { lignes.at(-1).push(champ.trim()); champ = ''; if (x === '\n') lignes.push([]); }
      else champ += x;
    }
    lignes.at(-1).push(champ.trim());
    return lignes.filter(l => l.some(Boolean));
  }
  function importer(texte) {
    const [entetes, ...lignes] = lireCsv(texte), noms = (entetes ?? []).map(t => plat(t));
    const colonne = (...possibles) => noms.findIndex(n => possibles.includes(n));
    const id = colonne('id'), set = colonne('set', 'set number', 'set code', 'chapitre'), num = colonne('number', 'card number', 'numero', 'collector number');
    const quantites = [colonne('quantity', 'quantite', 'count', 'qty'), colonne('normal'), colonne('foil')].filter(i => i >= 0);
    if (set < 0 || num < 0 || !quantites.length) throw new Error('Ce fichier n’a pas les colonnes « set », « number » et « quantity ».');
    const tout = {}, veux = {}, souhait = colonne('wish');
    let inconnues = 0;
    for (const l of lignes) {
      const q = quantites.reduce((n, i) => n + (parseInt(l[i]) || 0), 0);   // les brillantes sont ajoutées aux normales
      const voulue = souhait >= 0 && l[souhait] === '1';
      if (q <= 0 && !voulue) continue;
      const s = (l[set] ?? '').replace(/^0+(?=\w)/, ''), n = (l[num] ?? '').replace(/^0+(?=\w)/, ''), cle = parCle.has(l[id]) ? l[id] : parNumero.get(`${s}-${n}`);
      if (!cle) { inconnues++; continue; }
      if (voulue) veux[cle] = 1;
      if (q > 0) tout[cle] = Math.min(999, (tout[cle] ?? 0) + q);
    }
    return { tout, veux: souhait >= 0 ? veux : null, inconnues };
  }
  $('importer').addEventListener('change', async ev => {
    const fichier = ev.target.files[0], dire = t => { $('retour-import').textContent = t; };
    if (!fichier) return;
    try {
      const { tout, veux, inconnues } = importer(await fichier.text()), n = new Set([...Object.keys(tout), ...Object.keys(veux ?? {})]).size;
      if (!n) dire('Aucune carte reconnue dans ce fichier. Ta collection n’a pas changé.');
      else if (Object.keys(collection.lire()).length && !confirm(`Remplacer ta collection actuelle par les ${n} versions de ce fichier ?`)) dire('Import annulé. Ta collection n’a pas changé.');
      else if (!collection.garder(tout)) dire('Ton navigateur bloque l’enregistrement : rien n’a été importé.');
      else { if (veux) souhaits.garder(veux); dire(`${n > 1 ? `${entier(n)} versions importées` : '1 version importée'}.${inconnues ? ` ${inconnues > 1 ? `${inconnues} lignes n’ont` : 'Une ligne n’a'} pas été reconnue${inconnues > 1 ? 's' : ''}.` : ''}`); dessiner(); }
    } catch (err) { dire(err.message); }
    ev.target.value = '';
  });

  form.addEventListener('submit', ev => ev.preventDefault());
  form.addEventListener('input', ev => {
    if (ev.target.id === 'voir' && $('voir').value === 'cherche') $('set').value = '';   // les souhaits se regardent tous ensemble
    limite = PAR_PAGE;
    if (ev.target.id === 'set') feuille = 0;
    dessiner();
  });
  $('plus').addEventListener('click', () => { limite += PAR_PAGE; dessiner(); });
  $('copier').addEventListener('click', async ev => {
    const b = ev.target, libelle = 'Copier ma liste de souhaits';
    const texte = versions.filter(v => v.cle in souhaits.lire()).map(v => `${v.c.nom} (${v.groupe}-${v.i.num ?? ''})`).join('\n');
    try { await navigator.clipboard.writeText(texte); b.textContent = 'Copié'; } catch { b.textContent = 'Copie refusée par le navigateur'; }
    setTimeout(() => { b.textContent = libelle; }, 2500);
  });
  document.addEventListener('collection', () => { chiffres(); troquer(); if (vue === 'classeur') majPages(); });
  chiffres(); troquer(); montrer();
})();
