// Mode hors ligne : le navigateur garde une copie du site et la sert quand le réseau ne répond pas.
// Modèle : site.py y écrit la version et la liste des fichiers (marqueurs ci-dessous), puis docs/sw.js. Modifier cette version-ci.
// Les images des cartes (serveur de Ravensburger) ne sont pas gardées : trop lourdes, et pas à nous.
const CACHE = 'lorcana-25223c734b';
const FICHIERS = [
 "./",
 "404.html",
 "a-propos.html",
 "a-revoir.html",
 "actus.html",
 "ambre-acier-michaelw788.html",
 "ambre-acier-quigley.html",
 "ambre-amethyste-doutor.html",
 "ambre-amethyste-jsho.html",
 "ambre-amethyste-zubrin.html",
 "amethyste-acier-lovetrain.html",
 "amethyste-acier-moxjeremy.html",
 "antiseche.html",
 "apprendre.html",
 "arbitre.html",
 "boutiques.html",
 "budget.html",
 "carnet.html",
 "cartes.html",
 "chapitre-1.html",
 "chapitre-10.html",
 "chapitre-11.html",
 "chapitre-12.html",
 "chapitre-13.html",
 "chapitre-14.html",
 "chapitre-2.html",
 "chapitre-3.html",
 "chapitre-4.html",
 "chapitre-5.html",
 "chapitre-6.html",
 "chapitre-7.html",
 "chapitre-8.html",
 "chapitre-9.html",
 "chroniques.html",
 "circle-casemind.html",
 "circle-frank.html",
 "circle-haymak3r.html",
 "collection.html",
 "comparer.html",
 "competition.html",
 "compteur.html",
 "deck-demarrage.html",
 "decks.html",
 "detectives-doug.html",
 "detectives-scott.html",
 "duel-circle-amber-steel.html",
 "duel-circle-green-steel.html",
 "duel-circle-princesses.html",
 "duel-circle-purple-steel.html",
 "duel-circle-retro.html",
 "duel-circle-yurple.html",
 "duel-detectives-amber-steel.html",
 "duel-detectives-circle.html",
 "duel-detectives-green-steel.html",
 "duel-detectives-princesses.html",
 "duel-detectives-purple-steel.html",
 "duel-detectives-retro.html",
 "duel-detectives-yurple.html",
 "duel-green-steel-amber-steel.html",
 "duel-green-steel-princesses.html",
 "duel-green-steel-purple-steel.html",
 "duel-green-steel-retro.html",
 "duel-green-steel-yurple.html",
 "duel-leviathan-amber-steel.html",
 "duel-leviathan-circle.html",
 "duel-leviathan-detectives.html",
 "duel-leviathan-green-steel.html",
 "duel-leviathan-princesses.html",
 "duel-leviathan-purple-steel.html",
 "duel-leviathan-retro.html",
 "duel-leviathan-yurple.html",
 "duel-princesses-amber-steel.html",
 "duel-purple-steel-amber-steel.html",
 "duel-purple-steel-princesses.html",
 "duel-purple-steel-retro.html",
 "duel-purple-steel-yurple.html",
 "duel-retro-amber-steel.html",
 "duel-retro-princesses.html",
 "duel-yurple-amber-steel.html",
 "duel-yurple-princesses.html",
 "duel-yurple-retro.html",
 "duels.html",
 "ecole-construire.html",
 "ecole-course.html",
 "ecole-echanges.html",
 "ecole-encrer.html",
 "ecole-menaces.html",
 "ecole-mulligan.html",
 "ecole-tempo.html",
 "ecole-tournoi.html",
 "ecole.html",
 "encyclopedie.html",
 "evasif-ajarete.html",
 "evasif-anatidae.html",
 "fuites.html",
 "guide-ambre-acier.html",
 "guide-ambre-amethyste.html",
 "guide-amethyste-acier.html",
 "guide-circle.html",
 "guide-detectives.html",
 "guide-evasif.html",
 "guide-princesses.html",
 "guide-retro.html",
 "guide.html",
 "illumineurs.html",
 "index.html",
 "jeu.html",
 "leviathan-sky.html",
 "leviathan-standard.html",
 "leviathan-tampa.html",
 "lieux.html",
 "mal-imprimees.html",
 "matchups.html",
 "mentions.html",
 "meta.html",
 "mini-tournoi.html",
 "mon-tournoi.html",
 "mot-alter.html",
 "mot-hors-d-atteinte.html",
 "mot-insaisissable.html",
 "mot-rempart.html",
 "mot-soutien.html",
 "mulligan.html",
 "nouvelles.html",
 "pioche.html",
 "podcast.html",
 "princesses-nguyen.html",
 "princesses-pidgeypotpie.html",
 "puzzles.html",
 "quel-deck.html",
 "quiz.html",
 "regles.html",
 "replays.html",
 "ressources.html",
 "retro-blazinazn.html",
 "retro-jordenjorden.html",
 "se-preparer.html",
 "sources.html",
 "strips.html",
 "tendances.html",
 "testeur.html",
 "tier-list.html",
 "tournois.html",
 "tresors.html",
 "style.css?v=91ba412c",
 "site.js?v=f88bd90c",
 "magie.js?v=9b557afb",
 "chroniques.js?v=d36c1933",
 "jeu.js?v=b6dc7835",
 "quiz.js?v=ed57574f",
 "cartes.js?v=640c7065",
 "pioche.js?v=580bd0ff",
 "guide.js?v=d5721be2",
 "tournois.js?v=6722ac67",
 "tirage.js?v=5733e4b4",
 "compteur.js?v=0a4c0325",
 "testeur.js?v=425ab949",
 "collection.js?v=3d3f5500",
 "encyclopedie.js?v=4377bcb4",
 "comparer.js?v=b3405b62",
 "essai.js?v=7fa64cf1",
 "replays.js?v=b0c79677",
 "nouvelles.js?v=63c625fa",
 "meta.js?v=e6b5f3a6",
 "podcast.js?v=bbe28861",
 "antiseche.js?v=ea066865",
 "mulligan.js?v=2980020b",
 "suggestions.js?v=d9539236",
 "recherche.js?v=e6540a4d",
 "puzzles.js?v=90690c71",
 "accueil.js?v=6ccaa5af",
 "boutiques.js?v=be38926c",
 "strips.js?v=db69188d",
 "arbitre.js?v=83944810",
 "simulation.js?v=eb72f677",
 "quel-deck.js?v=188bada8",
 "mon-tournoi.js?v=2ca13453",
 "carnet.js?v=87addf5f",
 "suisse.js?v=65e5cb35",
 "mini-tournoi.js?v=7e97be24",
 "se-preparer.js?v=953c7419",
 "sons.js?v=2de45a93",
 "a-revoir.js?v=cbe15bc9",
 "tendances.js?v=78bc3402",
 "nuance.js?v=317bade7",
 "cartes.json?v=bdf1280b",
 "jouees.json?v=e754e54e",
 "manjari-bold.woff2",
 "manifest.webmanifest",
 "paysage.svg",
 "icone-192.png",
 "icone-512.png",
 "embleme-detectives.svg",
 "embleme-leviathan.svg",
 "embleme-circle.svg",
 "embleme-green-steel.svg",
 "embleme-purple-steel.svg",
 "embleme-yurple.svg",
 "embleme-retro.svg",
 "embleme-princesses.svg",
 "embleme-amber-steel.svg"
];
const ATTENTE = 4000;   // au-delà, une page est servie depuis la copie (réseau de salle de tournoi)

