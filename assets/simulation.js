// Moteur de rondes suisses, partagé par « Quel deck jouer ? » et « Mon tournoi ». Sans page : testable avec node.
const Simulation = (() => {
  function melanger(t) { for (let i = t.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)), x = t[i]; t[i] = t[j]; t[j] = x; } return t; }

  /* Un tournoi : à chaque ronde, on apparie des joueurs au même score, au hasard, en évitant de rejouer le même adversaire.
     duel(i, j, ronde) rend 3 si i gagne, 0 s'il perd, 1 pour un nul. Nombre impair : le dernier a une victoire sans jouer. */
  function rondes(n, nb, duel) {
    const points = new Uint8Array(n), adv = new Int16Array(n * nb).fill(-1), ordre = Array.from({ length: n }, (_, i) => i);
    for (let r = 0; r < nb; r++) {
      melanger(ordre);
      const groupes = Array.from({ length: 3 * r + 1 }, () => []);
      for (const i of ordre) groupes[points[i]].push(i);
      const file = groupes.reverse().flat();
      const deja = (a, b) => { for (let k = 0; k < r; k++) if (adv[a * nb + k] === b) return true; return false; };
      for (let k = 0; k + 1 < n; k += 2) {
        const a = file[k];
        for (let m = k + 1; m < Math.min(n, k + 8); m++) if (!deja(a, file[m])) { const x = file[m]; file[m] = file[k + 1]; file[k + 1] = x; break; }
        const b = file[k + 1], g = duel(a, b, r);
        adv[a * nb + r] = b; adv[b * nb + r] = a;
        points[a] += g; points[b] += g === 3 ? 0 : g === 0 ? 3 : 1;
      }
      if (n % 2) points[file[n - 1]] += 3;
    }
    return { n, nb, points, adv };
  }

  // Force des adversaires rencontrés : le premier départage habituel, avec un plancher d'un tiers par adversaire
  function force({ nb, points, adv }, i) {
    let s = 0, c = 0;
    for (let r = 0; r < nb; r++) { const o = adv[i * nb + r]; if (o >= 0) { s += Math.max(1 / 3, points[o] / (3 * nb)); c++; } }
    return c ? s / c : 0;
  }
  function rang(t, i) {
    const p = t.points[i]; let devant = 0, f = null;
    for (let j = 0; j < t.n; j++) {
      if (j === i || t.points[j] < p) continue;
      if (t.points[j] > p) devant++; else { f ??= force(t, i); if (force(t, j) > f) devant++; }
    }
    return devant + 1;
  }
  function tete(t, k) {
    const f = new Map(), v = i => f.get(i) ?? (f.set(i, force(t, i)), f.get(i));
    return Array.from({ length: t.n }, (_, i) => i).sort((a, b) => t.points[b] - t.points[a] || v(b) - v(a)).slice(0, k);
  }
  return { rondes, rang, tete, melanger };
})();
if (typeof module !== 'undefined') module.exports = Simulation;
