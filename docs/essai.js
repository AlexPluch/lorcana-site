// Main d'essai sur la page d'un deck : piocher 7 cartes au hasard, choisir celles à renvoyer (mulligan), puis piocher.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
// Mulligan Lorcana : les cartes choisies vont sous la pioche, on en pioche autant, puis on mélange. Une seule fois.
(() => {
  const zone = document.getElementById('essai');
  if (!zone) return;
  const { creer } = Lorcana;
  const d = JSON.parse(document.getElementById('donnees').textContent);
  const paquet = JSON.parse(zone.dataset.deck).flatMap(([i, q]) => Array(q).fill(i));   // un indice de carte par exemplaire
  const $ = s => zone.querySelector(s);
  const main = $('.main-essai'), etat = $('.etat-essai');
  let pioche = [], tenues = [], choisies = new Set(), mulligan = false, tirees = 0;

  const melanger = t => { for (let k = t.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [t[k], t[j]] = [t[j], t[k]]; } return t; };
  const s = n => n > 1 ? 's' : '';

  function dessiner(nouvelles = 0) {
    main.replaceChildren(...tenues.map((i, k) => {
      const c = d.cartes[i], choisie = choisies.has(k);
      const b = creer('button', { type: 'button', className: 'carte-essai' + (choisie ? ' renvoyee' : '') + (k >= tenues.length - nouvelles ? ' neuve' : '') });
      b.setAttribute('aria-pressed', mulligan ? 'false' : String(choisie));
      b.setAttribute('aria-label', `${c.nom}, coût ${c.cout}${c.encrable ? ', encrable' : ''}` + (mulligan ? '' : choisie ? ' : à renvoyer' : ''));
      b.dataset.k = k;
      b.style.setProperty('--n', k - (tenues.length - nouvelles));        // décalage de l'animation d'arrivée
      b.append(creer('img', { src: d.images + c.imp[0].mini, alt: '', width: 367, height: 512, loading: 'lazy', decoding: 'async' }));
      return creer('li', {}, b);
    }));
    const encrables = tenues.filter(i => d.cartes[i].encrable).length;
    const couts = tenues.map(i => d.cartes[i].cout), petits = couts.filter(x => x <= 2).length;
    etat.textContent = !tenues.length ? '' : `${tenues.length} carte${s(tenues.length)} en main, dont ${encrables} encrable${s(encrables)} et ${petits} à 2 encres ou moins. `
      + (mulligan ? `${pioche.length} dans la pioche${tirees ? `, ${tirees} piochée${s(tirees)} depuis le mulligan` : ''}.`
        : choisies.size ? `${choisies.size} carte${s(choisies.size)} à renvoyer.` : 'Touche les cartes à renvoyer, puis valide le mulligan.');
    $('[data-essai="mulligan"]').disabled = mulligan || !tenues.length;
    $('[data-essai="mulligan"]').textContent = choisies.size ? `Renvoyer ${choisies.size} carte${s(choisies.size)}` : 'Garder cette main';
    $('[data-essai="piocher"]').disabled = !mulligan || !pioche.length;
    zone.classList.toggle('apres-mulligan', mulligan);
  }

  function nouvelle() {
    pioche = melanger([...paquet]); tenues = pioche.splice(0, 7); choisies = new Set(); mulligan = false; tirees = 0;
    dessiner(7);
  }

  zone.addEventListener('click', ev => {
    const b = ev.target.closest('button');
    if (!b) return;
    if (b.dataset.essai === 'nouvelle') return nouvelle();
    if (b.dataset.essai === 'mulligan') {
      const renvoyees = [...choisies].map(k => tenues[k]);
      tenues = tenues.filter((_, k) => !choisies.has(k));
      const neuves = pioche.splice(0, renvoyees.length);                // piochées AVANT de remettre les autres dans la pioche
      tenues.push(...neuves);
      pioche = melanger([...pioche, ...renvoyees]);
      choisies = new Set(); mulligan = true;
      return dessiner(neuves.length);
    }
    if (b.dataset.essai === 'piocher') { tenues.push(pioche.shift()); tirees++; return dessiner(1); }
    if (b.classList.contains('carte-essai')) {
      const k = Number(b.dataset.k);
      if (mulligan) return Lorcana.ouvrir(tenues.map(i => d.cartes[i]), k);
      choisies.has(k) ? choisies.delete(k) : choisies.add(k);
      dessiner();
    }
  });
})();
