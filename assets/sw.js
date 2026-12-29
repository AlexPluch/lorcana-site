// Mode hors ligne : le navigateur garde une copie du site et la sert quand le réseau ne répond pas.
// Modèle : site.py y écrit la version et la liste des fichiers (marqueurs ci-dessous), puis docs/sw.js. Modifier cette version-ci.
// Les images des cartes (serveur de Ravensburger) ne sont pas gardées : trop lourdes, et pas à nous.
const CACHE = 'lorcana-__VERSION__';
const FICHIERS = __FICHIERS__;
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
