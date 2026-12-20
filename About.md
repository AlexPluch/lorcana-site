# lorcana-site

**But :** mini-site statique sur Disney Lorcana, sur le modèle de `mlp-tcg` mais avec plus de données : decks, recherche de cartes, préparation de tournoi.

## État
- **2026-12-17 :** première version.
  - `donnees.py` : LorcanaJSON (FR + EN) et prix Cardmarket regroupés dans `docs/cartes.json` (2 784 cartes, 3 463 impressions, 2,5 Mo, environ 0,6 Mo compressé).
  - `site.py` : accueil, 2 pages de deck (liste standard et liste de SKY, Worlds 2026), page de recherche.
  - Vérifié dans le navigateur : ordinateur et mobile, thèmes clair et sombre, filtres, fenêtre de carte.
- **2026-12-17 (étape 3) :** pages `comparer.html`, `pioche.html` et `matchups.html`.
  - Probabilités : calcul exact (mulligan compris), vérifié contre 400 000 parties simulées sur 6 cas (écart inférieur à 0,1 point). Repère : Olaf + Retro au tour 5, 54,9 % en premier et 58,1 % en second, sans effet de pioche.
  - 11 matchups. Verdicts à relire par Alexandre : seuls Détectives, Chansons aggro et Émeraude/Acier reposent sur des parties complètes.

- **2026-12-17 (étape 4) :** `journal.py` (saisie au terminal) et page `journal.html` : winrates par adversaire, ordre de jeu et liste, historique. Mon bilan s'affiche aussi dans `matchups.html`. Testé avec 8 faux matchs sur une copie ; le vrai journal est vide.

- **2026-12-17 (page « Jouer le deck ») :** `guide.html`, préparée par une autre session (`lorcana-rubis-emeraude/output/guide-public/`) et intégrée ici. Vérifiés : règles citées contre le texte des cartes, bilans des Worlds contre les notes, calcul du combo, affichage clair et sombre. Texte à relire par Alexandre.

- **2026-12-17 (étape 5) :** publié sur https://alexpluch.github.io/lorcana-site/ (GitHub Pages, branche `main`, dossier `docs/`), dépôt public `AlexPluch/lorcana-site`.

- **2026-12-17 (lot 1, base générale) :** menu Cartes / Règles / Ressources / Decks, et sous-menu par deck. Nouvelles pages `regles.html`, `ressources.html`, `decks.html`. Filtre par mot-clé. Fiches de cartes avec errata, questions de règles et bannissements.

- **2026-12-17 (lot 2, tournois) :** `tournois.html` (calendrier, score à viser en rondes suisses, fin de ronde) et `compteur.html` (Lore, parties gagnées, minuteur).

- **2026-12-17 (actualités et région) :** `actus.html` (actualités, vidéos et guides gratuits tirés de la newsletter « Lorcana de la semaine », chiffres du méta) et tournois de la région dans `tournois.html` (`tournois.py` → `assets/region.json`).