self.addEventListener('install', ev => {
  // cache: 'reload' : lire le serveur, pas le cache HTTP du navigateur, qui peut garder une page de la version d'avant
  ev.waitUntil(caches.open(CACHE).then(c => c.addAll(FICHIERS.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

// Nouvelle version du site : on jette les copies des versions précédentes
self.addEventListener('activate', ev => {
  ev.waitUntil(caches.keys()
    .then(cles => Promise.all(cles.filter(k => k.startsWith('lorcana-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

const garder = (req, r) => {
  if (r.ok) { const copie = r.clone(); caches.open(CACHE).then(c => c.put(req, copie)); }
  return r;
};
// Une page se garde une seule fois, sans « ?a=…&b=… » : comparer.html?a=x&b=y ne crée pas une copie par paire
const sansQuestion = req => { const u = new URL(req.url); u.search = ''; return u.href; };
const copie = req => caches.match(req, { ignoreSearch: true });

self.addEventListener('fetch', ev => {
  const req = ev.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  // Podcast et vidéos : le lecteur demande le MP3 ou le MP4 par morceaux (réponses 206, qu'un cache ne garde pas) ; le navigateur s'en charge seul
  // Calendriers .ics : toujours lus sur le réseau, une vieille copie donnerait de fausses dates
  if (/\/(podcast(\/|\.xml)|videos\/)|\.ics$/.test(new URL(req.url).pathname)) return;
  if (req.mode === 'navigate') {
    // Pages : le réseau d'abord, pour voir la dernière version ; la copie s'il est lent ou absent
    ev.respondWith(new Promise(servir => {
      const secours = () => copie(req).then(r => r && servir(r));
      const delai = setTimeout(secours, ATTENTE);
      // no-cache : demander au serveur si la page a changé (réponse 304 légère), plutôt qu'une copie du cache HTTP
      fetch(new Request(req.url, { cache: 'no-cache', credentials: 'same-origin' })).then(r => { clearTimeout(delai); servir(garder(sansQuestion(req), r)); })
        .catch(() => { clearTimeout(delai); copie(req).then(r => servir(r || Response.error())); });
    }));
    return;
  }
  // Styles, scripts, cartes.json : l'adresse porte ?v=… et change avec le contenu, la copie exacte suffit
  ev.respondWith(caches.match(req).then(r => r || fetch(req).then(x => garder(req, x)).catch(() => copie(req).then(c => c || Response.error()))));
});
