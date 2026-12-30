// Testeur de deck : lit une liste collée, vérifie la légalité, calcule courbe, prix et chances de pioche.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(async () => {
  const { creer, euros, plat, collection, deck } = Lorcana;
  const $ = id => document.getElementById(id);
  const form = $('testeur'), champ = $('liste'), bilan = $('bilan'), suite = $('suite');
  const ENCRES = ['Ambre', 'Améthyste', 'Émeraude', 'Rubis', 'Saphir', 'Acier'];
  const classe = x => plat(x), nombre = (n, d = 1) => n.toLocaleString('fr-FR', { maximumFractionDigits: d });
  const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;

  let base;
  try { base = await Lorcana.charger(form.dataset.source); } catch {
    $('etat').textContent = 'Les cartes n’ont pas pu être chargées. Recharge la page pour réessayer.';
    return;
  }
  const { serrer } = deck;
  const parNom = new Map(), parVersion = new Map();
  for (const c of base.cartes) {
    for (const n of [c.nom, c.en]) {
      const k = serrer(n), deja = parNom.get(k);
      if (!deja || (!deja.core && c.core)) parNom.set(k, c);   // deux cartes ont parfois le même nom français : la plus récente gagne
    }
    for (const i of c.imp) if (i.num != null && (i.rarete !== 'Spécial' || !parVersion.has(`${i.set}-${i.num}`))) parVersion.set(`${i.set}-${i.num}`, c);
  }

  /* Lignes acceptées : « 4 Nom », « 4x Nom », « Nom x4 », avec ou sans « (12-34) » à la fin.
     Les lignes sans quantité (titres de section) sont signalées seulement si rien n'y correspond. */
  function lire(texte) {
    const cartes = new Map(), inconnues = [];
    for (const brute of texte.split('\n')) {
      const ligne = brute.trim();
      if (!ligne || /^(#|\/\/)/.test(ligne)) continue;
      // « 99 Puzzles » : un nom peut commencer par un nombre, on essaie d'abord la ligne entière
      const entiere = parNom.get(serrer(ligne)), { q, nom, court } = entiere ? { q: 1, nom: ligne, court: ligne } : deck.ligne(ligne);
      const version = nom.match(/\((\w+)[-\s#]+(\d+)\)\s*$/);
      const c = parNom.get(serrer(nom)) ?? parNom.get(serrer(court)) ?? (version && parVersion.get(`${version[1]}-${version[2]}`));
      if (c && q) cartes.set(c, (cartes.get(c) ?? 0) + q);
      else if (q !== null) inconnues.push([ligne, q, proche(court)]);
      else if (!/^[\p{L}' ]+[:(\d) ]*$/u.test(ligne)) inconnues.push([ligne, 1, proche(court)]);
    }
    return { liste: [...cartes].map(([c, q]) => [q, c]), inconnues };
  }
  // Carte au nom le plus ressemblant : part de groupes de 2 lettres en commun
  const paires = t => new Set(Array.from({ length: Math.max(0, t.length - 1) }, (_, i) => t.slice(i, i + 2)));
  let index;
  function proche(nom) {
    index ??= [...parNom].map(([k, c]) => [paires(k), c]);
    const p = paires(serrer(nom));
    let mieux = null, score = 0.5;
    for (const [q, c] of index) {
      let commun = 0;
      for (const x of p) if (q.has(x)) commun++;
      const s = 2 * commun / (p.size + q.size);
      if (s > score) { score = s; mieux = c; }
    }
    return mieux;
  }

  function verifier(liste, format) {
    const total = liste.reduce((n, [q]) => n + q, 0), encres = ENCRES.filter(x => liste.some(([, c]) => c.encres.includes(x)));
    const jour = iso => new Date(`${iso}T12:00`).toLocaleDateString('fr-FR');
    const pb = [];
    if (total < 60) pb.push(`${pluriel(total, 'carte')} : il en manque ${60 - total} pour arriver à 60.`);
    if (encres.length > 2) pb.push(`${encres.length} encres (${encres.join(', ')}) : le maximum est 2.`);
    for (const [q, c] of liste) {
      if (c.max != null && q > c.max) pb.push(`${c.nom} : ${pluriel(q, 'exemplaire')}, le maximum est ${c.max}.`);
      if (c.ban?.[format]) pb.push(`${c.nom} : bannie depuis le ${jour(c.ban[format])}.`);
      else if (format === 'Core' && !c.core) pb.push(`${c.nom} : plus dans les chapitres du format.`);
    }
    return pb;
  }
  function verdict(format, pb) {
    const ok = !pb.length, boite = creer('div', { className: 'verdict' });
    boite.innerHTML = `<svg viewBox="0 0 28 28" aria-hidden="true"><circle cx="14" cy="14" r="13" fill="${ok ? '#1d7a3e' : '#b3261e'}"/><path d="${ok ? 'm8 14.5 4 4 8-9' : 'm9.5 9.5 9 9m0-9-9 9'}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    boite.append(creer('strong', { textContent: `${ok ? 'Légal' : 'Pas légal'} en ${format}` }));
    if (!ok) boite.append(creer('ul', {}, ...pb.map(t => creer('li', { textContent: t }))));
    return boite;
  }

  // Même graphique que sur les pages de deck (fonction courbe de site.py)
  function courbe(liste) {
    const oui = [], non = [], fin = Math.max(...liste.map(([, c]) => c.cout)), debut = liste.some(([, c]) => c.cout === 0) ? 0 : 1;
    for (const [q, c] of liste) { const t = c.encrable ? oui : non; t[c.cout] = (t[c.cout] ?? 0) + q; }
    const couts = Array.from({ length: fin - debut + 1 }, (_, i) => i + debut), haut = Math.max(...couts.map(k => (oui[k] ?? 0) + (non[k] ?? 0)));
    const ol = creer('ol', {}, ...couts.map(k => {
      const a = oui[k] ?? 0, b = non[k] ?? 0, bulle = `Coût ${k} : ${pluriel(a + b, 'carte')}${b ? `, dont ${b} non encrable${b > 1 ? 's' : ''}` : ''}`;
      const li = creer('li', {}, creer('span', { className: 'bulle', ariaHidden: 'true', textContent: bulle }), creer('b', { textContent: a + b || '' }),
        ...[['non', b], ['oui', a]].filter(x => x[1]).map(([cl, v]) => { const i = creer('i', { className: cl }); i.style.height = `${v / haut * 150}px`; return i; }),
        creer('small', { textContent: k }));
      li.setAttribute('aria-label', bulle);
      if (a + b) li.tabIndex = 0;
      return li;
    }));
    return creer('figure', { className: 'courbe' }, creer('figcaption', { textContent: 'Nombre de cartes par coût en encre' }),
      creer('p', { className: 'legende' }, creer('span', { className: 'oui', textContent: 'Encrable' }), creer('span', { className: 'non', textContent: 'Non encrable' })), ol);
  }

  const famille = c => c.sous.includes('Chanson') ? 'Chanson' : c.type;
  const FAMILLES = [['Personnage', 'Personnages'], ['Action', 'Actions'], ['Chanson', 'Chansons'], ['Objet', 'Objets'], ['Lieu', 'Lieux']];

  function chances(liste, total) {
    const groupes = [...liste.map(([, c]) => [c.nom, x => x === c]), ['Une carte encrable', c => c.encrable], ['Un personnage qui coûte 2 ou moins', c => c.type === 'Personnage' && c.cout <= 2], ['Une chanson', c => famille(c) === 'Chanson']].map(([nom, test]) => [nom, liste.reduce((n, [q, c]) => n + (test(c) ? q : 0), 0)]).filter(x => x[1]);
    const champDe = (texte, select) => creer('div', { className: 'champ' }, creer('label', { textContent: texte, htmlFor: select.id }), select);
    const options = (id, liste) => creer('select', { id }, ...liste.map(([v, t]) => creer('option', { value: v, textContent: t })));
    const carte = options('carte', groupes.map(([n, q], i) => [i, `${n} (${q})`])), voulu = options('voulu', []), ordre = options('ordre', [[1, 'Je commence'], [0, 'Je joue en second']]);
    const mulligan = creer('input', { type: 'checkbox', checked: true }), corps = creer('tbody');
    const remplir = () => { const garde = voulu.value || 1, max = Math.min(4, groupes[carte.value][1]); voulu.replaceChildren(...Array.from({ length: max }, (_, i) => creer('option', { value: i + 1, textContent: i + 1 }))); voulu.value = Math.min(garde, max); };
    const calculer = () => corps.replaceChildren(...[0, 1, 2, 3, 4, 5, 6, 7].map(tour => {
      const p = Pioche.calculer([groupes[carte.value][1]], [Number(voulu.value)], total, tour ? tour - Number(ordre.value) : 0, mulligan.checked);
      const barre = creer('i'); barre.style.width = `${p * 100}%`;
      return creer('tr', {}, creer('th', { scope: 'row', textContent: tour ? `Tour ${tour}` : 'Main de départ' }),
        creer('td', {}, creer('span', { className: 'jauge', ariaHidden: 'true' }, barre), p > 0.999 && p < 1 ? '> 99,9 %' : `${nombre(p * 100)} %`));
    }));
    const boite = creer('div', { className: 'sort' }, champDe('Carte cherchée', carte), champDe('Exemplaires voulus', voulu), champDe('Ordre de jeu', ordre),
      creer('div', { className: 'cases' }, creer('label', {}, mulligan, ' Je renvoie les cartes inutiles au mulligan')));
    carte.addEventListener('change', remplir);
    boite.addEventListener('change', calculer);
    remplir(); calculer();
    return creer('section', {}, creer('h2', { textContent: 'Chances de pioche' }), boite,
      creer('table', { id: 'resultat' }, corps), creer('p', { className: 'note', textContent: 'Calcul exact. Les pioches données par tes cartes ne sont pas comptées.' }));
  }

  const copier = (texte, contenu) => {
    const b = creer('button', { type: 'button', className: 'second', textContent: texte });
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(contenu()); b.textContent = 'Copié'; } catch { b.textContent = 'Copie refusée par le navigateur'; }
      setTimeout(() => { b.textContent = texte; }, 2500);
    });
    return b;
  };

  function manquantes(liste) {
    const tout = collection.lire();
    return liste.map(([q, c]) => [Math.max(0, q - collection.total(c, tout)), c]).filter(([q]) => q);
  }
  const prixDe = liste => liste.reduce((n, [q, c]) => n + q * (c.prix ?? 0), 0);

  let courante = [];
  function analyser() {
    const { liste, inconnues } = lire(champ.value);
    try { localStorage.setItem('lorcana-testeur', champ.value); } catch { /* navigation privée */ }
    const vide = !liste.length;
    suite.hidden = vide;
    const soucis = inconnues.length ? [creer('h3', { textContent: inconnues.length > 1 ? `${inconnues.length} lignes non reconnues` : 'Une ligne non reconnue' }),
      creer('ul', { className: 'inconnues' }, ...inconnues.map(([ligne, q, c]) => {
        const li = creer('li', {}, `« ${ligne} » `);
        if (c) {
          const b = creer('button', { type: 'button', className: 'lien', textContent: `Remplacer par ${c.nom}` });
          b.addEventListener('click', () => { champ.value = champ.value.split('\n').map(l => l.trim() === ligne ? `${q} ${c.nom}` : l).join('\n'); analyser(); });
          li.append(b);
        } else li.append('Vérifie l’orthographe.');
        return li;
      }))] : [];
    if (vide) {
      bilan.replaceChildren(creer('p', { id: 'etat', textContent: inconnues.length ? 'Aucune carte reconnue pour l’instant.' : 'Colle ta liste, essaie un deck du site ou ajoute des cartes depuis la recherche : la légalité, la courbe et le prix s’affichent ici.' }), ...soucis);
      courante = [];
      return;
    }
    const total = liste.reduce((n, [q]) => n + q, 0), encrables = liste.reduce((n, [q, c]) => n + (c.encrable ? q : 0), 0);
    const cout = liste.reduce((n, [q, c]) => n + q * c.cout, 0) / total, sansPrix = liste.filter(([, c]) => c.prix == null).length;
    const trous = manquantes(liste), aDeja = Object.keys(collection.lire()).length > 0;
    const chiffre = (nom, valeur) => creer('div', {}, creer('dt', { textContent: nom }), creer('dd', { textContent: valeur }));
    const encres = ENCRES.filter(x => liste.some(([, c]) => c.encres.includes(x)));
    bilan.replaceChildren(
      verdict('Core', verifier(liste, 'Core')), verdict('Infinity', verifier(liste, 'Infinity')),
      creer('p', {}, ...(encres.length === 2 ? [creer('span', { className: 'encre double' }, ...encres.map(x => creer('i', { className: classe(x) })), encres.join('/'))] : encres.map(x => creer('span', { className: `encre ${classe(x)}`, textContent: x })))),
      creer('dl', { className: 'chiffres' }, chiffre('Cartes', total), chiffre('Encrables', `${encrables} (${nombre(encrables / total * 100, 0)} %)`), chiffre('Coût moyen', nombre(cout)), chiffre('Prix du deck', euros(prixDe(liste))),
        ...(aDeja ? [chiffre('Reste à acheter', euros(prixDe(trous)))] : [])),
      ...(sansPrix ? [creer('p', { className: 'info', textContent: `${pluriel(sansPrix, 'carte')} sans prix connu, non comptée${sansPrix > 1 ? 's' : ''}.` })] : []), ...soucis);

    courante = FAMILLES.flatMap(([f]) => liste.filter(([, c]) => famille(c) === f).sort((a, b) => a[1].cout - b[1].cout || a[1].nom.localeCompare(b[1].nom, 'fr')));
    const cartes = courante.map(x => x[1]), texte = cle => courante.map(([q, c]) => `${q} ${c[cle]}`).join('\n');
    const groupes = FAMILLES.flatMap(([f, titre]) => {
      const membres = courante.filter(([, c]) => famille(c) === f);
      if (!membres.length) return [];
      return [creer('h3', { textContent: `${titre} ` }, creer('span', { className: 'compte', textContent: membres.reduce((n, [q]) => n + q, 0) })),
        creer('ul', { className: 'grille' }, ...membres.map(([q, c]) => {
          const b = creer('button', { type: 'button', className: 'carte' },
            creer('span', { className: 'visuel' }, creer('img', { loading: 'lazy', width: 367, height: 512, alt: '', src: base.images + c.imp[0].mini }), creer('span', { className: 'qte', textContent: q })),
            creer('span', { className: 'nom', textContent: c.nom }), creer('span', { className: 'info', textContent: `Coût ${c.cout}, ${euros(c.prix)}` }));
          b.addEventListener('click', () => Lorcana.ouvrir(cartes, cartes.indexOf(c)));
          const manque = trous.find(x => x[1] === c)?.[0] ?? 0;
          return creer('li', {}, b, Lorcana.auDeck(c), aDeja ? creer('span', { className: `manque${manque ? ' trou' : ''}`, textContent: manque ? `Il t’en manque ${manque}` : 'Tu les as' }) : null);
        }))];
    });
    suite.replaceChildren(creer('h2', { textContent: 'Courbe d’encre' }), courbe(liste),
      ...(total >= 7 && total <= 200 ? [chances(liste, total)] : []),
      creer('h2', { textContent: 'Decklist' }),
      creer('p', { className: 'actions' }, copier('Copier en anglais', () => texte('en')), copier('Copier en français', () => texte('nom')),
        ...(aDeja && trous.length ? [copier('Copier les cartes qui manquent', () => trous.map(([q, c]) => `${q} ${c.en}`).join('\n'))] : [])),
      ...groupes);
  }

  let attente;
  champ.addEventListener('input', () => { clearTimeout(attente); attente = setTimeout(analyser, 300); });
  form.addEventListener('submit', ev => ev.preventDefault());
  form.addEventListener('click', ev => {
    if (ev.target.id === 'vider') champ.value = form.querySelector('#exemple').value = '';
    else return;
    analyser();
  });
  form.querySelector('#exemple').addEventListener('change', ev => { if (ev.target.value) { champ.value = ev.target.value; analyser(); } });
  document.addEventListener('collection', analyser);
  // Boutons + et − : le texte a changé, on relit tout, puis on rend le curseur au même bouton
  document.addEventListener('deck', () => {
    const actif = document.activeElement?.closest('#suite .possede') && document.activeElement, ici = actif?.getAttribute('aria-label');
    const rang = actif ? [...suite.querySelectorAll('.possede button')].indexOf(actif) : -1;
    champ.value = deck.lire();
    analyser();
    const boutons = [...suite.querySelectorAll('.possede button')];   // carte retirée du deck : le bouton voisin prend le relais
    if (ici) (boutons.find(b => b.getAttribute('aria-label') === ici && !b.disabled) ?? boutons[Math.min(rang, boutons.length - 1)])?.focus({ preventScroll: true });
  });
  champ.value = deck.lire() || champ.value;
  analyser();
})();