- **2026-12-18 (design, compteur, lot 3) :** nouveau design (une encre par rubrique, cartes en éventail, titres en Manjari), compteur graphique, `testeur.html` (légalité Core et Infinity, courbe, prix, chances de pioche de n'importe quelle liste) et `collection.html` (quantité par version, avancement par chapitre, export et import CSV).
  - Vérifié dans le navigateur : ordinateur et téléphone, clair et sombre, contrastes de toutes les pages, export puis import. Pioche comparée à 400 000 tirages sur 5 cas (écart inférieur à 0,2 point).
  - Non testé : vrai téléphone (plein écran, vibration, veille de l'écran), import d'un vrai fichier Dreamborn.

- **2026-12-18 (lot 4, idées de l'application officielle Companion) :** reflet brillant sur les cartes, « Construire un deck » depuis la recherche, promos par code et liste de souhaits dans la collection, page `apprendre.html`, compteur à 2, 3 ou 4 joueurs avec noms.
  - Vérifié dans le navigateur : 17 pages à 1280, 820 et 375 px, en clair et en sombre (contrastes, débordements), liens internes, export puis import avec souhaits, ancien état du compteur relu.
  - Non testé : vrai téléphone (reflet au doigt et à l'inclinaison, compteur à 4).

- **2026-12-18 (retours après le lot 4) :** reflet brillant refait, car il était invisible (masque très sombre multiplié par des couleurs sombres) ; il se promène seul à l'ouverture. Compteur : deux encres par joueur. Compteur à 4 jugé lisible sur téléphone par Alexandre.

- **2026-12-18 (rareté et tirage au sort) :** filtre et tris par rareté dans la recherche ; tirage du premier joueur au doigt (idée de l'application Chwazi) ou par roulette (`assets/tirage.js`). Prix corrigés pour les versions qui n'existent qu'en brillant (238 concernées). Non testé avec plusieurs vrais doigts.

- **2026-12-19 (hors ligne, méta, âge des données) :** le site marche sans réseau et s'installe sur l'écran d'accueil (`manifest.webmanifest`, `sw.js` complété par `site.py` depuis `assets/sw.js`, icônes `assets/icones/`). Colonne « Méta » dans les matchups (paires d'encres du DLC de Tampa, `matchups.json` → `meta`). Dates de relevé suivies de « il y a N jours », signalées au-delà d'un seuil (10 jours pour prix, actualités et méta Duels.ink, 30 pour tournois et matchups).
  - Vérifié dans le navigateur : 33 fichiers gardés, compteur et recherche (2 784 cartes) servis serveur coupé, ancienne copie jetée à la nouvelle version, contraste du signal « dépassé » (11,7 en clair, 12,3 en sombre), tableau des matchups à 375 px.
  - Non testé : installation sur un vrai téléphone, salle sans réseau.
  - Decklists Rubis/Émeraude de Tampa : pas encore publiées le 19/12 (jour 1 en cours) ; meilleur Rubis/Émeraude 14ᵉ (Clement Fusade, 7-1).

- **2026-12-19 après-midi (mission en autonomie) :** neuf commits, poussés le soir même avec l'accord d'Alexandre.
  - **Magie de l'encre** (`assets/magie.js`) : poussière de Glimmers dans le bandeau, traînée d'étincelles, gerbes au clic et à la victoire au compteur, transitions entre pages, titre d'accueil illuminé. Interrupteur « Magie » dans l'en-tête. Mesuré dans Chrome : 60 images par seconde, environ 0,7 % du processeur.
  - **`chroniques.html`** (Règles → Histoire de Lorcana) : lexique du royaume, six encres, chronologie des 15 chapitres et de Cosmic Quest, avec les Enchantées les plus chères de chaque chapitre. Prochain chapitre (Entrez en Encresombre, 12/02/2027) sur l'accueil.
  - **`meta.html`** (Decks → Méta du chapitre) : palmarès de la saison, 9 archétypes, qui bat qui, leçons. Repris des synthèses Obsidian de vidéos (`YouTube/Lorcana set 14/_Synthèse…`), chaque fiche cite ses vidéos.
  - **`jeu.html`** (Cartes → Carte mystère) : retrouver une carte d'après son illustration et six indices ; carte du jour identique pour tous.
  - **`404.html`** « Emportée par l'encre », et **`verifier.py`** (lecture seule) : âge des relevés, chapitres sans histoire, liens morts.
  - Vérifié : 21 pages sans lien interne cassé ni débordement à 390 px, aucune erreur de console, jeu gagné et perdu, chronologie et fenêtre de carte, 53 liens externes.
  - Non testé : vrai téléphone, transitions entre pages dans Safari et Firefox (seul Chrome les fait pour l'instant ; ailleurs, la page change sans effet).
- **2026-12-19 soir (relecture et propositions) :** commits locaux sur `main`, non poussés, et une branche d'essai.
  - Relecture : lexique sans doublon anglais (« Glimmer Glimmer »), une phrase corrigée dans le méta.
  - **`tresors.html`** (Cartes → Trésors) : les 24 cartes les plus chères pour les collectionneurs (meilleure version), les 16 cartes Core les plus chères même dans leur version la moins chère.
  - **Fenêtre de carte** : toutes les cartes du même personnage en vignettes, et « Copier le lien de la carte » (`cartes.html?carte=<clé>`).
  - **`quiz.html`** (Règles → Quiz des mots-clés) : dix définitions, quatre réponses, explication et lien vers la règle ; le nom du mot-clé est masqué dans sa définition.
  - **Aperçu des liens partagés** : `og:url`, `og:image` (icône), langue.
  - **Branche `refonte-illuminarium`** (fusionnée dans main et publiée le 20/12, commit 371a28a) : thème « Grand Illuminarium », parchemin le jour, nuit étoilée le soir, bandeaux étoilés, titres ivoire et or, tuiles à cadre doré, filets dorés. Seul `assets/style.css` change. Captures avant/après : `prive/captures/`.
- **2026-12-20 (Tampa) :** 12 listes Rubis/Émeraude du Main Event lues sur Lorcanahunter (InkDecks bloque les lectures enchaînées par Cloudflare : ne pas insister). 77 decks R/É (5,5 %), meilleur 11ᵉ (KaiKami, 12-3-0). Tendances : Lapin Blanc et *Though I Have to Say Goodbye* entrent, Piercing Attack, Lyle et les cartes à un exemplaire sortent. Troisième deck ajouté : `deck-leviathan-tampa.json` (liste hybride de Xenulous et vVonderland, 11-4-0) ; `meta.json` mis à jour. La page Comparer reste standard contre SKY.
- **2026-12-20 (soir, finitions) :** traînée du curseur refaite (`magie.js`) : un ruban d'encre lissé (courbes de milieu à milieu, 420 ms, trois épaisseurs) au lieu d'étincelles éparses, brun sur le bandeau ambre ; paillettes réduites à une toutes les 90 ms. Parcours relu sur téléphone et en sombre : filet doré retiré des panneaux du compteur, palmarès du méta en fiches empilées sous 600 px, tableau des matchups sans défilement sous 400 px, parts finales de Tampa (1 388 decks) dans `matchups.json`. Notes YouTube : 25 vidéos sur 235 de « Lorcana set 14 » sont citées ; restent 10 vidéos sur le scellé, 34 générales et les 29 notes gelées de « Lorcana ».
- **2026-12-20 (guide Detectives) :** deuxième deck du site, dossier « Detectives » : `guide-detectives.html` (moteur de pioche, main de départ, rampe Pluto ou Grand-Mère Feuillage, bannir avec le Soutien, lignes de jeu, matchups, Tampa), listes de Doug Rice (1er après les rondes suisses de Tampa, 61 cartes) et de Scott (5e). Sources : vidéos publiques de tes notes YouTube (Kurt Spice dans Alter Academy 74, KoBaC, Inkkery, HarlanSweete, Knight in Training, Dragonjonz) et listes lorcanahunter. Bandeau Saphir propre aux pages Detectives (`RUBRIQUES` par page). Tableaux en fiches sur téléphone (classe `fiches`).
- **2026-12-20 (critique impeccable et corrections) :** critique de design (deux évaluations indépendantes : revue Nielsen et détecteur) : 25/40, aucun problème bloquant, rapport dans `.impeccable/critique/`. Corrigé ensuite, à ta demande (le jour de tournoi d'abord, site pour tous les joueurs, les deux P1, magie partout mais hors du texte) :
  - **Un nom par deck** entre Méta et Matchups : champ `archetype` dans `matchups.json` (identifiant de `meta.json`), noms alignés (« Circle of Life, version… », « Rétro vert-violet », « Detectives » sans accent partout). La page Méta renvoie vers les fiches de matchup (ou « pas encore de fiche ») ; chaque fiche renvoie vers le méta et vers le tableau.
  - **Verdicts codés** : pastille signe + mot (`++`, `+`, `=`, `±`, `?`, `−`, `−−`), jamais la couleur seule ; tableau trié par part du méta.
  - **Lexique repliable** « Les mots des tournois » (Core, DLC, top cut, bilan, mulligan, meuler…) sur Méta et Matchups : `LEXIQUE` dans `site.py`.
  - **Recherche de cartes** : texte et encres visibles, le reste sous « Plus de filtres (n actifs) », ouvert sur grand écran ou si un filtre sert déjà. Sur téléphone, la première carte est à 693 px au lieu d'environ 1 100.
  - **Finitions** : lien « Aller au contenu », lignes limitées à 65ch, `text-wrap: pretty`, intertitres décollés, bloc de chiffres des decks avec une marge, définition du quiz encadrée, particules du bandeau presque effacées sur le titre, la phrase et le sous-menu (`textes` dans `feu()` de `magie.js`).
  - Gardés volontairement : le titre ivoire et or en dégradé (identité de la refonte), le violet des tuiles Améthyste (couleur d'encre).
  - Reste de la critique, non traité : accueil en trois zones avec un chemin « Je débute » (P2), sous-menu sur une ligne défilante et barre d'ancres collante sur téléphone, raccourcis clavier.
- **2026-12-20 (deuxième critique et guide Circle of Life) :** nouvelle critique impeccable : **26/40** (25 avant), détecteur sans vrai défaut (dégradé du titre gardé, le reste en faux positifs). Restent : l'accueil ne sert pas le jour de tournoi (P1), le bandeau repousse le contenu sur téléphone (P1), sous-menus différents d'un deck à l'autre (P2), colonne « Méta » des matchups lue comme la part de l'archétype alors que c'est celle de la paire d'encres (P2), pas de raccourci clavier (P3). Troisième dossier de deck, « Circle of Life » : `guide-circle.html` (chanteurs et À l'unisson, balayage Malin, méchant, vilain puis Prince Philippe par L'histoire de la vie, main de départ, ordre du tour, huit matchups, Tampa), listes de Casemind (2e, 12-1-2) et de Haymak3r (7e, version Aurore). Sources : Quest For Two (vainqueur de Bangkok, parties 1 et 2), Prashaun, Dan Arnold ; 7 listes Circle of Life du top 63 de Tampa sur lorcanahunter. Règles vérifiées sur le texte français des cartes. La page Méta renvoie vers les guides Circle of Life et Detectives (champ `lien`), le guide Detectives vers celui de Circle of Life. Tableaux de matchups des guides limités à 62rem (lignes trop longues sur grand écran).
- **2026-12-20 (guide Émeraude/Acier évasif) :** `guide-evasif.html` (moteur Elinor et Mushu, courbe 1-2-3-4, main de départ, plan de partie, 8 matchups, tableau de Tampa) et deux listes de Tampa (`evasif-anatidae`, 3e ; `evasif-ajarete`, 9e). Sources : vidéos publiques de lorcanatheo, HarlanSweete, Inkkery et Dragonjonz (notes Obsidian), listes relevées sur lorcanahunter avec une pause entre les pages ; règles vérifiées sur le texte français des cartes. Rien du guide Metafy d'Anatidae cité par lorcanatheo. Lien depuis le méta (`lien` de `green-steel`) et depuis les guides Detectives et Circle of Life.
- **2026-12-20 (contrôles de design-taste-frontend) :** lancés en lecture seule (`perf.mjs`, `consistency.mjs`). Trois retouches retenues : éventails de decks chargés en différé (21 images de moins à l'ouverture de l'accueil), images des tuiles du premier écran chargées tout de suite, repère discret sur le contenu après « Aller au contenu » au clavier, dernier deck d'une grille impaire sur toute la ligne. Images « trop grandes » : la taille `mini` de Ravensburger (367 px) est déjà la plus petite.
- **2026-12-20 (troisième critique : 29/40, puis la passe complète) :** critique en double évaluation (25 → 26 → 29). Tes choix : compteur d'abord, magie seulement à la victoire, les cinq problèmes.
  - **Compteur** : « Annuler » dit ce qu'il défait (« Annuler +1 Adversaire », « Annuler la remise à 0 »), avec une flèche dessinée ; l'annonce de remise à 0 s'affiche dans la barre du milieu, à côté de lui ; boîte « Nouvelle ronde » au style du site au lieu de `confirm()` ; le panneau « Toi » tient dans l'écran du téléphone ; feuille de score sur toute la largeur. Magie : plus de poussière ni de gerbe au clic sur cette page (`sobre` dans `magie.js`), seulement la gerbe de victoire.
  - **Accueil sur téléphone** : éventail réduit, tuiles « Decks et matchups » et « Compteur » côte à côte : tout le chemin « Jour de tournoi » est visible sans défiler. Tuile Decks illustrée. Le chapeau explique « Illumineurs ».
  - **Actualités** : édition du 20/12 (Tampa joué, chiffres de Lorcanahunter, sans vainqueur puisque je ne l'ai pas relevé) ; une édition sans vidéos ni guides n'affiche plus de rubrique vide.
  - **Fiche de carte** : « Dans mon deck : − 0 + », puis par version « J'en ai − 0 + » et « ♡ Je la cherche ».
  - **Matchups** : colonne « Part du méta, par paire », chiffre répété sur chaque ligne et marqué « même paire » (plus de cellule fusionnée).
  - **Encyclopédie dans les guides** : `[[terme]]` ou `[[terme|forme]]` dans `guide-*-corps.html` devient un lien pointillé vers la définition, définition au survol ; `site.py` s'arrête si le terme manque. 71 termes reliés (première fois par section). Les mots-clés ont pour ancre leur nom seul (`#t-alter`). Recherche sans résultat : lien vers la recherche de cartes, familles masquées. « Lore » renvoie aux règles.
  - **Finitions** : le sous-menu sur téléphone se cale sur le début d'un lien (plus de lien coupé), l'aperçu au survol passe du côté où il y a le plus de place, la page Decks a des liens de saut.
  - Vérifié : 27 pages en 375 px sans débordement ni lien cassé, détecteur propre (hors faux positifs connus), `verifier.py`. « Améthyste (amethyste) » relevé par la critique est un artefact de l'outil d'inspection : le nom accessible est « Améthyste ».
- **2026-12-20 (suite de la critique et trois ajouts) :** à ta demande (« go pour la suite », en autonomie) :
  - **Accueil en trois chemins** au lieu de douze tuiles égales : « Jour de tournoi » (Decks et matchups, Compteur, puis méta, calendrier, pioche), « Je débute » (Apprendre, règles, encyclopédie, quiz, histoire), « Les cartes » (recherche, collection, trésors, carte mystère, testeur). Le tournoi est plus large et passe en premier sur téléphone.
  - **Téléphone** : sous 600 px, bandeau sans carte (sauf l'accueil), sous-menu sur une ligne qui défile et se cale sur la page en cours, barre d'ancres des guides collante. Le contenu de Matchups commence à 328 px au lieu d'environ 450.
  - **Même sous-menu pour chaque deck** : Jouer le deck, Matchups (page ou section du guide), les listes, puis ses outils. La Pioche passe dans « Decks » (outil commun) ; la page Decks a une section « Pour n'importe quel deck ».
  - **Colonne « Paire d'encres »** dans Matchups, cellule fusionnée pour les archétypes de la même paire.
  - **Touche « / »** : chercher depuis n'importe quelle page (signalée sur l'accueil, cachée sur écran tactile).
  - **Encyclopédie** (`encyclopedie.html`, sous Règles) : 88 termes en quatre familles (le jeu, construire un deck, tournois et méta, collection) plus les 15 mots-clés repris de `mots-cles.json`, recherche sans accent pendant la frappe, lien `?q=`. Source unique : `assets/encyclopedie.json` ; les lexiques repliables de Matchups et Méta y prennent leurs définitions (`lexique()`), et `site.py` s'arrête si un terme manque ou est en double.
  - **Compteur** : feuille de score comme sur papier (« +3 → 7 », une colonne par joueur ; les touches d'un même joueur à moins de 4 s comptent ensemble, un « + » puis « − » s'annule), « dernier : +3 » dans chaque camp, y compris en plein écran ; « Annuler » rétablit aussi la feuille. « Remettre la Lore à 0 » affiche un message qui rappelle « Annuler ».
  - **Aperçu de carte au survol de son nom** (souris et focus clavier, `site.js`) sur toutes les pages qui citent des cartes ; rien sur écran tactile, où le toucher ouvre déjà la carte.

## Décisions
- **Refonte graphique sur une branche à part** : c'est un choix de goût, Alexandre compare les captures avant de fusionner. Pour l'adopter : `git merge refonte-illuminarium`, puis `site.py`. Alexandre l'a choisie le 20/12. Rejeté : la fusionner d'office.
- **Trésors : prix « tendance » de Cardmarket, toutes langues**, pas le prix d'une carte française (le fichier de prix ne distingue pas les langues). Les promos d'événement restent dans le classement, avec un avertissement (peu de ventes).
- **Inspirations du marché (Dreamborn, Inkdex)** : reprises les idées de « cartes les plus chères » et de « toutes les versions d'un personnage ». Rejeté pour l'instant : une page statique par carte (2 784 pages ; à revoir si le site s'ouvre au public, voir la feuille de route).

- **Magie : interrupteur dans l'en-tête**, qui suit d'abord le réglage « animations réduites » du système, puis le choix gardé dans le navigateur. Sans lui, Alexandre ne verrait aucun effet (GNOME les réduit sur son PC). Moteur maison en canvas, sans bibliothèque. Les animations d'avant (éventail, compteur) suivent toujours le réglage du système.
- **Histoire : résumés écrits ici** d'après les pages produit officielles (la section « story » du site officiel a disparu : 404). Termes français repris du site officiel (Grand Illuminarium, Illumineur, Lueurs, Terres d'Encres).
- **Méta : synthèses Obsidian d'Alexandre, sans rien sur ses lieux de jeu.** Écartés : le débrief LorcaLyle (tournois d'Aigle et de Berne, trop proches de chez lui) et la vidéo « Free Metafy ». Liens de cartes seulement quand la version est certaine.
- **Carte mystère : seulement l'illustration pendant la partie** (le nom est écrit sur la carte). Rejeté : un serveur pour un classement commun.
- **Pages revalidées par le service worker (`cache: 'no-cache'`)** : sinon une page peut rester vieille de 10 minutes après un push.

- **Hors ligne : pages lues sur le réseau d'abord (copie après 4 s), styles, scripts et `cartes.json` depuis la copie** (leur adresse `?v=…` change avec le contenu). Installation avec `cache: 'reload'`, sinon le cache HTTP du navigateur (10 min sur GitHub Pages) glisse d'anciennes pages. Images des cartes jamais gardées (Ravensburger, trop lourdes). Chaque visiteur télécharge donc `cartes.json` (environ 0,6 Mo compressé) à la première visite. Rejeté : un *service worker* écrit à la main avec la liste des fichiers (oubli assuré à chaque nouvelle page).
- **Icônes PNG de l'appli dessinées depuis le logo** (Chrome sans interface, une fois) : exception dans `.gitignore`, qui exclut tous les `.png` pour les visuels Disney.
- **Part du méta : celle de la paire d'encres en tournoi (InkDecks, relevé à la main)**, pas Duels.ink (parties en ligne) ni par archétype (InkDecks ne le donne pas : les trois matchups Ambre/Émeraude ont la même part). `site.py` s'arrête si une paire des matchups manque.
- **Rareté : la recherche montre la version qui répond au filtre**, avec son prix. Une carte Commune peut donc apparaître en Enchantée. Les promos n'ont pas de rang.
- **Tirage : symboles redessinés à la main en vectoriel, presque identiques aux icônes d'encre du jeu** (demande d'Alexandre), sans reprendre les fichiers officiels. Rien de copié de Chwazi. À revoir si le site est promu au public : les icônes officielles appartiennent à Disney et Ravensburger. Au doigt, le résultat n'est relié à aucun nom : le site ne sait pas à qui est le doigt.
- **Animations réduites respectées** : si le système les désactive (c'est le cas de mon PC, réglage GNOME), la carte ne penche pas et le reflet ne bouge que sous la souris.
- **Compteur : une ou deux encres par joueur**, la troisième choisie remplace la plus ancienne. Une seule reste possible (deck d'une seule encre).
- **Reflet brillant : deux images superposées** (la carte et le masque de Ravensburger) mélangées en CSS. Rejeté : `mask-image` et canvas, car leur serveur refuse les requêtes CORS.
- **Un seul deck en construction**, le même texte que le testeur (`lorcana-testeur`). Rejeté : plusieurs decks enregistrés, tant que le besoin n'existe pas.
- **Promos absentes des données françaises** (C1, C2, D23, CC1…) : ajoutées depuis les données anglaises, marquées « en anglais ». Noms des séries dans `PROMOS` (`site.py`), déduits de Cardmarket ; le sens de CC1 n'est pas connu. `site.py` s'arrête si une nouvelle série apparaît.
- **Companion : idées reprises, rien de copié.** Rejetés : l'habillage (galaxie, cadres dorés), les alertes (il faut un serveur) et le scan de cartes.
- **Design : une encre par rubrique** (`RUBRIQUES` dans `site.py`, couleurs en tête de `style.css`). Rejeté : le gris-bleu d'origine, jugé trop austère.
- **Police Manjari hébergée sur le site** (licence OFL jointe, 15 Ko) : pas d'appel à Google Fonts, donc rien n'est envoyé à un tiers.
- **Compteur inspiré de Lore Tracker** (deux camps colorés, moitié d'écran à toucher, étoiles de parties), dessiné et codé ici. Ajout à nous : l'encre monte avec la Lore. Rejeté : copier leur code ou leurs images.
- **Collection : une quantité par version, clé = identifiant LorcanaJSON.** Le couple chapitre + numéro ne suffit pas : 118 numéros sont partagés, surtout avec des promos. Normales et brillantes ne sont pas distinguées. Promos rangées à part.
- **Collection et listes testées dans le navigateur** (`localStorage`), rien n'est envoyé ; la sauvegarde passe par l'export CSV.
- **Région affichée « Alpes et Suisse romande », centrée sur Genève** : ne jamais écrire ma commune sur le site public ni dans le dépôt.
- **Tournois : Lorcanahunter, région seulement.** Leur `robots.txt` autorise la lecture des pages ; on ne recopie pas leurs 367 championnats. Leur API demande un compte et une validation, et ne donne pas les tournois à venir.
- **Duels.ink : chiffres relevés à la main, avec source et date.** Leur `robots.txt` interdit les robots et `/api/`. Rejeté : un script de récupération.
- **Newsletter : reprise à la main dans `assets/actus.json`**, sans les tournois « autour de chez toi », les guides achetés ni le détail des posts X.
- **Calendrier : dates recopiées à la main** dans `assets/calendrier.json` depuis la page officielle Lorcana Challenge (relevé du 2026-12-17). Les sorties de chapitres viennent de LorcanaJSON. Les dates passées sont masquées par le navigateur.
- **Score à viser : moyenne sans match nul** (joueurs × C(rondes, défaites) / 2^rondes), barème du règlement du 14/07/2026. Rejeté : simuler les appariements, plus lourd pour une limite qui reste approximative.
- **Compteur : tout reste dans le navigateur** (`localStorage`). Le minuteur se cale sur l'heure de fin, donc il reste juste si le téléphone se met en veille. Pas de sonnerie.
- **Une seule session Claude à la fois sur ce dossier** : le commit `1244e21` a embarqué une partie du lot 2 sans ses nouveaux fichiers.
- **Le site n'est plus centré sur Leviathan Retro** : un deck = un dossier dans `DOSSIERS` (`site.py`). Les adresses des pages existantes n'ont pas changé.
- **Mots-clés : lexique écrit ici**, contrôlé sur les règles complètes 2.3.0 (16/10/2026). Rejeté : les rappels imprimés sur les cartes, qui varient d'une carte à l'autre.
- **Bannissements : LorcanaJSON**, confirmés par l'annonce officielle du 03/11/2026. Le règlement de tournoi de juillet 2026 ne les contient pas encore.
- **Ressources : sites généralistes seulement.** Écartés : équipe, boutique, association, documents Google (privés ou révélant où je joue), Pixelborn (page disparue), Altercana (ne répond pas).
- **Méta : des liens, pas de copie.** InkDecks bloque les scripts et les classements diffèrent d'un site à l'autre.
- **La version qui compte est `assets/guide-corps.html`**, pas la copie de `lorcana-rubis-emeraude`. Le passage sur la boucle Roller Bob y est corrigé : le second Retro part d'un Olaf ou d'un Léviathan en jeu, car Roller Bob (3) ne mène pas au Léviathan (10).
- **Journal saisi au terminal**, dans un fichier JSON : le site est statique, sans serveur pour enregistrer. Rejeté : formulaire dans le navigateur (données coincées dans un seul navigateur).
- **Ordre de jeu noté par partie**, pas par match, et fourchette à 95 % (intervalle de Wilson) à côté de chaque winrate, pour ne pas conclure sur 3 parties.
- **Journal privé** (2026-12-17) : `prive/` est hors de Git, la version publique n'a ni page Journal ni bilan. Rejeté : le publier (les adversaires de tournoi liraient les résultats). Conséquence : il n'est pas sauvegardé par Git.
- **Matchups : sources publiques seulement**, c'est-à-dire les fiches W1 à W7 et les masterclass YouTube S3 et S4 de `lorcana-rubis-emeraude`. Écartés : tout ce qui ne vient que des guides Metafy S1 et S2 (notes sur 5, taux de victoire de Londres, matchup Pocahontas).
- **Probabilités calculées, pas simulées** : résultat immédiat et identique à chaque fois.
- **Générateur Python stdlib + pages statiques**, comme `mlp-tcg`. Rejeté : partir du code de [LorcaHub](https://github.com/XenoX/LorcaHub) (React, Express, PostgreSQL, Redis : il faut un serveur ; licence AGPL qui s'étendrait au site).
- **LorcanaJSON comme source des cartes** : fait pour cet usage, en français, avec l'identifiant Cardmarket. Rejeté : l'API interne de lorcahub.com (pas prévue pour des tiers).
- **Prix : fichier public de Cardmarket**, tendance, version la moins chère. Tous états et langues confondus.
- **Une entrée par carte, pas par impression** : rééditions et versions enchantées sont dans la fenêtre de détail.
- **Recherche dans le navigateur** : un seul fichier chargé une fois, pas de serveur.
- **Listes des Worlds (publiques) plutôt que celle du guide Metafy** : le site est destiné à être public.
- **Projet et dépôt séparés de `lorcana-rubis-emeraude`** : son historique Git contient des notes tirées de guides payants.
- **Images affichées depuis Ravensburger**, pas hébergées. Aucune règle claire trouvée sur les sites de fans : le Community Code (10/05/2023) n'en parle pas.
- **Nom « Lorcana »** (2026-12-17), constante `NOM_SITE` dans `site.py`. Remplace « Encre & Lore », provisoire.
- **Un nom d'archétype, celui du méta** (2026-12-20) : les fiches de matchup portent le nom de `meta.json`, plus la variante (« Circle of Life, version chansons aggro »). Rejeté : deux listes de noms (le joueur ne retrouvait pas la fiche) ; fusionner Méta et Matchups (pages de natures différentes : tous les decks d'un côté, le plan de Leviathan de l'autre).
- **Verdict = signe + mot** (2026-12-20) : la couleur ne fait que souligner. Rejeté : couleur seule (illisible pour un daltonien et en noir et blanc).
- **Titre en dégradé ivoire et or gardé** malgré le détecteur impeccable (2026-12-20) : c'est l'identité de la refonte choisie le même jour.
- **Accueil en trois chemins** (2026-12-20) : tournoi, débuter, cartes. Rejeté : garder les douze tuiles (tout au même poids, les matchups sans entrée) ; un « Mon deck » mémorisé (le site a trois decks et sert aussi aux débutants).
- **Encyclopédie = source unique des définitions** (2026-12-20). Rejeté : garder `LEXIQUE` dans `site.py` à côté (deux définitions du même mot finiraient par diverger).
- **Feuille du compteur : touches groupées par 4 s** (2026-12-20), pour qu'une aventure à 3 Lore s'écrive « +3 » et non trois lignes « +1 ». Rejeté : une ligne par touche (illisible), un bouton « valider » (un geste de plus en pleine partie).
- **Aperçu au survol seulement à la souris** (2026-12-20). Rejeté : appui long sur téléphone (gêne le défilement, le toucher ouvre déjà la carte).
- **Pas de magie pendant la partie au compteur** (2026-12-20, ton choix) : seulement la gerbe de victoire. Rejeté : magie partout hors des boutons (elle distrait sous la pression du minuteur), rien du tout (la victoire mérite son moment).
- **Part du méta répétée sur chaque ligne** (2026-12-20). Rejeté : la cellule fusionnée (ligne qui paraît vide sur téléphone).
- **Termes reliés une fois par section** dans les guides. Rejeté : chaque occurrence (texte criblé de pointillés), une infobulle maison (le `title` natif suffit, le lien mène à la fiche).
- **Pas de refonte selon design-taste-frontend** (2026-12-20) : ce skill vise les sites vitrines (une section par écran, photos d'illustration, jamais de violet ni rien d'incliné). Rejeté : il effacerait l'Améthyste, l'éventail de cartes et l'accueil outil. Ne jamais lancer son `gate.mjs` ici (il bloque chaque fin de travail) ; `consistency.mjs` écrit un dossier `.taste-skill/` dans `docs/` : le sortir avant de commiter.
