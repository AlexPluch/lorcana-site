# Roadmap

## Tâche récurrente : garder le site à jour (chaque semaine, et après chaque grand tournoi)
Le but : l'actualité, le méta, les listes, les replays et le podcast les plus récents possible. Dernier passage : 2026-12-30 (sans les vidéos YouTube, flux en panne) ; dernier passage complet : 2026-12-21. Lancée automatiquement chaque mercredi vers 8 h (tâche planifiée `lorcana-site-relevs-hebdo` de l'appli Claude). Deux temps : les relevés sur `main`, publiés si `controle_publication.py` finit par « PUBLIER: oui » ; tout le reste sur la branche locale `a-valider`, qui attend Alexandre.
1. `python3 -I verifier.py` : liste ce qui a vieilli (seuils par relevé) et les liens morts (dont les rediffusions Twitch expirées).
2. `python3 -I donnees.py` (cartes et prix ; `--forcer` à la sortie d'un chapitre), puis `python3 -I tournois.py` (tournois en boutique, France et Suisse romande) ; chacun d'abord en `--dry-run`.
3. Tournois : résultats et méta des derniers grands tournois sur Lorcanahunter (`event-group`, onglets classement, bracket, méta) → `meta.json` (palmarès, résultats des archétypes, `releve`), part du méta par paire dans `matchups.json` et par archétype dans `meta.json` (`part`, `parts` ; page du tournoi sur Lorcanahunter, « Par archétype »), sections de tournoi des guides, et `tierlist.json` (rangs, raisons, `date`) si un grand tournoi change la hiérarchie. Jamais un résultat non publié.
4. Listes : si une liste du top change un deck du site, l'ajouter (`assets/deck-*.json`, `DECKS`, `DOSSIERS`) ; Lorcanahunter, jamais InkDecks (Cloudflare).
   **Comparaison des listes, chaque semaine** (demande d'Alexandre, 2026-12-29) : `python3 -I comparer_listes.py --dry-run`, puis sans `--dry-run` → `assets/listes.json` (partie « Ce qui change dans les listes » des huit guides, entièrement calculée). Lui résumer les cartes qui bougent d'une semaine à l'autre. Après un grand tournoi : changer `TOURNOIS` dans le script. À préparer sur `a-valider` : hors de la publication automatique.
5. Officiel : actualités et calendrier de disneylorcana.com → nouvelle édition en tête de `actus.json`, dates de `calendrier.json` (champ `verifie`).
6. Duels.ink (à la main dans le navigateur, jamais de script) : `actus.json` → `meta`, puis la matrice « Archétypes » de la dernière semaine finie (`/stats/core-bo3/<dimanche>`) → `assets/duels.json` : ajouter la semaine à chaque duel, enlever la plus ancienne (en garder trois), changer `debut` et `releve`. Sur la même page, section « Archétypes de Decks » → `assets/tendances.json` : ajouter la semaine finie à `semaines` et aux dix decks (garder toutes les semaines du chapitre), changer `releve` ; après un grand tournoi, l'ajouter à `tournois`. Après un grand tournoi : remplacer `tampa` et `tournoi`. `site.py` liste les verdicts « à revoir » : changer le mot dans les deux guides, et la phrase du plan si elle dit l'inverse.
7. Replays : rediffusions de la chaîne Twitch officielle (twitch.tv/disneylorcana/videos) et vidéos de parties récentes (chaînes suivies de `assets/veille-chaines.json`, jamais les playlists d'Alexandre) → `assets/replays.json` (`releve`, archétypes de `meta.json`) ; retirer les liens morts.
   **Chaînes de matchs filmés à passer en revue à chaque fois** (demande d'Alexandre, 2026-12-29) : Bao Plays Lorcana (rondes et finales des DLC et des Worlds), Inkwell Avenue (demi-finales et finales de CCQ et de 3K), The Upside (tournois filmés, joueurs et decks en description), TOBICUTGAMES (Worlds). « manuel » dans `veille-chaines.json`. Un titre « Amber Emerald Aggro » ne suffit pas : confirmer l'archétype par la description ou les cartes citées dans les sous-titres. Écarter parties amicales, scellé, restreams entiers et matchs aux decks inconnus.
8. Podcast : les vidéos des chaînes suivies depuis le dernier épisode (`python3 -I veille_videos.py`, jamais la playlist d'Alexandre ; sous-titres avec `yt-dlp --skip-download --write-auto-subs` dans un dossier temporaire) → un épisode de 7 à 12 minutes en tête de `assets/podcast.json`, puis `python3 -I podcast.py`.
   **Playlists d'Alexandre, chaque semaine** (demande du 2027-01-01) : `python3 -I playlists.py` liste les vidéos qu'il a ajoutées depuis le dernier passage. Juger chacune : utile (compétition, chiffres, conseils de jeu : la traiter avec les guides ou les replays), ou non (prix, ouvertures, fuites, autres jeux). Pour une vidéo utile, sa chaîne doit être suivie : l'ajouter sinon à `assets/veille-chaines.json` (`manuel` si la règle automatique l'écarterait). Lire les vidéos avec `sous_titres.py`. Finir par `python3 -I playlists.py --noter` (`--sauf ID` pour un direct pas encore lisible), et dire dans le compte rendu ce qui est gardé ou écarté. Les playlists complètent les chaînes, elles ne les remplacent pas.
   **Guides, avec les mêmes vidéos** (demande d'Alexandre, 2026-12-30 : l'information vient des chaînes, pas de ses playlists) : repérer dans la veille les vidéos de type « deck » qui parlent d'un deck du site, lire leurs sous-titres, comparer au guide, puis écrire les ajouts utiles sur `a-valider` avec leur source. Rien d'utile : le dire dans le compte rendu.
9. Nouveautés : une entrée par changement visible du public (nouvelle page, guide, liste, résultat de grand tournoi, épisode du podcast) en tête de `assets/nouveautes.json` (date, titre, une phrase, lien vers une page du site). Elles s'affichent sur l'accueil (« Quoi de neuf », pastille « nouveau » depuis la dernière visite) et dans `nouveautes.xml`. Pas d'entrée pour une simple correction.
10. `python3 -I site.py`, `python3 -I verifier.py --hors-ligne`, contrôle dans le navigateur, commit local, puis demander avant de pousser.

## À faire par Alexandre

### Relire
- [x] **Verdicts des matchups**
  - [x] Leviathan, les 4 verdicts changés le 23/12 (chansons aggro, Émeraude/Acier évasif, Reanimator, Améthyste/Acier) : conformes aux parties d'Alexandre (31/12)
  - [x] Les 29 autres verdicts changés le 23/12 (commit `4c1916f`) : tous mesurés, contrôlés avec la relecture des guides (31/12)
  - [x] Le reste des matchups de Leviathan (`assets/matchups.json`) : les 9 validés par Alexandre (31/12), dont trois sans mesure (contrôle Ambre/Rubis, Saphir/Acier, Ligne à haute tension)
  - [x] Les 8 fiches de duel de Leviathan : relues, cinq précisions ajoutées (31/12)
  - [x] Les 28 autres fiches de duel (`duels.html`) : cartes, mains de départ et verdicts contrôlés, 15 précisées (31/12)
- [x] **Guides**, un par un : verdicts, main de départ et plan, « Quoi encrer en premier », « Les erreurs fréquentes » (déduites des guides et du texte des cartes)
  - [x] Leviathan (`assets/guide-corps.html`, texte de « Jouer le deck ») : relu et validé par Alexandre, quatre points corrigés (31/12)
  - [x] Detectives (`assets/guide-detectives-corps.html`) : relu et validé par Alexandre, cinq points corrigés (31/12)
  - [x] Améthyste/Acier (`assets/guide-amethyste-acier-corps.html`) : relu et validé par Alexandre, sept points corrigés (31/12)
  - [x] Ambre/Améthyste (`assets/guide-ambre-amethyste-corps.html`) : relu et validé par Alexandre, six points corrigés (31/12)
  - [x] Rétro vert-violet (`assets/guide-retro-corps.html`) : relu et validé par Alexandre, 8 points corrigés (31/12)
  - [x] Émeraude/Acier évasif (`assets/guide-evasif-corps.html`) : relu et validé par Alexandre, 8 points corrigés, verdicts confrontés aux mesures (31/12)
  - [x] Princesses aggro (`assets/guide-princesses-corps.html`) : relu et validé par Alexandre, 8 points corrigés (31/12)
  - [x] Circle of Life (`assets/guide-circle-corps.html`) : relu et validé par Alexandre, sept points corrigés (31/12)
  - [x] Ambre/Acier aggro (`assets/guide-ambre-acier-corps.html`) : relu et validé par Alexandre, 6 points corrigés (31/12)
- [x] **Textes**
  - [x] Scellé, Coconut et À venir : règles, textes et annonces contrôlés, 7 corrections (31/12)
  - [x] `chroniques.json` et `meta.json` : données et pages officielles contrôlées, 10 corrections (31/12)
  - [x] Les 8 leçons de l'École de stratégie (`assets/ecole/*.html`) : règles, cartes et chiffres contrôlés, 8 corrections (31/12)
  - [x] Le classement de `assets/tierlist.json` : Ambre/Améthyste en S, 7 textes corrigés (31/12)
  - [x] L'encyclopédie (`assets/encyclopedie.json`) : règles d'octobre et cartes contrôlées, 8 corrections (31/12)

### Essayer
- [ ] **Une séance sur téléphone** : mode hors ligne et installation ; compteur, historique des rondes et feuille en plein écran ; reflet brillant ; import de collection ; pages scellé, Coconut et À venir
- [ ] **Pendant un vrai tournoi**, sur téléphone : « Mon tournoi » (comparer avec le classement de Play Hub) et la feuille de score du compteur
- [ ] **Podcast** : écouter le dernier épisode en voiture et s'abonner au flux `podcast.xml` dans une appli de podcast

### Décider ou faire soi-même
- [ ] Vérifier que le compte GitHub porte la vraie identité d'Alexandre (condition pour rester anonyme sur le site)
- [ ] Formulaire Tally : le créer (lien dans `FORMULAIRE` de `site.py`, ajouter la nouveauté, publier) ou l'abandonner ; l'adresse de contact et « Suggérer une nuance » couvrent déjà une partie du besoin
- [ ] Annoncer le site : Discord de l'équipe, puis communautés francophones (domaine prêt ; attend la décision sur le formulaire ; Claude peut préparer le texte)
- [ ] Faire relire les phrases allemandes et italiennes de `assets/arbitre.json` par quelqu'un qui parle la langue
- [ ] Tâches planifiées de la publication automatique limitée : l'appli n'en listait aucune le 31/12. Vérifier sous l'autre compte Claude et dans le cloud, les recréer sous le compte principal si besoin (choix du 23/12), puis désactiver celles de l'autre compte

## À faire par Claude

### Maintenant
- [ ] Relancer `/impeccable critique` après publication
- [ ] Page « À revoir » : en place avec six moments (Tampa, Hawaï, Bangkok) et le best of. Suite : Londres (rediffusions de Disney Lorcana FR sur YouTube), demi-finales de Bangkok, Championnat d'Europe. Toujours vérifier à l'image

### Quand ça arrive
- [ ] Après chaque annonce officielle : mettre à jour `assets/calendrier.json`
- [ ] À chaque nouveau chapitre (le prochain : le 15) : refaire `meta.json`, vérifier `REGLES_FR`, `TOURNOI_FR`, `BANS_FR` (`site.py`) et les mots-clés
- [ ] Nom français de Cosmic Quest dès qu'il est annoncé (`chroniques.json` → `a_venir`)
- [ ] Boutiques des Local Qualifiers : relever de nouveau la feuille communautaire quand elle change (`assets/boutiques.json`, `releve`)
- [ ] Boutiques pas encore reliées à Play Hub (10 au 31/12) : chercher leur fiche quand elles créent leur championnat (`playhub` et `ville` dans `boutiques.json`)
- [ ] Ligne à haute tension : 7 matchups sans avis (tous sauf Detectives), à compléter quand une source paraît. Ne pas y reporter les avis sur les autres decks Ambre/Rubis

## Idées
- [ ] Bilan d'après avant-première (quelles encres gagnent) ; chapitre 15 dans le scellé dès que ses cartes sont dans `cartes.json`
- [ ] Strips : un épisode de temps en temps (idées : le compteur d'encre, le méta du mercredi, le défi raté d'un point, « je l'ai vu sur YouTube ») ; plus tard, une image PNG par épisode pour le partage sur Discord
- [ ] Esprits d'encre : épisodes suivants (Boulon et Résistance, Mirage et la pioche) ; avis d'Alexandre sur « Chanter »
- [ ] Plus tard, si le trafic suit : une page par carte, image de partage
- [ ] Vidéo « Une storm pour 4 » (une petite carte fait le ménage)
- [ ] Bilan partagé : chacun envoie son tournoi anonyme par le formulaire, et les avis deviennent des mesures

## Fait

### Fermé au tri du 31/12
- [x] Case « Chaque mercredi » : doublon de la tâche récurrente en tête de ce fichier
- [x] Voix de Pierre copiée par Hugging Face : dépassé, voix « fabieng » choisie le 28/12
- [x] Aperçus de liens partagés : faits pour les guides et la tier list (`partage-*.jpg`), image du site ailleurs
- [x] Ambre/Acier aggro : guide écrit le 29/12. Ligne à haute tension : pas de guide tant que le deck reste marginal (décision dans `About.md`)
- [x] Style propre des vidéos : le Short « Alter » sert de référence (28/12)
- [x] Chaîne pour les vidéos : YouTube, `@19lorefr`

### Site
- [x] Étape 1 : données allégées (`donnees.py`)
- [x] Étape 2 : pages de deck et recherche de cartes
- [x] Étape 3 : comparaison standard / SKY, matchups, probabilités de pioche (2026-12-17)
- [x] Lot 1 : base générale (menu, règles, ressources, fiches de cartes)
- [x] Lot 2 : calendrier, compteur de Lore, minuteur, rondes suisses
- [x] Publier la page des decks de démarrage (branche `deck-demarrage`, sources seulement) : relire, fusionner dans `main`, ajouter sa date dans `publications.json` et une entrée dans `nouveautes.json`, relancer `site.py`, puis pousser après accord
- [x] Comparer les decklists Rubis/Émeraude du DLC de Tampa à mes listes (20/12 : liste hybride ajoutée, `leviathan-tampa`)
- [x] Magie de l'encre, histoire de Lorcana, méta du chapitre 14, carte mystère, page 404, `verifier.py` (2026-12-19)
- [x] Trésors du royaume, cartes d'un personnage, lien direct vers une carte, quiz des mots-clés (2026-12-19)
- [x] Refonte « Grand Illuminarium » fusionnée et publiée le 20/12
- [x] Après le top 8 de Tampa : vainqueur dans `palmares` de `meta.json` (Jsho)
- [x] Lot 3 : testeur de deck, pioche pour tout deck, collection dans le navigateur (2026-12-18)
- [x] Lot 4 : reflet brillant, construction de deck, promos et souhaits, « Apprendre à jouer », compteur à 4 (2026-12-18)
- [x] Base technique pour Google (21/12) : `sitemap.xml`, adresse canonique, titres précis, données structurées (étude : `files/etude-referencement.md`, hors Git)
- [x] Déclarer le site dans la Search Console de Google et y envoyer `sitemap.xml` : fait le 26/12 (domaine validé par un TXT chez OVH, 109 pages découvertes)
- [x] Nom du site : « 19 Lore » (23/12, remplace « En quête de Lore »)
- [x] Domaine `19lore.fr` acheté chez OVH et relié à GitHub Pages (24/12)
- [x] Page « Meilleurs decks du chapitre » (tier list expliquée et datée) : `tier-list.html` (21/12)
- [x] Puzzles « gagne ce tour » (21/12 : 5 puzzles, `puzzles.html`)
- [x] Puzzles Detectives et Circle of Life (21/12 : 3 chacun, filtre par thème)
- [x] Défi du jour (puzzle et carte mystère, série, partage) et « Quoi de neuf » sur l'accueil, flux `nouveautes.xml` (21/12)
- [x] Guides : « Quoi encrer en premier » dans chaque guide (22/12)
- [x] Guides : « Les erreurs fréquentes » dans les 7 guides (22/12)
- [x] Compteur : historique des 10 dernières rondes, et feuille de score en plein écran (22/12)
- [x] Page « Proposer du contenu » (22/12, visible seulement en local tant que `FORMULAIRE` est vide)
- [x] Puzzles Émeraude/Acier et Améthyste/Acier (21/12 : 3 chacun)
- [x] Puzzles Ambre/Améthyste et Rétro (21/12 : 3 chacun ; chaque guide a maintenant ses puzzles)
- [x] Mentions légales et vie privée : `mentions.html` (22/12)
- [x] Troisième critique (29/40) et sa passe complète
- [x] Ajouter le vainqueur de Tampa (Jsho, Ambre/Améthyste, 3-2 contre Justin Nguyen, relevé le 21/12) dans `meta.json` et `actus.json` (top 8 ajouté le 20/12, finalistes (Justin Nguyen contre Jsho) le soir même, finale en cours ; le 21/12 lorcanahunter restait figé sur « en cours » et aucune autre source ne donnait le vainqueur)
- [x] Critique du 20/12 (26/40) : accueil en trois chemins, bandeau compact sur téléphone, même sous-menu pour chaque deck, colonne « Paire d'encres », touche « / »
- [x] Guide Princesses aggro et archétype séparé de Circle of Life (23/12)
- [x] Écrire une fiche de matchup pour Ambre/Acier aggro et Ambre/Rubis « Ligne à haute tension » (le méta dit « pas encore de fiche »)
- [x] Étape 4 : journal de parties (JSON) et winrates par matchup
- [x] Étape 5 : publication (dépôt public, GitHub Pages)
- [x] Choisir le nom définitif du site

### Vidéos
- [x] Épisode animé « La main cachée » : première version (22/12), `prive/videos/la-main-cachee.mp4`
- [x] « La main cachée » sur la page des strips (22/12)

### Espace compétition
- [x] Quel deck jouer, Mon tournoi, Arbitre de poche, page du circuit
- [x] Matchups inconnus : 7 des 13 complétés le 22/12 (données de Tintin du 17/12, Dan Arnold, Dragonjonz, Baguich)
- [x] Quatre duels où le chiffre contredisait l'avis : tranchés le 23/12 avec les données de décembre, et 33 verdicts recalés
- [x] Fiches de duel : les 28 paires (23/12)
- [x] Rubrique « Les Illumineurs à suivre » (23/12)
- [x] Mini-jeu « As-tu le droit ? » (12 gestes, `droit` dans `arbitre.json`)
