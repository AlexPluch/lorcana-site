// Comparer deux listes : refait les sections de la page (écarts, chiffres, courbes, socle) pour la paire choisie.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// La page arrive déjà écrite pour la paire par défaut (standard et SKY) : sans JavaScript, elle reste lisible.
(() => {
  const $ = id => document.getElementById(id);
  const form = $('comparer');
  if (!form) return;
  const { creer, euros } = Lorcana;
  const { listes, menus } = JSON.parse($('listes').textContent), cartes = JSON.parse($('donnees').textContent).cartes;
  const defaut = form.dataset.defaut.split(' ');
  const s = n => n > 1 ? 's' : '';
  const famille = l => l.titre.split(', liste ')[0];                  // « Detectives », « Rétro vert-violet »
  const signe = n => n > 0 ? `+${n}` : `−${-n}`;

  const quantites = slug => new Map(listes[slug].cartes);                // indice de carte → exemplaires
  const bouton = i => { const b = creer('button', { type: 'button', className: 'lien', textContent: cartes[i].nom }); b.dataset.i = i; return b; };
  const cellule = (t, x) => { const c = creer(t, {}); c.append(x); return c; };
  const ligne = (...cases) => { const tr = creer('tr', {}); tr.append(...cases); return tr; };

  function courbe(slug, haut, titre) {
    const oui = [], non = [];
    for (const [i, q] of listes[slug].cartes) { const c = cartes[i], t = c.encrable ? oui : non; t[c.cout] = (t[c.cout] ?? 0) + q; }
    const max = Math.max(...listes[slug].cartes.map(([i]) => cartes[i].cout));
    const fig = creer('figure', { className: 'courbe' });
    fig.append(creer('figcaption', { textContent: titre }));
    const leg = creer('p', { className: 'legende' });
    leg.append(creer('span', { className: 'oui', textContent: 'Encrable' }), creer('span', { className: 'non', textContent: 'Non encrable' }));
    const ol = creer('ol', {}), table = creer('table', {});
    table.append(ligne(...['Coût', 'Encrables', 'Non encrables', 'Total'].map(t => cellule('th', t))));
    for (let k = 1; k <= max; k++) {
      const o = oui[k] ?? 0, x = non[k] ?? 0, n = o + x;
      const bulle = `Coût ${k} : ${n} carte${s(n)}` + (x ? `, dont ${x} non encrable${s(x)}` : '');
      const li = creer('li', {});
      li.setAttribute('aria-label', bulle);
      if (n) li.tabIndex = 0;
      const info = creer('span', { className: 'bulle', textContent: bulle });
      info.setAttribute('aria-hidden', 'true');
      li.append(info, creer('b', { textContent: n || '' }));
      for (const [cl, v] of [['non', x], ['oui', o]]) if (v) { const b = creer('i', { className: cl }); b.style.height = `${Math.round(v / haut * 150)}px`; li.append(b); }
      li.append(creer('small', { textContent: k }));
      ol.append(li);
      table.append(ligne(...[k, o, x, n].map(v => cellule('td', String(v)))));
    }
    const details = creer('details', {}), boite = creer('div', { className: 'tableau' });
    boite.append(table);
    details.append(creer('summary', { textContent: 'Voir en tableau' }), boite);
    fig.append(leg, ol, details);
    return fig;
  }

  function dessiner(a, b) {
    const A = listes[a], B = listes[b], qa = quantites(a), qb = quantites(b);
    const toutes = [...new Set([...qa.keys(), ...qb.keys()])], nom = i => cartes[i].nom;
    const ecarts = toutes.filter(i => (qa.get(i) ?? 0) !== (qb.get(i) ?? 0))
      .sort((x, y) => ((qb.get(x) ?? 0) - (qa.get(x) ?? 0)) - ((qb.get(y) ?? 0) - (qa.get(y) ?? 0)) || nom(x).localeCompare(nom(y), 'fr'));
    const commun = toutes.filter(i => (qa.get(i) ?? 0) === (qb.get(i) ?? 0))
      .sort((x, y) => cartes[x].cout - cartes[y].cout || nom(x).localeCompare(nom(y), 'fr'));
    const partage = toutes.reduce((n, i) => n + Math.min(qa.get(i) ?? 0, qb.get(i) ?? 0), 0);
    const total = slug => listes[slug].cartes.reduce((n, [, q]) => n + q, 0);
    const memes = a === b, paire = a === defaut[0] && b === defaut[1];

    document.querySelector('h1').textContent = paire ? 'Liste standard ou liste de SKY ?' : memes ? 'Choisis deux listes différentes' : `${A.court} ou ${B.court} ?`;
    document.querySelector('.chapo').textContent = paire
      ? `Les deux listes partagent ${partage} cartes sur 60. La standard a plus d'outils pour les parties longues, celle de SKY vise la régularité contre l'aggro.`
      : memes ? 'Les deux menus désignent la même liste.'
      : `${famille(A) === famille(B) ? `Les deux listes ${famille(A)}` : `${famille(A)} (${A.court}) et ${famille(B)} (${B.court})`} partagent ${partage} carte${s(partage)} sur ${Math.max(total(a), total(b))}.`;
    $('avis-leviathan').hidden = $('note-leviathan').hidden = !paire;

    const zone = $('comparaison');
    zone.hidden = memes;
    if (memes) return;
    const tete = (...t) => { const thead = creer('thead', {}); thead.append(ligne(...t.map(x => cellule('th', x)))); return thead; };
    const tableau = (thead, lignes) => {
      const t = creer('table', { className: 'comparatif' }), tb = creer('tbody', {});
      tb.append(...lignes); t.append(thead, tb);
      const boite = creer('div', { className: 'tableau' }); boite.append(t); return boite;
    };
    const lignesEcarts = ecarts.map(i => {
      const x = qa.get(i) ?? 0, y = qb.get(i) ?? 0, th = creer('th', { scope: 'row' });
      th.append(bouton(i));
      return ligne(th, ...[cartes[i].cout, x || '–', y || '–', signe(y - x)].map(v => cellule('td', String(v))));
    });
    const compte = (slug, test) => listes[slug].cartes.reduce((n, [i, q]) => n + (test(cartes[i]) ? q : 0), 0);
    const mesures = [['Personnages', c => c.type === 'Personnage'], ['Actions, chansons comprises', c => c.type === 'Action'],
      ['Chansons', c => c.sous.includes('Chanson')], ['Objets', c => c.type === 'Objet'], ['Lieux', c => c.type === 'Lieu'],
      ['Cartes encrables', c => c.encrable], ['Cartes coûtant 1 ou 2', c => c.cout <= 2]];
    const lignesChiffres = mesures.map(([n, t]) => { const th = creer('th', { scope: 'row', textContent: n }); return ligne(th, cellule('td', String(compte(a, t))), cellule('td', String(compte(b, t)))); });
    lignesChiffres.push(ligne(creer('th', { scope: 'row', textContent: 'Prix du deck' }), cellule('td', euros(A.prix)), cellule('td', euros(B.prix))));
    const parCout = slug => { const n = []; for (const [i, q] of listes[slug].cartes) n[cartes[i].cout] = (n[cartes[i].cout] ?? 0) + q; return Math.max(...n.filter(Boolean)); };
    const haut = Math.max(parCout(a), parCout(b));
    const courbes = creer('div', { className: 'duo courbes' });
    courbes.append(courbe(a, haut, `${A.court} : cartes par coût`), courbe(b, haut, `${B.court} : cartes par coût`));
    const socle = creer('ul', { className: 'socle' });
    socle.append(...commun.map(i => { const li = creer('li', {}); li.append(`${qa.get(i)} `, bouton(i)); return li; }));
    zone.replaceChildren(
      creer('h2', { textContent: 'Les cartes qui changent' }),
      ecarts.length ? tableau(tete('Carte', 'Coût', A.court, B.court, 'Écart'), lignesEcarts) : creer('p', { textContent: 'Aucune : les deux listes sont identiques.' }),
      creer('h2', { textContent: 'En chiffres' }), tableau(tete('', A.court, B.court), lignesChiffres),
      courbes,
      creer('h2', { textContent: 'Le socle commun' }),
      commun.length ? socle : creer('p', { textContent: 'Aucune carte en même nombre dans les deux listes.' }));
  }

  // Les boutons créés ici ne sont pas reliés par site.js (qui relie ceux présents au chargement) : un seul écouteur pour tous
  $('comparaison').addEventListener('click', ev => {
    const b = ev.target.closest('[data-i]');
    if (b && !b.dataset.relie) { ev.stopPropagation(); Lorcana.ouvrir(cartes, Number(b.dataset.i)); }
  }, true);
  for (const b of $('comparaison').querySelectorAll('[data-i]')) b.dataset.relie = '1';   // ceux de la page d'origine ont déjà leur écouteur

  // Arrivé depuis le dossier d'un deck (adresse avec ?a=) : le sous-menu reste celui du deck, sans les onglets de l'atelier
  const depuisDeck = new URLSearchParams(location.search).has('a');
  function sousMenu(a, b) {
    const nav = document.querySelector('nav.sous'), nom = listes[a].dossier;
    if (!depuisDeck || !nav || !menus[nom]) return;
    document.querySelector('nav.onglets')?.remove();
    nav.setAttribute('aria-label', nom);
    nav.replaceChildren(...menus[nom].map(([f, n]) => {
      const lien = creer('a', { href: f, textContent: n });
      if (f.startsWith('comparer.html')) { lien.href = `comparer.html?a=${a}&b=${b}`; lien.setAttribute('aria-current', 'page'); }
      return lien;
    }));
  }

  function choisir() {
    const a = form.elements.a.value, b = form.elements.b.value;
    dessiner(a, b);
    sousMenu(a, b);
    const url = new URL(location.href);
    url.searchParams.set('a', a); url.searchParams.set('b', b);
    history.replaceState(null, '', url);
  }
  form.addEventListener('change', choisir);
  $('inverser').addEventListener('click', () => { [form.elements.a.value, form.elements.b.value] = [form.elements.b.value, form.elements.a.value]; choisir(); });
  form.addEventListener('submit', ev => ev.preventDefault());
  const p = new URLSearchParams(location.search);
  if (listes[p.get('a')] && listes[p.get('b')]) { form.elements.a.value = p.get('a'); form.elements.b.value = p.get('b'); choisir(); }
})();
