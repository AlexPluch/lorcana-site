// Suivi de collection : une quantité par version de carte, gardée dans ce navigateur.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const { creer, euros, plat, collection, souhaits } = Lorcana, PAR_PAGE = 250;
  const $ = id => document.getElementById(id);
  const form = $('classeur'), grille = $('cartes');
  const entier = n => n.toLocaleString('fr-FR');
  let base;
  try { base = await Lorcana.charger(form.dataset.source); } catch {
    $('compte').textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  const numero = i => parseInt(i.num) || 0;
  const versions = base.cartes.flatMap(c => c.imp.map((i, n) => ({ c, i, n, cle: collection.cle(i), groupe: i.promo ?? i.set, noms: plat(`${c.nom} ${c.en}`) })))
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
      b.addEventListener('click', () => { $('set').value = o.value; $('voir').value = ''; $('q').value = ''; limite = PAR_PAGE; dessiner(); form.scrollIntoView(); });
      return creer('div', { className: 'etage' }, b, creer('span', { className: 'jauge', ariaHidden: 'true' }, barre), creer('span', { textContent: `${s.ai} sur ${s.total}` }));
    }));
  }

  function dessiner() {
    const tout = collection.lire(), veux = souhaits.lire(), set = $('set').value, voir = $('voir').value, q = plat($('q').value.trim());
    montrees = versions.filter(v => (!set || v.groupe === set) && (!q || (/^\d+$/.test(q) ? numero(v.i) === Number(q) : q.includes('/') ? plat(Lorcana.numero(v.i)) === q : q.split(' ').every(m => v.noms.includes(m)))) &&
      (voir === 'cherche' ? v.cle in veux : !voir || (voir === 'oui') === (tout[v.cle] > 0)));
    // Tri : par défaut, ordre des chapitres du menu puis numéro de la carte (comme dans un classeur)
    const rang = new Map([...$('set').options].map((o, k) => [o.value, k])), prix = v => v.i.prix || v.i.foil || 0;
    const tri = $('tri').value, parNum = (a, b) => (rang.get(a.groupe) ?? 999) - (rang.get(b.groupe) ?? 999) || numero(a.i) - numero(b.i) || !!a.i.vo - !!b.i.vo;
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
        creer('span', { className: 'info', textContent: `${v.i.promo ? `${Lorcana.numero(v.i)}${v.i.vo ? ' en anglais' : ''}` : `${v.i.num == null ? '' : `${Lorcana.numero(v.i)}, `}${v.i.rarete}`}, ${euros(v.i.prix ?? v.i.foil)}` }));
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
    dessiner();
  });
  $('plus').addEventListener('click', () => { limite += PAR_PAGE; dessiner(); });
  $('copier').addEventListener('click', async ev => {
    const b = ev.target, libelle = 'Copier ma liste de souhaits';
    const texte = versions.filter(v => v.cle in souhaits.lire()).map(v => `${v.c.nom} (${v.groupe}-${v.i.num ?? ''})`).join('\n');
    try { await navigator.clipboard.writeText(texte); b.textContent = 'Copié'; } catch { b.textContent = 'Copie refusée par le navigateur'; }
    setTimeout(() => { b.textContent = libelle; }, 2500);
  });
  document.addEventListener('collection', chiffres);
  chiffres(); dessiner();
})();
