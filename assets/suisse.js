// Moteur d'un petit tournoi : appariements suisses, classement, tableau final. Sans page : testable avec node. Copié de assets/ vers docs/ par site.py.
// joueur : { id, nom, deck, parti (nombre de rondes jouées avant l'abandon, ou null) } ; ronde : [{ a, b (null = sans adversaire), s: [2, 1] ou null }]
const Suisse = (() => {
  const melanger = t => { for (let i = t.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [t[i], t[j]] = [t[j], t[i]]; } return t; };
  // Barème conseillé du site (se-preparer.html#rondes) pour 9 joueurs et plus
  const conseil = n => n <= 4 ? { rondes: Math.max(1, n - 1), top: 0 } : n <= 8 ? { rondes: 3, top: 0 } : n <= 16 ? { rondes: 4, top: 4 } : n <= 32 ? { rondes: 5, top: 8 } : { rondes: 6, top: 8 };

  /* Classement : points (3, 1, 0), puis force des adversaires (moyenne de leur part de points, un tiers au moins chacun),
     puis part de parties gagnées. Une ronde sans adversaire donne 3 points et ne compte dans aucun départage. */
  function classement(joueurs, rondes) {
    const f = new Map(joueurs.map(j => [j.id, { j, points: 0, v: 0, d: 0, n: 0, matchs: 0, acquis: 0, pg: 0, parties: 0, adv: [], exempt: 0 }]));
    for (const r of rondes) for (const t of r) {
      if (!t.s) continue;
      const a = f.get(t.a);
      if (t.b === null) { a.points += 3; a.v++; a.exempt++; continue; }
      const b = f.get(t.b), [x, y] = t.s, total = x + y;
      for (const [m, o, pour, contre] of [[a, t.b, x, y], [b, t.a, y, x]]) {
        const gain = pour > contre ? 3 : pour === contre ? 1 : 0;
        m.points += gain; m.acquis += gain; m.matchs++; m.pg += pour; m.parties += total; m.adv.push(o);
        if (gain === 3) m.v++; else if (gain) m.n++; else m.d++;
      }
    }
    const part = m => Math.max(1 / 3, m.matchs ? m.acquis / (3 * m.matchs) : 0);
    for (const m of f.values()) {
      m.force = m.adv.length ? m.adv.reduce((s, o) => s + part(f.get(o)), 0) / m.adv.length : 0;
      m.gagnees = m.parties ? m.pg / m.parties : 0;
    }
    const l = [...f.values()].sort((x, y) => y.points - x.points || y.force - x.force || y.gagnees - x.gagnees || x.j.id - y.j.id);
    l.forEach((m, i) => { const p = l[i - 1]; m.rang = p && p.points === m.points && Math.abs(p.force - m.force) < 1e-9 && Math.abs(p.gagnees - m.gagnees) < 1e-9 ? p.rang : i + 1; });
    return l;
  }

  /* Ronde suivante : du haut du classement vers le bas, au hasard à égalité de points, jamais deux fois le même adversaire.
     Si c'est impossible (peu de joueurs, beaucoup de rondes), le moins de matchs déjà joués possible. */
  function apparier(joueurs, rondes) {
    const points = new Map(classement(joueurs, rondes).map(m => [m.j.id, m])), vus = new Set();
    for (const t of rondes.flat()) if (t.b !== null) { vus.add(`${t.a}-${t.b}`); vus.add(`${t.b}-${t.a}`); }
    let file = melanger(joueurs.filter(j => j.parti === null).map(j => j.id)).sort((a, b) => points.get(b).points - points.get(a).points);
    let exempt = null;
    if (file.length % 2) {                                      // sans adversaire : le moins bien classé qui ne l'a pas encore été
      const moins = Math.min(...file.map(i => points.get(i).exempt));
      exempt = file.findLast?.(i => points.get(i).exempt === moins) ?? [...file].reverse().find(i => points.get(i).exempt === moins);
      file = file.filter(i => i !== exempt);
    }
    let essais = 0;
    const chercher = (reste, revanches) => {                    // retour en arrière, en gardant l'adversaire le plus proche au score
      if (!reste.length) return [];
      if (++essais > 20000) return null;
      const [a, ...autres] = reste;
      for (const [k, b] of autres.entries()) {
        const deja = vus.has(`${a}-${b}`);
        if (deja && !revanches) continue;
        const suite = chercher(autres.filter((_, i) => i !== k), revanches - deja);
        if (suite) return [{ a, b, s: null }, ...suite];
      }
      return null;
    };
    let tables = null;
    for (let r = 0; !tables && r <= file.length / 2; r++) { essais = 0; tables = chercher(file, r); }
    if (exempt !== null) tables.push({ a: exempt, b: null, s: [2, 0] });
    return tables;
  }

  // Tableau final : 1er contre dernier, de sorte que 1 et 2 ne se croisent qu'en finale. ids dans l'ordre du classement (2, 4 ou 8).
  function tableau(ids) {
    let ordre = [0];
    while (ordre.length < ids.length) { const n = ordre.length * 2; ordre = ordre.flatMap(i => [i, n - 1 - i]); }
    return Array.from({ length: ids.length / 2 }, (_, k) => ({ a: ids[ordre[2 * k]], b: ids[ordre[2 * k + 1]], s: null }));
  }
  const vainqueur = t => t.s && t.s[0] !== t.s[1] ? (t.s[0] > t.s[1] ? t.a : t.b) : null;
  const tourSuivant = tour => Array.from({ length: tour.length / 2 }, (_, k) => ({ a: vainqueur(tour[2 * k]), b: vainqueur(tour[2 * k + 1]), s: null }));
  return { conseil, classement, apparier, tableau, vainqueur, tourSuivant };
})();
if (typeof module !== 'undefined') module.exports = Suisse;
