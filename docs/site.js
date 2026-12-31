// Fenêtre « carte en grand » et boutons de copie, communs à toutes les pages.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
const Lorcana = (() => {
  const creer = (balise, props = {}, ...enfants) => {
    const el = Object.assign(document.createElement(balise), props);
    el.append(...enfants.filter(x => x !== null && x !== undefined));
    return el;
  };
  const jour = iso => new Date(`${iso}T12:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
  const euros = v => v == null ? 'prix inconnu' : v.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' });

  // « Émeraude » et « emeraude », « cœur » et « coeur » doivent se trouver pareil
  const plat = t => t.toLowerCase().replaceAll('œ', 'oe').replaceAll('æ', 'ae').replaceAll('’', "'").normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ');
  // Numéro comme sur la carte, en bas à gauche : 82/204, ou 12/P3 pour une promo. Les versions spéciales continuent après le total (209/204).
  const enVo = i => typeof i.vo === 'string' ? i.vo : 'en anglais';      // langue d'une promo jamais imprimée en français
  const numero = i => { const t = i.promo ?? base.totaux?.[i.set]; return i.num == null ? '' : t ? `${i.num}/${t}` : `N° ${i.num}`; };
  const charges = {};                                        // une seule lecture par page, même si deux scripts la demandent
  const charger = source => charges[source] ??= fetch(source).then(async r => {
    if (!r.ok) throw new Error(r.status);
    return base = await r.json();
  }).catch(err => { delete charges[source]; throw err; });

  /* Collection : { identifiant de la version: quantité }, dans ce navigateur seulement (une promo peut
     porter le même numéro que la carte normale du chapitre : le numéro ne suffit pas). Relue avant chaque écriture,
     pour ne pas écraser ce qui a été compté dans un autre onglet. */
  const collection = {
    cle: i => String(i.id),
    lire() { try { return JSON.parse(localStorage.getItem('lorcana-collection')) ?? {}; } catch { return {}; } },
    garder(tout) {
      let ok = true;
      try { localStorage.setItem('lorcana-collection', JSON.stringify(tout)); } catch { ok = false; }
      document.dispatchEvent(new Event('collection'));
      return ok;
    },
    total(carte, tout = this.lire()) { return carte.imp.reduce((n, i) => n + (tout[this.cle(i)] ?? 0), 0); },
  };
  // Liste de souhaits : { identifiant de la version: 1 }
  const souhaits = {
    lire() { try { return JSON.parse(localStorage.getItem('lorcana-souhaits')) ?? {}; } catch { return {}; } },
    garder(tout) {
      let ok = true;
      try { localStorage.setItem('lorcana-souhaits', JSON.stringify(tout)); } catch { ok = false; }
      document.dispatchEvent(new Event('collection'));
      return ok;
    },
  };

  /* Deck en construction : le texte du testeur, une ligne par carte. Les boutons + et − modifient ce texte,
     donc une liste collée et un deck construit carte par carte sont la même chose. */
  const deck = {
    serrer: t => plat(t).replace(/[^\p{L}\p{N}]/gu, ''),
    lire() { try { return localStorage.getItem('lorcana-testeur') ?? ''; } catch { return ''; } },
    garder(texte) {
      let ok = true;
      try { localStorage.setItem('lorcana-testeur', texte); } catch { ok = false; }
      document.dispatchEvent(new Event('deck'));
      return ok;
    },
    // « 4 Nom », « 4x Nom », « Nom x4 », avec ou sans « (12-34) » à la fin. q vaut null sans quantité.
    ligne(brute) {
      const t = brute.trim(), avant = t.match(/^(\d{1,3})\s*[x×]?\s+(.+)$/i), apres = t.match(/^(.+?)\s+[x×]\s*(\d{1,3})$/i);
      const [q, nom] = avant ? [Number(avant[1]), avant[2]] : apres ? [Number(apres[2]), apres[1]] : [null, t];
      return { q, nom, court: nom.replace(/\s*[([][^)\]]*[)\]]\s*$/, '') };
    },
    est(c, { nom, court }) {
      const cles = c.homonyme ? [this.serrer(c.en)] : [this.serrer(c.nom), this.serrer(c.en)];
      return cles.includes(this.serrer(nom)) || cles.includes(this.serrer(court));
    },
    quantite(c) { return this.lire().split('\n').map(l => this.ligne(l)).filter(l => this.est(c, l)).reduce((n, l) => n + (l.q ?? 1), 0); },
    changer(c, pas) {
      const lignes = this.lire().split('\n').filter(l => l.trim()), i = lignes.findIndex(l => this.est(c, this.ligne(l)));
      const q = (i < 0 ? 0 : this.ligne(lignes[i]).q ?? 1) + pas;
      if (i < 0) { if (q > 0) lignes.push(`${q} ${c.homonyme ? c.en : c.nom}`); }
      else if (q > 0) lignes[i] = `${q} ${this.ligne(lignes[i]).nom}`;
      else lignes.splice(i, 1);
      return this.garder(lignes.join('\n'));
    },
  };
  const refus = () => alert('Ton navigateur bloque l’enregistrement : rien ne peut être gardé.');

  // Boutons − et +. Tous ceux de la page se mettent à jour ensemble.
  function compteur(nom, lire, ajouter, max = 999) {
    const boite = creer('span', { className: 'possede' }), n = creer('output');
    const bouton = (texte, aria, pas) => {
      const b = creer('button', { type: 'button', textContent: texte });
      b.setAttribute('aria-label', aria);
      b.addEventListener('click', () => { if (!ajouter(pas)) refus(); });
      return b;
    };
    boite.append(bouton('−', `Retirer un exemplaire, ${nom}`, -1), n, bouton('+', `Ajouter un exemplaire, ${nom}`, 1));
    boite.maj = () => {
      const q = lire();
      n.textContent = q;
      boite.classList.toggle('oui', q > 0);
      boite.firstChild.disabled = q === 0;
      boite.lastChild.disabled = q >= max;
    };
    boite.maj();
    return boite;
  }
  function quantite(version, nom) {
    const cle = collection.cle(version);
    return compteur(nom, () => collection.lire()[cle] ?? 0, pas => {
      const tout = collection.lire(), q = Math.max(0, (tout[cle] ?? 0) + pas);
      if (q) tout[cle] = q; else delete tout[cle];
      return collection.garder(tout);
    });
  }
  const auDeck = c => compteur(`${c.nom}, dans le deck`, () => deck.quantite(c), pas => deck.changer(c, pas), c.max ?? 99);
  function souhait(version, nom) {
    const cle = collection.cle(version), b = creer('button', { type: 'button', className: 'souhait', title: 'Je la cherche' });
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5S3.5 15.5 3.5 9.3A4.6 4.6 0 0 1 12 6.9a4.6 4.6 0 0 1 8.5 2.4c0 6.2-8.5 11.2-8.5 11.2Z"/></svg>';
    b.setAttribute('aria-label', `Je la cherche, ${nom}`);
    b.maj = () => b.setAttribute('aria-pressed', cle in souhaits.lire());
    b.addEventListener('click', () => {
      const tout = souhaits.lire();
      if (cle in tout) delete tout[cle]; else tout[cle] = 1;
      if (!souhaits.garder(tout)) refus();
    });
    b.maj();
    return b;
  }
  for (const type of ['collection', 'deck'])
    document.addEventListener(type, () => { for (const b of document.querySelectorAll('.possede, .souhait')) b.maj(); });
  addEventListener('storage', ev => {                          // changement fait dans un autre onglet
    if (['lorcana-collection', 'lorcana-souhaits'].includes(ev.key)) document.dispatchEvent(new Event('collection'));
    if (ev.key === 'lorcana-testeur') document.dispatchEvent(new Event('deck'));
  });

  let base = { images: '', sets: {} }, liste = [], position = 0, choix = 0;

  const image = creer('img', { alt: '' });
  /* Brillance : un reflet coloré, multiplié par le masque de Ravensburger (blanc = brille), puis posé en lumière sur la carte.
     Le serveur refuse les lectures CORS, donc pas de mask-image : une superposition d'images ordinaires. */
  const masque = creer('img', { alt: '' }), eclat = creer('span', { className: 'eclat', hidden: true }, masque), holo = creer('span', { className: 'holo' }, image, eclat);
  masque.addEventListener('error', () => { eclat.hidden = true; });
  let brillant = false;
  const basculer = creer('button', { type: 'button', className: 'second', textContent: 'Voir en brillant' });
  basculer.addEventListener('click', () => { brillant = !brillant; briller(); });
  const pencher = (x, y) => {                                  // 0 à 1 ; 0,5 = carte à plat
    holo.style.setProperty('--x', x); holo.style.setProperty('--y', y);
  };
  holo.addEventListener('pointermove', ev => {
    const r = holo.parentElement.getBoundingClientRect(), borne = v => Math.min(1, Math.max(0, v));
    holo.classList.add('suit');
    pencher(borne((ev.clientX - r.left) / r.width), borne((ev.clientY - r.top) / holo.offsetHeight));
  });
  holo.addEventListener('pointerleave', () => { holo.classList.remove('suit'); pencher(0.5, 0.5); });
  // Téléphone : la carte suit l'inclinaison. Sur iPhone il faudrait une autorisation : le doigt suffit.
  let repos = null, incline = -1e4;
  // Sans souris, doigt ni inclinaison, le reflet se promène doucement : on voit tout de suite que la carte brille.
  const calme = { get matches() { return document.documentElement.dataset.magie !== 'on'; } };   // interrupteur « Magie » (magie.js)
  let boucle = 0;
  function promener(t) {
    boucle = 0;
    if (!fenetre.open || eclat.hidden || calme.matches) return;
    if (!holo.classList.contains('suit') && t - incline > 1500) pencher(0.5 + 0.42 * Math.sin(t / 1100), 0.5 + 0.3 * Math.sin(t / 1700));
    boucle = requestAnimationFrame(promener);
  }
  addEventListener('deviceorientation', ev => {
    if (!fenetre.open || eclat.hidden || ev.gamma === null || holo.classList.contains('suit')) return;
    repos ??= [ev.gamma, ev.beta];
    if (Math.hypot(ev.gamma - repos[0], ev.beta - repos[1]) < 4) return;   // téléphone immobile
    incline = performance.now();
    const v = (a, b) => Math.min(1, Math.max(0, 0.5 + (a - b) / 50));
    pencher(v(ev.gamma, repos[0]), v(ev.beta, repos[1]));
  });
  function briller() {
    const v = liste[position].imp[choix], oui = !!v.masque && (brillant || !!v.brillante);
    if (oui && !masque.src.endsWith(v.masque)) masque.src = base.images + v.masque;
    eclat.hidden = !oui;
    eclat.classList.toggle('arc', !!v.brillante);
    holo.classList.toggle('actif', oui);
    if (oui && !boucle) boucle = requestAnimationFrame(promener);
    basculer.hidden = !v.masque || !!v.brillante;
    basculer.setAttribute('aria-pressed', brillant);
    basculer.textContent = brillant ? 'Voir la version normale' : 'Voir en brillant';
  }
  const details = creer('div', { className: 'details' });
  const bouton = (texte, aria, action, classe = 'second') => {
    const b = creer('button', { type: 'button', textContent: texte, className: classe });
    if (aria) b.setAttribute('aria-label', aria);
    b.addEventListener('click', action);
    return b;
  };
  const fenetre = creer('dialog', { id: 'apercu' },
    creer('div', { className: 'contenu' }, creer('div', { className: 'vue' }, holo, basculer), details),
    creer('div', { className: 'commandes' },
      bouton('←', 'Carte précédente', () => aller(-1)),
      bouton('→', 'Carte suivante', () => aller(1)),
      bouton('Fermer', '', () => fenetre.close(), '')));
  fenetre.setAttribute('aria-label', 'Détail de la carte');
  document.body.append(fenetre);

  // Le texte suit les lignes imprimées sur la carte : ne garder un retour que là où une phrase finit (nouvelle capacité, rappel de règle)
  // ou entre un mot-clé seul sur sa ligne et le nom d'une capacité, écrit en capitales
  const CAPITALES = /^[\p{Lu}'’Œ-]{2,}/u;
  const enLignes = t => (t ?? '').split('\n').reduce((texte, ligne) => {
    if (/-$/.test(texte)) return texte + ligne;
    const nouvelle = /[.!?)»”]$/.test(texte) && /^[\p{Lu}(«“\d⟳]/u.test(ligne) || ligne.startsWith('•')
      || CAPITALES.test(ligne) && /(^|\n)[^\n]{1,30}$/.test(texte) && !/[\p{Lu}'’]{2,}$|[—:,]$/u.test(texte);
    return texte + (nouvelle ? '\n' : ' ') + ligne;
  });

  // « Jouée dans » : les listes du site qui jouent la carte (jouees.json, chargé à la première fiche ouverte)
  let jouees = null;
  function jouee(c) {
    const bloc = creer('div', { className: 'jouee' });
    bloc.hidden = true;
    const adresse = document.querySelector('meta[name="jouees"]')?.content;
    if (!adresse) return bloc;
    jouees ??= fetch(adresse).then(r => r.ok ? r.json() : {}).catch(() => ({}));
    jouees.then(t => {
      const l = t[c.cle];
      if (!l?.length) return;
      bloc.replaceChildren(creer('h3', { textContent: `Jouée dans ${l.length} liste${l.length > 1 ? 's' : ''} du site` }),
        creer('ul', {}, ...l.map(([slug, titre, q]) => creer('li', {}, creer('a', { href: `${slug}.html`, textContent: titre }), ` : ${q} exemplaire${q > 1 ? 's' : ''}`))));
      bloc.hidden = false;
    });
    return bloc;
  }

  function dessiner() {
    const c = liste[position], v = c.imp[choix];
    image.src = base.images + v.img;
    image.alt = c.nom;
    briller();
    const stats = [`Coût ${c.cout}`, c.encrable ? 'encrable' : 'non encrable',
      c.force != null && `force ${c.force}`, c.volonte != null && `volonté ${c.volonte}`,
      c.lore != null && `Lore ${c.lore}`, c.depl != null && `déplacement ${c.depl}`].filter(Boolean).join(', ');
    const versions = creer('ul', { className: 'versions' }, ...c.imp.map((i, n) => {
      const nom = i.promo ? `Promo ${i.num}/${i.promo}${i.vo ? `, ${enVo(i)}` : ''}${i.sansVisuel ? ' (image de la version normale)' : ''}` : `${base.sets[i.set] ?? i.set}${i.num == null ? '' : `, n° ${i.num}`} (${i.rarete})`;
      const b = bouton(nom, '', () => { choix = n; dessiner(); }, 'lien');
      b.setAttribute('aria-pressed', n === choix);
      const prix = [i.prix != null && euros(i.prix), i.foil != null && `${euros(i.foil)} en brillant`].filter(Boolean).join(', ')
        || (i.cote?.[0] ? `aucune vente connue, proposée à ${euros(i.cote[0])}` : 'prix inconnu');
      const ligne = creer('li', {}, creer('span', { className: 'version' }, b, creer('span', { className: 'info' }, prix)),
        creer('span', { className: 'mes' }, creer('span', { className: 'nom-compteur', textContent: 'J’en ai' }), quantite(i, `${c.nom}, ${nom}`)),
        creer('label', { className: 'cherche' }, souhait(i, `${c.nom}, ${nom}`), 'Je la cherche'));
      if (i.cm) ligne.firstChild.append(' ', creer('a', { href: i.cm, target: '_blank', rel: 'noopener', textContent: 'Cardmarket' }));
      return ligne;
    }));
    const legalite = [c.ban?.Core ? `Bannie en Core depuis le ${jour(c.ban.Core)}` : c.core ? 'Légale en Core' : 'Pas légale en Core',
      c.ban?.Infinity && `Bannie en Infinity depuis le ${jour(c.ban.Infinity)}`, c.univers && `Univers : ${c.univers}`].filter(Boolean).join('. ');
    // Carte française mal imprimée : le texte en carton, le bon, et ce que ça change (remplace l'errata officiel, plus long)
    const imprimees = (c.imprime ?? []).map(x => {
      const ou = c.imp.filter(i => x.ids.includes(i.id)).map(i => `${base.sets[i.set] ?? i.set}, n° ${i.num}`).join(' ; ');
      return creer('details', { open: true, className: 'mal-imprimee' }, creer('summary', { textContent: 'Carte française mal imprimée' }),
        creer('p', {}, creer('strong', { textContent: 'Imprimé' }), ` (${ou}) : ${x.imprime}`),
        creer('p', {}, creer('strong', { textContent: 'À lire' }), ` : ${x.lire}`),
        creer('p', {}, creer('strong', { textContent: 'Ce que ça change' }), ` : ${x.effet}`),
        creer('p', { className: 'info' }, x.statut === 'errata' ? 'Errata officiel. ' : 'Erreur de traduction signalée, sans annonce officielle trouvée : en tournoi, l’arbitre tranche. ', ['errata', 'visuel'].includes(x.statut) ? 'Le visuel affiché ici est déjà corrigé : ta carte peut dire autre chose. ' : '', creer('a', { href: 'mal-imprimees.html', textContent: 'Toutes les cartes mal imprimées' })));
    });
    const errata = c.imprime?.some(x => x.statut === 'errata') ? [] : (c.errata ?? []).map(t => creer('details', { open: true }, creer('summary', { textContent: 'Texte corrigé (errata)' }), creer('p', { className: 'effet', textContent: t })));
    const faq = c.faq ? [creer('details', {}, creer('summary', { textContent: `Questions de règles (${c.faq.length})` }),
      ...c.faq.flatMap(([q, r]) => [creer('p', { className: 'question', textContent: q }), creer('p', { textContent: r })]))] : [];
    // Les autres cartes du même personnage (toutes ses versions), comme sur les grandes bases de cartes
    const perso = c.nom.split(' - ')[0];
    const famille = (base.cartes ?? []).filter(x => x.nom.split(' - ')[0] === perso);
    const autres = famille.length > 1 ? [creer('h3', { textContent: `Toutes les cartes ${/^[aeiouyhàâéèêîïôœ]/i.test(perso) ? 'd’' : 'de '}${perso} (${famille.length})` }),
      creer('ul', { className: 'famille' }, ...famille.map((x, n) => {
        const v = x.imp.find(i => i.mini) ?? x.imp[0];
        const b = creer('button', { type: 'button', className: 'mini' }, creer('img', { loading: 'lazy', width: 367, height: 512, alt: '', src: base.images + v.mini }));
        b.setAttribute('aria-label', x.nom);
        if (x === c) b.setAttribute('aria-current', 'true');
        b.addEventListener('click', () => { liste = famille; position = n; choix = 0; dessiner(); fenetre.scrollTop = 0; });
        return creer('li', {}, b);
      }))] : [];
    const lien = new URL(`cartes.html?carte=${encodeURIComponent(c.cle)}`, location.href).href;
    const partager = bouton('Copier le lien de la carte', '', async ev => {
      try { await navigator.clipboard.writeText(lien); ev.target.textContent = 'Lien copié'; } catch { prompt('Lien de la carte :', lien); }
    }, 'second petit');
    details.replaceChildren(
      creer('h2', { textContent: c.nom }),
      c.en !== c.nom ? creer('p', { className: 'info', textContent: c.en }) : null ?? '',
      creer('p', { textContent: [c.encres.join(' / '), c.type, ...c.sous].filter(Boolean).join(', ') }),
      creer('p', { textContent: stats }),
      creer('p', { className: 'effet', textContent: enLignes(c.texte) || 'Pas de texte d’effet.' }),
      ...imprimees,
      creer('p', { className: 'au-deck' }, creer('span', { className: 'nom-compteur' }, 'Dans ', creer('a', { href: 'testeur.html', textContent: 'mon deck' }), ' :'), auDeck(c)),
      jouee(c),
      ...errata, ...faq,
      creer('p', { className: 'info', textContent: legalite }),
      creer('h3', { textContent: c.imp.length > 1 ? 'Versions, prix et ma collection' : 'Version, prix et ma collection' }), versions,
      ...autres, creer('p', {}, partager));
  }
  function aller(pas) {
    position = (position + pas + liste.length) % liste.length;
    choix = 0;
    dessiner();
    fenetre.scrollTop = 0;
    document.dispatchEvent(new CustomEvent('son', { detail: 'carte' }));
  }
  /* Bouton « retour » du téléphone ou du navigateur : il ferme la fenêtre du dessus au lieu de quitter la page.
     Chaque fenêtre ouverte ajoute une étape à l'historique ; la fermer autrement (bouton, Échap, clic dehors) retire cette étape.
     À appeler juste après showModal(). Fiche de carte, recherche, phrase en grand, historique du compteur, tirage au sort. */
  const ouvertes = [], suivies = new WeakSet();
  let etapes = 0, retraits = 0;                                // étapes ajoutées ; retraits demandés, pas encore faits par le navigateur
  const accorder = () => { while (!retraits && etapes < ouvertes.length) { etapes++; history.pushState({ fiche: true }, ''); } };
  const retirer = () => { retraits++; history.back(); };
  function retour(d) {
    if (!suivies.has(d)) {
      suivies.add(d);
      d.addEventListener('close', () => {
        const n = ouvertes.indexOf(d);
        if (n < 0 || d.open) return;                           // déjà fermée par « retour », ou rouverte entre-temps
        ouvertes.splice(n, 1);
        if (etapes > ouvertes.length) { etapes--; retirer(); }
      });
    }
    if (!ouvertes.includes(d)) ouvertes.push(d);
    accorder();
  }
  addEventListener('popstate', () => {
    if (retraits) { retraits--; accorder(); return; }          // fenêtre rouverte entre-temps : elle reprend une étape
    if (etapes) { etapes--; ouvertes.pop()?.close(); }
    else if (history.state?.fiche) retirer();                  // étape d'une fenêtre qui n'est plus là
  });
  // Page rechargée fenêtre ouverte, ou retour depuis une autre page : la fenêtre n'est plus là, son étape non plus
  if (history.state?.fiche) retirer();

  function ouvrir(cartes, i, version = 0) {
    liste = cartes; position = i; choix = version;
    dessiner();
    repos = null; pencher(0.5, 0.5);
    fenetre.showModal();
    retour(fenetre);
    document.dispatchEvent(new CustomEvent('son', { detail: 'carte' }));
  }
  fenetre.addEventListener('click', ev => { if (ev.target === fenetre) fenetre.close(); });   // clic hors de la fenêtre
  fenetre.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowLeft') aller(-1);
    if (ev.key === 'ArrowRight') aller(1);
  });

  // Défis du jour : la date locale (AAAA-MM-JJ, décalée de quelques jours si besoin) et son numéro, le même pour tout le monde
  const dateDuJour = (decalage = 0) => { const d = new Date(); d.setDate(d.getDate() + decalage); return d.toLocaleDateString('sv'); };
  const numeroDuJour = () => Math.round(Date.parse(dateDuJour() + 'T00:00:00Z') / 864e5);
  const jourCourt = () => new Date().toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit' });
  // Partager un résultat : la feuille de partage sur téléphone, sinon une copie dans le presse-papiers
  async function partager(texte, bouton) {
    const libelle = bouton.textContent;
    try {
      if (navigator.share && matchMedia('(pointer: coarse)').matches) { await navigator.share({ text: texte }); return; }
      await navigator.clipboard.writeText(texte);
      bouton.textContent = 'Copié : colle-le où tu veux';
    } catch (err) {
      if (err?.name === 'AbortError') return;          // partage annulé par l'utilisateur
      bouton.textContent = 'Copie refusée par le navigateur';
    }
    setTimeout(() => { bouton.textContent = libelle; }, 2500);
  }

  return { creer, euros, plat, numero, enVo, charger, collection, souhaits, deck, quantite, auDeck, souhait, ouvrir, retour, dateDuJour, numeroDuJour, jourCourt, partager, configurer: d => { base = d; } };
})();

// Decks, comparaison, matchups : les cartes citées sont dans la page, rien à télécharger
const donnees = document.getElementById('donnees');
if (donnees) {
  const d = JSON.parse(donnees.textContent);
  Lorcana.configurer(d);
  for (const b of document.querySelectorAll('[data-i]'))
    b.addEventListener('click', () => Lorcana.ouvrir(d.cartes, Number(b.dataset.i), Number(b.dataset.v ?? 0)));
  document.addEventListener('keydown', ev => {   // noms de cartes dans une phrase : Entrée et Espace, comme un bouton
    if ((ev.key === 'Enter' || ev.key === ' ') && !ev.repeat && ev.target.matches?.('span.lien[data-i]')) { ev.preventDefault(); ev.target.click(); }
  });
}

/* Aperçu de la carte au survol de son nom (souris), ou quand le nom reçoit le focus au clavier.
   Le clic ouvre toujours la carte en grand. Rien sur écran tactile : le toucher ouvre directement la carte. */
if (donnees && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  const d = JSON.parse(donnees.textContent);
  const apercu = Lorcana.creer('img', { className: 'apercu', alt: '', decoding: 'async' });
  apercu.hidden = true;
  document.body.append(apercu);
  const L = 240, H = L * 512 / 367;
  const placer = (x, y) => {
    // du côté où il y a le plus de place : sur la moitié droite de l'écran, l'aperçu passe à gauche du curseur
    const gauche = x < innerWidth / 2 && x + 24 + L < innerWidth ? x + 24 : x - 24 - L;
    apercu.style.left = `${Math.max(8, gauche)}px`;
    apercu.style.top = `${Math.min(Math.max(8, y - H / 2), innerHeight - H - 8)}px`;
  };
  const montrer = (b, x, y) => {
    const c = d.cartes[Number(b.dataset.i)], v = c?.imp[Number(b.dataset.v ?? 0)] ?? c?.imp[0];
    if (!v) return;
    if (!apercu.src.endsWith(v.img)) apercu.src = d.images + v.img;
    placer(x, y);
    apercu.hidden = false;
  };
  const cacher = () => { apercu.hidden = true; };
  document.addEventListener('pointerover', ev => {
    const b = ev.target.closest?.('[data-i]');
    if (b && ev.pointerType === 'mouse') montrer(b, ev.clientX, ev.clientY);
  });
  document.addEventListener('pointermove', ev => { if (!apercu.hidden && ev.target.closest?.('[data-i]')) placer(ev.clientX, ev.clientY); });
  document.addEventListener('pointerout', ev => { if (ev.target.closest?.('[data-i]') && !ev.relatedTarget?.closest?.('[data-i]')) cacher(); });
  document.addEventListener('focusin', ev => {
    const b = ev.target.closest?.('[data-i]');
    if (!b || !b.matches(':focus-visible')) return cacher();
    const r = b.getBoundingClientRect();
    montrer(b, r.right, r.top + r.height / 2);
  });
  document.addEventListener('focusout', cacher);
  for (const ev of ['click', 'scroll', 'keydown']) addEventListener(ev, cacher, { passive: true, capture: true });
}

// Onglets sur petit écran : l'onglet ouvert est amené dans la vue s'il dépasse
const onglet = document.querySelector('.onglets [aria-current]');
if (onglet) onglet.parentElement.scrollLeft = Math.max(0, onglet.offsetLeft + onglet.offsetWidth + 14 - onglet.parentElement.clientWidth);

// Sous-menu sur téléphone : il défile sur une ligne, la page en cours y reste visible
const ici = document.querySelector('.sous [aria-current]');
if (ici && ici.parentElement.scrollWidth > ici.parentElement.clientWidth) {
  // ne défile que si la page en cours dépasse à droite, et juste assez : le premier lien n'est pas coupé pour rien
  // calé sur le début d'un lien (jamais un lien coupé à gauche), le premier qui laisse la page en cours entière
  const barre = ici.parentElement, fin = ici.offsetLeft + ici.offsetWidth + 24, debut = barre.firstElementChild.offsetLeft;
  const depart = [...barre.children].find(a => fin - a.offsetLeft <= barre.clientWidth) ?? ici;
  if (fin > barre.clientWidth) {
    const cible = depart.offsetLeft - debut, manque = cible - (barre.scrollWidth - barre.clientWidth);
    if (manque > 0) barre.style.paddingRight = `${parseFloat(getComputedStyle(barre).paddingRight) + manque}px`;   // derniers liens : un peu de place au bout
    barre.scrollLeft = cible;
  }
}

// Touche « / » : le champ de recherche de la page s'il existe (cartes, encyclopédie, accueil), sinon la recherche dans tout le site
addEventListener('keydown', ev => {
  if (ev.key !== '/' || ev.ctrlKey || ev.metaKey || ev.altKey || ev.target.closest?.('input, textarea, select, [contenteditable]') || document.querySelector('dialog[open]')) return;
  const champ = document.querySelector('main input[type=search], .tete input[type=search]');
  ev.preventDefault();
  if (champ) { champ.focus(); champ.select(); } else if (window.ouvrirRecherche) ouvrirRecherche(); else location.href = 'cartes.html#q';
});

for (const b of document.querySelectorAll('.copier')) {
  const libelle = b.textContent;
  b.hidden = false;
  b.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(b.dataset.texte);
      b.textContent = 'Copié';
    } catch {
      b.textContent = 'Copie refusée par le navigateur';
    }
    setTimeout(() => { b.textContent = libelle; }, 2500);
  });
}

// Âge des relevés (prix, méta, actualités) : « il y a N jours », signalé au-delà de data-seuil jours
for (const t of document.querySelectorAll('time.age')) {
  const midi = new Date(); midi.setHours(12, 0, 0, 0);
  const jours = Math.round((midi - new Date(`${t.dateTime}T12:00`)) / 864e5);
  if (jours < 0) continue;
  const vieux = t.dataset.seuil && jours > Number(t.dataset.seuil);
  const quand = jours === 0 ? 'aujourd’hui' : jours === 1 ? 'hier' : `il y a ${jours} jours`;
  t.after(' ', Lorcana.creer('span', { className: vieux ? 'age vieux' : 'age', textContent: `(${quand}${vieux ? ', peut-être dépassé' : ''})` }));
}

// Mode hors ligne (sw.js) : en salle de tournoi, le site reste utilisable sans réseau
// Impression : un volet fermé ne s'imprime pas. Les ouvrir le temps d'imprimer, puis refermer ceux qui l'étaient.
{
  let fermes = [];
  addEventListener('beforeprint', () => { fermes = [...document.querySelectorAll('main details:not([open])')].filter(d => !d.matches('.solution-puzzle')); for (const d of fermes) d.open = true; });
  addEventListener('afterprint', () => { for (const d of fermes) d.open = false; fermes = []; });
}
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});

// Un tableau plus large que l'écran, sans lien dedans : le clavier doit pouvoir s'y arrêter pour le faire défiler
const large = new ResizeObserver(vus => {
  for (const { target: t } of vus) {
    if (t.tabIndex === 0 || t.scrollWidth <= t.clientWidth || t.querySelector('a, button')) continue;
    t.tabIndex = 0;
    t.setAttribute('role', 'region');
    t.setAttribute('aria-label', `Tableau à faire défiler : ${[...t.querySelectorAll('th')].slice(0, 3).map(x => x.textContent.trim()).filter(Boolean).join(', ')}`);
  }
});
for (const t of document.querySelectorAll('.tableau')) large.observe(t);
