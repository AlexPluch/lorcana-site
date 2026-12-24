// Accueil : le défi du jour (puzzle et carte mystère, état et série) et les nouveautés depuis la dernière visite.
// Copié de assets/ vers docs/ par site.py : modifier la version de assets/.
(() => {
  const lire = cle => { try { return JSON.parse(localStorage.getItem(cle)) ?? {}; } catch { return {}; } };
  const auj = Lorcana.dateDuJour(), hier = Lorcana.dateDuJour(-1);

  // Défi du jour
  const defis = document.getElementById('defis');
  if (defis) {
    const puzzles = JSON.parse(defis.dataset.puzzles);
    const [id, titre] = puzzles[Lorcana.numeroDuJour() % puzzles.length];
    const lien = document.getElementById('defi-puzzle');
    lien.href = `puzzles.html#${id}`;
    document.getElementById('defi-puzzle-titre').textContent = titre;
    const etat = (el, d, fait) => {
      const serie = d.dernier === auj || d.dernier === hier ? d.serie ?? 0 : 0;
      el.textContent = fait ? `Fait aujourd'hui${serie > 1 ? ` · série de ${serie} jours` : ''}`
                            : serie ? `Série de ${serie} jour${serie > 1 ? 's' : ''} : à toi de la prolonger` : 'À jouer';
      el.classList.toggle('fait', fait);
    };
    const p = lire('lorcana-defi').puzzle ?? {}, c = lire('lorcana-jeu');
    etat(document.getElementById('defi-puzzle-etat'), p, p.jour === auj);
    etat(document.getElementById('defi-carte-etat'), c, c.jour === auj);
  }

  // Quoi de neuf : on retient le jour de la visite précédente pour marquer ce qui est arrivé depuis
  const neuf = document.getElementById('quoi-de-neuf');
  if (neuf) {
    const v = lire('lorcana-visite');
    let vu = v.vu;
    if (v.courant !== auj) {
      vu = v.courant;
      try { localStorage.setItem('lorcana-visite', JSON.stringify({ vu, courant: auj })); } catch { /* navigation privée */ }
    }
    if (!vu) return;                                              // première visite : tout est nouveau, rien à signaler
    const nouveaux = [...neuf.querySelectorAll('li[data-date]')].filter(li => li.dataset.date > vu);
    for (const li of nouveaux) li.querySelector('a').append(' ', Lorcana.creer('span', { className: 'nouveau', textContent: 'nouveau' }));
    const date = new Date(vu + 'T12:00:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' });
    const tous = nouveaux.length === neuf.querySelectorAll('li[data-date]').length;   // la page n'en garde qu'une partie : il peut y en avoir plus
    document.getElementById('depuis').textContent = nouveaux.length
      ? `${tous ? 'Au moins ' : ''}${nouveaux.length} nouveauté${nouveaux.length > 1 ? 's' : ''} depuis ta dernière visite, le ${date}.`
      : `Rien de neuf depuis ta dernière visite, le ${date}.`;
  }
})();
