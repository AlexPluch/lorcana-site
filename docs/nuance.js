// « Suggérer une nuance » : le lecteur sélectionne un passage d'un guide, le site prépare un message à coller dans Discord ou à envoyer par e-mail.
// Rien n'est envoyé ni enregistré par le site. Sans JavaScript, il reste le lien vers l'adresse de contact (site.py, bloc_nuance).
(() => {
  const bloc = document.getElementById('nuance');
  if (!bloc) return;
  const { creer } = Lorcana, MAX = 500;
  const adresse = bloc.querySelector('a[href^="mailto:"]').getAttribute('href').slice(7);
  const page = document.querySelector('link[rel=canonical]')?.href ?? location.origin + location.pathname;
  const titre = document.querySelector('h1').textContent.trim();
  const net = t => t.replace(/\s+/g, ' ').trim();
  const zone = n => (n?.nodeType === 1 ? n : n?.parentElement)?.closest('#contenu, .intro');

  // La partie : le dernier titre placé avant le passage. Son ancre (la sienne, ou celle de sa section) mène droit au bon endroit.
  function partie(noeud) {
    let trouve = null;
    for (const h of document.querySelectorAll('#contenu h2, #contenu h3'))
      if (h.contains(noeud) || h.compareDocumentPosition(noeud) & Node.DOCUMENT_POSITION_FOLLOWING) trouve = h; else break;
    const ancre = trouve && (trouve.id || trouve.closest('section[id]')?.id);
    return { nom: trouve ? net(trouve.textContent) : '', lien: ancre ? `${page}#${ancre}` : page };
  }
  function choisi() {
    const s = getSelection();
    if (!s.rangeCount || s.isCollapsed) return null;
    const r = s.getRangeAt(0), texte = net(s.toString());
    if (texte.length < 3 || !zone(r.startContainer) || !zone(r.endContainer) || bloc.contains(r.startContainer)) return null;
    return { texte: texte.length > MAX ? `${texte.slice(0, MAX - 1)}…` : texte, ...partie(r.startContainer) };
  }

  const champ = (id, nom, props, balise = 'textarea') => {
    const c = creer(balise, { id, ...props });
    return [c, creer('p', { className: 'champ' }, creer('label', { htmlFor: id, textContent: nom }), c)];
  };
  const [passage, lignePassage] = champ('nuance-passage', 'Le passage', { rows: 3, maxLength: MAX, placeholder: 'Colle ici la phrase du guide (facultatif)' });
  const [version, ligneVersion] = champ('nuance-version', 'Ce que tu dirais', { rows: 3, maxLength: 700, required: true });
  const [raison, ligneRaison] = champ('nuance-raison', 'Pourquoi (facultatif)', { rows: 2, maxLength: 700, placeholder: 'Vu en tournoi, en ligne, contre quel deck…' });
  const [pseudo, lignePseudo] = champ('nuance-pseudo', 'Ton pseudo, si tu acceptes d’être cité (facultatif)', { type: 'text', maxLength: 40, autocomplete: 'off' }, 'input');
  const ou = creer('p', { className: 'note' }), etat = creer('p', { className: 'note' });
  etat.setAttribute('role', 'status');
  const copier = creer('button', { type: 'submit', textContent: 'Copier le message' });
  const mail = creer('button', { type: 'button', className: 'second', textContent: 'Préparer l’e-mail' });
  const fermer = creer('button', { type: 'button', className: 'second', textContent: 'Fermer' });
  const secours = creer('textarea', { rows: 6, readOnly: true, hidden: true });
  secours.setAttribute('aria-label', 'Le message à copier');
  const choix = creer('div', { className: 'choix-mail', hidden: true });
  const form = creer('form', {}, creer('h2', { id: 'titre-nuance', textContent: 'Suggérer une nuance' }), ou, lignePassage, ligneVersion, ligneRaison, lignePseudo,
    creer('p', { className: 'actions' }, copier, mail, fermer), etat, secours, choix,
    creer('p', { className: 'note', textContent: 'Le site n’envoie et ne garde rien : c’est toi qui colles le message sur Discord ou qui envoies l’e-mail.' }));
  const fenetre = creer('dialog', { id: 'fenetre-nuance', className: 'confirmer nuance' }, form);
  fenetre.setAttribute('aria-labelledby', 'titre-nuance');
  document.body.append(fenetre);

  let lieu = { nom: '', lien: page };
  const message = () => [
    'Nuance pour 19 Lore', `Page : ${titre}`, !lieu.nom ? null : `Partie : ${lieu.nom}`, `Lien : ${lieu.lien}`, '',
    !net(passage.value) ? null : `Passage : « ${net(passage.value)} »`, `Ce que je dirais : ${version.value.trim()}`,
    !raison.value.trim() ? null : `Pourquoi : ${raison.value.trim()}`,
    net(pseudo.value) ? `Me citer : oui, ${net(pseudo.value)}` : 'Me citer : non',
  ].filter(x => x !== null).join('\n');

  function ouvrir(x) {
    lieu = x ?? { nom: '', lien: page };
    passage.value = x?.texte ?? '';
    ou.textContent = lieu.nom ? `${titre}, partie « ${lieu.nom} »` : titre;
    etat.textContent = ''; secours.hidden = true; choix.hidden = true;
    pastille.hidden = true;
    fenetre.showModal();
    (x ? version : passage).focus();
  }
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const texte = message();
    choix.hidden = true;
    try {
      await navigator.clipboard.writeText(texte);
      etat.textContent = 'Message copié, mais pas encore envoyé : colle-le dans Discord.';
      secours.hidden = true;
    } catch {
      etat.textContent = 'Ton navigateur refuse la copie : copie le texte ci-dessous.';
      secours.value = texte; secours.hidden = false; secours.focus(); secours.select();
    }
  });
  // Un lien mailto: n'ouvre rien si aucune application d'e-mail n'est réglée : le lecteur choisit donc sa messagerie, et l'adresse reste visible.
  mail.addEventListener('click', () => {
    if (!form.reportValidity()) { etat.textContent = 'Écris d’abord ce que tu dirais.'; return; }
    const objet = encodeURIComponent(`Nuance : ${titre}`), corps = encodeURIComponent(message().replaceAll('\n', '\r\n')), a = encodeURIComponent(adresse);
    const lien = (nom, href, dehors) => creer('a', { className: 'bouton', textContent: nom, href, ...(dehors ? { target: '_blank', rel: 'noopener' } : {}) });
    choix.replaceChildren(
      creer('p', {}, creer('strong', { textContent: 'Ton avis n’est pas encore parti.' }), ' Choisis ta messagerie : le message s’y ouvre déjà rempli, puis clique sur Envoyer là-bas.'),
      creer('p', { className: 'actions' },
        lien('Gmail', `https://mail.google.com/mail/?view=cm&fs=1&to=${a}&su=${objet}&body=${corps}`, true),
        lien('Outlook', `https://outlook.live.com/mail/0/deeplink/compose?to=${a}&subject=${objet}&body=${corps}`, true),
        lien('Application e-mail', `mailto:${adresse}?subject=${objet}&body=${corps}`)),
      creer('p', { className: 'note' }, `Une autre messagerie ? Copie le message et envoie-le à ${adresse}.`));
    for (const a of choix.querySelectorAll('a')) a.addEventListener('click', () => {
      etat.textContent = `Dernière étape : clique sur Envoyer dans ${a.textContent === 'Application e-mail' ? 'ton application e-mail' : a.textContent}. Sans cela, je ne reçois rien.`;
    });
    choix.hidden = false; etat.textContent = ''; secours.hidden = true;
    choix.querySelector('a').focus();
  });
  fermer.addEventListener('click', () => fenetre.close());
  form.addEventListener('input', () => { etat.textContent = ''; secours.hidden = true; choix.hidden = true; });

  // Le bouton du bas de page, toujours là : au clavier, ou sans rien sélectionner
  const fixe = creer('button', { type: 'button', className: 'second', textContent: 'Suggérer une nuance' });
  fixe.addEventListener('click', () => ouvrir(null));
  bloc.replaceChildren(creer('span', { textContent: 'Tu joues ce passage autrement ? Sélectionne-le dans la page, ou écris directement ta remarque.' }), fixe);

  // La pastille : elle suit la sélection, en bas de l'écran, là où aucun menu du téléphone ne la cache
  const pastille = creer('button', { type: 'button', id: 'pastille-nuance', textContent: 'Suggérer une nuance', hidden: true });
  document.body.append(pastille);
  let garde = null, attente;
  document.addEventListener('selectionchange', () => {
    clearTimeout(attente);
    attente = setTimeout(() => {
      if (fenetre.open) return;
      const x = choisi();
      if (x) garde = x;
      pastille.hidden = !x;
    }, 250);
  });
  pastille.addEventListener('pointerdown', ev => ev.preventDefault());      // garder la sélection visible pendant l'appui
  pastille.addEventListener('click', () => ouvrir(garde));
})();
