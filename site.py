#!/usr/bin/env python3
"""Génère le mini-site statique à partir de docs/cartes.json et de assets/.

Deux versions : docs/ est publique, sans journal ; prive/site/ reste sur le PC, avec le journal de parties.

Usage : python3 -I site.py [--dry-run | --comparer]

--comparer génère tout en mémoire et liste ce qui changerait dans docs/ et prive/site/, sans rien écrire (code de sortie 1
s'il y a un écart). À lancer avant et après une réorganisation du code : rien ne doit changer.

Lancer donnees.py avant, pour créer ou rafraîchir docs/cartes.json. Un deck invalide
(pas 60 cartes, carte inconnue, plus de 2 encres, carte hors format) arrête la génération.
"""
import difflib
import argparse
import base64
import collections
import datetime
import hashlib
import html
import importlib.util
import itertools
import json
import math
import re
import sys
import unicodedata
import urllib.parse
from html import escape as e
from pathlib import Path

RACINE = Path(__file__).resolve().parent
DEPLACEES = {"competition.html": ("tournois.html#chemin", "Le chemin jusqu'aux Mondiaux")}   # ancienne adresse : (nouvelle, titre)
ASSETS = RACINE / "assets"
DOCS = RACINE / "docs"
PRIVE = RACINE / "prive"                                      # ignoré par Git : journal de parties et version locale du site
CHAINE = "https://www.youtube.com/@19lorefr"                       # la chaîne YouTube du site (deux premières vidéos le 26/12/2026)
VIDEO_DECKS = "https://youtu.be/UbCsipCyiv0"                       # « Quel deck Lorcana jouer au chapitre 14 ? » : à changer à chaque chapitre
NOM_SITE = "19 Lore"   # choisi par Alexandre le 23/12 : à un Lore de la victoire
NOM_COURT = "19 Lore"      # sous l'icône de l'appli installée (13 caractères : à garder court)
SOUS_TITRE = "Disney Lorcana en français"   # sous le nom, sur chaque page : dit tout de suite de quoi parle le site
DECKS = ["leviathan-standard", "leviathan-sky", "leviathan-tampa", "detectives-doug", "detectives-scott", "circle-frank", "circle-casemind", "circle-haymak3r", "evasif-anatidae", "evasif-ajarete", "amethyste-acier-moxjeremy", "amethyste-acier-lovetrain", "ambre-amethyste-jsho", "ambre-amethyste-doutor", "ambre-amethyste-zubrin", "retro-jordenjorden", "retro-blazinazn", "princesses-nguyen", "princesses-pidgeypotpie", "ambre-acier-quigley", "ambre-acier-michaelw788"]               # ordre d'affichage ; fichier assets/deck-<nom>.json
MENU = [("apprendre.html", "Apprendre"), ("cartes.html", "Cartes"), ("decks.html", "Decks"), ("boutiques.html", "Tournois"), ("a-revoir.html", "À voir"),
        ("journal.html", "Journal")]                          # l'accueil est le nom du site ; Journal : version privée seulement
_spec = importlib.util.spec_from_file_location("strips", RACINE / "strips.py")     # dessin des strips (SVG) ; python -I n'ajoute pas ce dossier au chemin d'import
STRIPS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(STRIPS)
sys.modules["strips"] = STRIPS                                 # les épisodes l'importent par son nom
VIDEOS = []                                                    # titre, durée et texte des épisodes vidéo, le plus récent en tête
for _nom in ("video_main_cachee", "video_pioche_parfaite", "video_hors_d_atteinte"):
    _spec = importlib.util.spec_from_file_location(_nom, RACINE / f"{_nom}.py")
    sys.modules[_nom] = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(sys.modules[_nom])
    VIDEOS.insert(0, sys.modules[_nom])
ECOLE = json.loads((ASSETS / "ecole.json").read_text(encoding="utf-8"))["lecons"]   # École de stratégie : textes dans assets/ecole/<id>.html
MOTS = json.loads((ASSETS / "mots.json").read_text(encoding="utf-8"))["mots"]        # un mot-clé, une page : textes dans assets/mots/<id>.html
# Un dossier par deck travaillé : (fichier, libellé du sous-menu, phrase pour la page Decks)
DOSSIERS = {"Leviathan Retro": [
    ("guide.html", "Jouer le deck", "Le combo, la main de départ et les lignes de jeu."),
    ("matchups.html", "Matchups", "Treize adversaires, avec le plan et les pièges."),
    ("leviathan-standard.html", "Liste standard", ""),
    ("leviathan-sky.html", "Liste de SKY", ""),
    ("leviathan-tampa.html", "Liste de Tampa", ""),
    ("comparer.html?a=leviathan-standard&b=leviathan-sky", "Comparer", "Deux listes côte à côte : la standard ou celle de SKY, ou toute autre paire du site."),
], "Detectives": [
    ("guide-detectives.html", "Jouer le deck", "Le plan, la main de départ, les cibles à bannir et les matchups."),
    ("guide-detectives.html#matchups", "Matchups", ""),
    ("detectives-doug.html", "Liste de Doug Rice", ""),
    ("detectives-scott.html", "Liste de Scott", ""),
    ("comparer.html?a=detectives-doug&b=detectives-scott", "Comparer", ""),
], "Circle of Life": [
    ("guide-circle.html", "Jouer le deck", "Les chanteurs, le balayage de Prince Philippe, l'ordre du tour et les matchups."),
    ("guide-circle.html#matchups", "Matchups", ""),
    ("circle-frank.html", "Liste de Jacob Frank", ""),
    ("circle-casemind.html", "Liste de Casemind", ""),
    ("circle-haymak3r.html", "Liste de Haymak3r", ""),
    ("comparer.html?a=circle-casemind&b=circle-haymak3r", "Comparer", ""),
], "Émeraude/Acier évasif": [
    ("guide-evasif.html", "Jouer le deck", "La courbe 1-2-3-4, Elinor, le retrait et les matchups."),
    ("guide-evasif.html#matchups", "Matchups", ""),
    ("evasif-anatidae.html", "Liste d'Anatidae", ""),
    ("evasif-ajarete.html", "Liste d'AJarete", ""),
    ("comparer.html?a=evasif-anatidae&b=evasif-ajarete", "Comparer", ""),
], "Améthyste/Acier": [
    ("guide-amethyste-acier.html", "Jouer le deck", "Les défis, Shere Khan, Démona et les matchups."),
    ("guide-amethyste-acier.html#matchups", "Matchups", ""),
    ("amethyste-acier-moxjeremy.html", "Liste de Moxjeremy", ""),
    ("amethyste-acier-lovetrain.html", "Liste de Lovetrain", ""),
    ("comparer.html?a=amethyste-acier-moxjeremy&b=amethyste-acier-lovetrain", "Comparer", ""),
], "Ambre/Améthyste": [
    ("guide-ambre-amethyste.html", "Jouer le deck", "La rampe jusqu'à Démona, les réponses et les matchups."),
    ("guide-ambre-amethyste.html#matchups", "Matchups", ""),
    ("ambre-amethyste-jsho.html", "Liste de Jsho", ""),
    ("ambre-amethyste-doutor.html", "Liste de doutor", ""),
    ("ambre-amethyste-zubrin.html", "Liste de Zubrin", ""),
    ("comparer.html?a=ambre-amethyste-doutor&b=ambre-amethyste-zubrin", "Comparer", ""),
], "Rétro vert-violet": [
    ("guide-retro.html", "Jouer le deck", "La chaîne du Rétro-fusil, le balayage, la main de départ et les matchups."),
    ("guide-retro.html#matchups", "Matchups", ""),
    ("retro-jordenjorden.html", "Liste de jordenjorden", ""),
    ("retro-blazinazn.html", "Liste de BlazinAzn", ""),
    ("comparer.html?a=retro-jordenjorden&b=retro-blazinazn", "Comparer", ""),
], "Princesses aggro": [
    ("guide-princesses.html", "Jouer le deck", "Le départ, Elinor ou Tac, le tour où tout part à l'aventure et les matchups."),
    ("guide-princesses.html#matchups", "Matchups", ""),
    ("princesses-nguyen.html", "Liste de Justin Nguyen", ""),
    ("princesses-pidgeypotpie.html", "Liste de Pidgeypotpie", ""),
    ("comparer.html?a=princesses-nguyen&b=princesses-pidgeypotpie", "Comparer", ""),
], "Ambre/Acier aggro": [
    ("guide-ambre-acier.html", "Jouer le deck", "Le départ avec Lilo et Stitch, Toulouse, la main de départ et les matchups."),
    ("guide-ambre-acier.html#matchups", "Matchups", ""),
    ("ambre-acier-quigley.html", "Liste de Joseph Quigley", ""),
    ("ambre-acier-michaelw788.html", "Liste de MichaelW788", ""),
    ("comparer.html?a=ambre-acier-quigley&b=ambre-acier-michaelw788", "Comparer", ""),
]}
# Même gabarit pour chaque deck : Jouer le deck, Matchups (page ou section du guide), les listes, puis ses outils propres
# Sous-menus : (entrée du menu, nom, pages)
SOUS_MENUS = [("decks.html", nom, pages) for nom, pages in DOSSIERS.items()] + [
    ("apprendre.html", "Apprendre", [("apprendre.html", "Débuter", ""), ("regles.html", "Règles", ""), ("ecole.html", "École", ""), ("puzzles.html", "S'entraîner", "")]),
    ("cartes.html", "Cartes", [("cartes.html", "Recherche", ""), ("collection.html", "Ma collection", ""), ("tresors.html", "Trésors", "")]),
    ("decks.html", "Decks", [("decks.html", "Les decks", ""), ("meta.html", "Méta", ""), ("duels.html", "Duels", ""), ("testeur.html", "Atelier", "")]),
    ("boutiques.html", "Tournois", [("boutiques.html", "Calendrier", ""), ("se-preparer.html", "Se préparer", ""), ("compteur.html", "À la table", ""), ("mon-tournoi.html", "Mes parties", ""), ("teams.html", "Teams et joueurs", "")]),
    ("a-revoir.html", "À voir", [("a-revoir.html", "Vidéos", ""), ("actus.html", "Actualités", ""), ("podcast.html", "Podcast et films", ""), ("ressources.html", "Sites et sources", "")])]
# Onglets : une entrée de sous-menu qui rassemble plusieurs pages. La première page est celle qu'ouvre le sous-menu ; chaque page garde son adresse.
# Pages mises à jour chaque matin (maj_videos.py) : hors de la version du mode hors ligne, sinon tout le site serait retéléchargé chaque jour
QUOTIDIENNES = {"nouvelles.html", "illumineurs.html"}
ONGLETS = [("Débuter", [("apprendre.html", "Les règles du jeu"), ("deck-demarrage.html", "Premier deck"), ("chroniques.html", "L'histoire du jeu")]),
           ("Règles", [("regles.html", "Les règles"), ("encyclopedie.html", "Les termes"), ("coconut.html", "Format Coconut"), ("mal-imprimees.html", "Cartes mal imprimées")]),
           ("Actualités", [("actus.html", "La semaine"), ("fuites.html", "Spoilers et fuites"), ("a-venir.html", "À venir en 2027")]),
           ("Mes parties", [("mon-tournoi.html", "Mon tournoi"), ("carnet.html", "Carnet"), ("mini-tournoi.html", "Mini-tournoi")]),
           ("S'entraîner", [("puzzles.html", "Puzzles"), ("mulligan.html", "Mulligan"), ("quiz.html", "Quiz"), ("jeu.html", "Carte mystère")]),
           ("Podcast et films", [("podcast.html", "Podcast"), ("strips.html", "Petits films")]),
           ("Sites et sources", [("ressources.html", "Sites utiles"), ("sources.html", "Nos sources")]),
           ("Méta", [("meta.html", "Tournois"), ("tendances.html", "Tendances"), ("tier-list.html", "Tier list")]),
           ("Atelier", [("testeur.html", "Testeur"), ("pioche.html", "Pioche"), ("comparer.html", "Comparateur")]),
           ("Se préparer", [("se-preparer.html", "Sac et jour J"), ("quel-deck.html", "Quel deck jouer ?"), ("scelle.html", "Scellé"), ("antiseche.html", "Antisèche")]),
           ("À la table", [("compteur.html", "Compteur"), ("arbitre.html", "Arbitre"), ("proteger-son-deck.html", "Protéger son deck")]),
           ("Calendrier", [("boutiques.html", "En boutique"), ("tournois.html", "Grands tournois")]),
           ("Teams et joueurs", [("teams.html", "Teams"), ("forme-dlc.html", "Joueurs")]),
           ("Vidéos", [("a-revoir.html", "Best of"), ("nouvelles.html", "Nouvelles"), ("replays.html", "Replays"), ("illumineurs.html", "Chaînes françaises")])]
REGLES_FR = "https://files.disneylorcana.com/CRUpdate_FR_Oct-2026.pdf"
TOURNOI_FR = "https://files.disneylorcana.com/Tournament-Rules-14.7.2026_Update-FR.pdf"
SANCTIONS_EN = "https://files.disneylorcana.com/Disney_Lorcana_Play_Correction_Guidelines_052124update.pdf"   # la version française (2023) est périmée
CIRCUIT_FR = "https://disneylorcana.com/fr/play/lorcana-challenge/"
CCQ_FR = "https://files.disneylorcana.com/DLC-CCQ-Event-Term-Sheet-FR.pdf"
BANS_FR = "https://disneylorcana.com/fr/news/2026/11/update-to-core-constructed-format-and-format-coconut/"
STATIQUES = ["style.css", "teams.js", "site.js", "magie.js", "chroniques.js", "jeu.js", "quiz.js", "cartes.js", "pioche.js", "guide.js", "tournois.js", "score.js", "scelle.js", "tirage.js", "compteur.js", "testeur.js", "collection.js", "encyclopedie.js", "comparer.js", "essai.js", "replays.js", "nouvelles.js", "meta.js", "podcast.js", "antiseche.js", "mulligan.js", "suggestions.js", "recherche.js", "puzzles.js", "accueil.js", "boutiques.js", "strips.js", "arbitre.js", "simulation.js", "quel-deck.js", "mon-tournoi.js", "carnet.js", "suisse.js", "mini-tournoi.js", "se-preparer.js", "sons.js", "a-revoir.js", "tendances.js", "nuance.js"]           # écrits à la main dans assets/, copiés dans docs/
PICTOS = json.loads((Path(__file__).resolve().parent / "assets/icones/phosphor.json").read_text(encoding="utf-8"))   # Phosphor Icons, variante duotone (licence MIT)
POLICES = ["manjari-bold.woff2", "manjari-OFL.txt"]            # police des titres (licence libre OFL), dans assets/polices/
PARTAGE = "partage.jpg"                                       # aperçu des liens partagés, fabriqué par visuel_partage.py, dans assets/icones/
PARTAGES = ["leviathan", "detectives", "circle", "evasif", "amethyste-acier", "ambre-amethyste", "retro", "princesses", "ambre-acier", "tier-list"]   # un aperçu par deck : partage-<nom>.jpg
ICONES = ["icone-192.png", "icone-512.png"]                   # icônes de l'appli installée (logo du site), dans assets/icones/
PUBLICATIONS = json.loads((Path(__file__).resolve().parent / "assets/publications.json").read_text(encoding="utf-8"))   # première mise en ligne des articles (datePublished) : ajouter une ligne par nouveau guide
PODCAST_GARDES = 4                                            # épisodes en ligne (comme GARDER dans podcast.py)
# Formulaire « Proposer du contenu » : lien public Tally (https://tally.so/r/…). Vide : la page et ses liens n'existent que dans la version locale.
FORMULAIRE = ""
DOMAINE = "19lore.fr"                                         # écrit dans docs/CNAME : GitHub Pages y lit le domaine du site
ADRESSE = f"https://{DOMAINE}/"                                # adresse publique : aperçus de liens (Discord, messageries)
CONTACT = f"contact@{DOMAINE}"                                 # redirection créée chez OVH : ne jamais écrire l'adresse personnelle ici
# Fichiers lus par Cloudflare (wrangler.toml), jamais servis aux visiteurs ; GitHub Pages n'en tient pas compte.
CLOUDFLARE = {
    "_redirects": "/ /index.html 200\n",                      # wrangler.toml garde les adresses en .html : l'accueil est donc à déclarer
    "_headers": ("/*\n  Cache-Control: public, max-age=600\n  X-Content-Type-Options: nosniff\n"
                 "https://:nom.:compte.workers.dev/*\n  X-Robots-Tag: noindex\n"),       # adresse d'essai : hors des moteurs de recherche
    ".assetsignore": "CNAME\n.nojekyll\n",
}
COULEUR_APPLI = "#130d2a"                                      # barre du navigateur et écran de démarrage de l'appli installée
SCRIPTS_EN_PLUS = {"se-preparer.html": ["score.js"], "testeur.html": ["pioche.js"], "compteur.html": ["tirage.js"], "index.html": ["accueil.js"], "quel-deck.html": ["simulation.js"], "mon-tournoi.html": ["simulation.js"], "mini-tournoi.html": ["suisse.js"]} | {f"{d}.html": ["essai.js"] for d in DECKS}             # en plus de site.js et du script qui porte le nom de la page
# Chaque rubrique a son encre (couleur du bandeau et des liens) et ses cartes en éventail, en anglais
RUBRIQUES = {
    "index.html": ("accueil", ["Belle - Exceptional Writer", "Mulan - Martial Arts Master", "Tinker Bell - Curious Fairy", "Miguel Rivera - Street Musician", "Ariel - Collector of Oddities"]),
    "cartes.html": ("amethyste", ["Merida - Wisp Conjurer", "Rapunzel - Outgoing Artist", "Tinker Bell - Curious Fairy"]),
    "regles.html": ("saphir", ["Zipper - Big Helper", "Ariel - Collector of Oddities", "Baymax - Amped Up"]),
    "ressources.html": ("emeraude", ["Max Goof - Karaoke Star", "Belle - Exceptional Writer", "Tod & Copper - Best of Friends"]),
    "decks.html": ("rubis", ["Pepita - Imelda's Right Hand", "Mulan - Martial Arts Master", "Jack-Jack Parr - Incredible Potential"]),
    "tournois.html": ("ambre", ["Aurora - Delightful Musician", "Miguel Rivera - Street Musician", "Jessie - Lively Cowgirl"]),
    "404.html": ("amethyste", ["Gaston - Created by the Vine", "Scar - Created by the Vine", "Ariel - Collector of Oddities"]),
    "guide-detectives.html": ("saphir", ["Judy Hopps - Day Camp Instructor", "Nick Wilde - Toy Drive Officer", "Judy Hopps - Lead Detective"]),
    "detectives-doug.html": ("saphir", ["Pluto - Friendly Pooch", "Judy Hopps - Uncovering Clues", "Belle - Snowfield Strategist"]),
    "detectives-scott.html": ("saphir", ["Grandmother Willow - Ancient Advisor", "Elisa Maza - Hardworking Detective", "Gaston - Superior Archer"]),
    "guide-circle.html": ("emeraude", ["Prince Phillip - Vanquisher of Foes", "Ursula - Vanessa", "Milo Thatch - Getting His Hands Dirty"]),
    "circle-frank.html": ("emeraude", ["Ariel - Ethereal Voice", "Tod - Clever Fox", "Meilin Lee - Losing Control"]),
    "circle-casemind.html": ("emeraude", ["Angel - Siren Singer", "Max Goof - Chart Topper", "Chernabog - Unnatural Force"]),
    "circle-haymak3r.html": ("emeraude", ["Aurora - Delightful Musician", "Max Goof - Rebellious Teen", "Don Karnage - Debonair Pirate"]),
    "guide-evasif.html": ("acier", ["Elinor - Renowned Diplomat", "Mushu - Stealthy Dragon", "Vixey - Forest Friend"]),
    "evasif-anatidae.html": ("acier", ["Angela - Night Warrior", "Pegasus - Gift for Hercules", "White Rabbit - Late Again"]),
    "evasif-ajarete.html": ("acier", ["Woolter & Jesse - Bellwether's Henchmen", "The Queen - Devious Disguise", "Angel - Experiment 624"]),
    "guide-amethyste-acier.html": ("amethyste", ["Demona - Scourge of the Wyvern Clan", "Shere Khan - Khan Industries CEO", "Tinker Bell - Giant Fairy"]),
    "amethyste-acier-moxjeremy.html": ("amethyste", ["Marie - Caught in the Act", "Luisa Madrigal - Confident Climber", "Ursula - Whisper of Vanessa"]),
    "amethyste-acier-lovetrain.html": ("amethyste", ["Tinker Bell - Curious Fairy", "Violet Parr - Force Field Practice", "Hades - Looking for a Deal"]),
    "guide-ambre-amethyste.html": ("ambre", ["Lionheart - Incumbent Mayor", "Isis Vanderchill - Ice Queen of St. Canard", "Grandmother Willow - Ancient Advisor"]),
    "ambre-amethyste-jsho.html": ("ambre", ["Rafiki - Mystical Fighter", "Luisa Madrigal - Pushing Through", "Demona - Imperious Spellcaster"]),
    "ambre-amethyste-doutor.html": ("ambre", ["Gaston - Superior Archer", "Mowgli - Man Cub", "Hamm - Piggy Bank"]),
    "ambre-amethyste-zubrin.html": ("ambre", ["Mickey Mouse - Best in Town", "Stitch - Carefree Surfer", "Tigger - Bouncing All the Way"]),
    "guide-princesses.html": ("ambre", ["Pocahontas - Peacekeeper", "Elinor - Renowned Diplomat", "Dale - Ready for His Shot"]),
    "princesses-nguyen.html": ("ambre", ["Pocahontas - Guiding the Tribe", "Mike Wazowski - Heroic Climber", "Mickey Mouse - Amber Champion"]),
    "princesses-pidgeypotpie.html": ("ambre", ["Aurora - Holding Court", "Mickey Mouse - Expedition Leader", "Rapunzel - Tower Defender"]),
    "guide-ambre-acier.html": ("acier", ["Lilo & Stitch - Fun-Loving Friends", "Toulouse - Rough and Tumble", "Mike Wazowski - Heroic Climber"]),
    "ambre-acier-quigley.html": ("acier", ["Mickey Mouse - Expedition Leader", "Lilo - Bundled Up", "Dale - Ready for His Shot"]),
    "ambre-acier-michaelw788.html": ("acier", ["Lilo - Snow Artist", "Angel - Siren Singer", "Stitch - Protector of Frogs"]),
    "guide-retro.html": ("emeraude", ["Aladdin & Genie - Mischievous Pals", "Milo Thatch - Getting His Hands Dirty", "Don Karnage - Debonair Pirate"]),
    "retro-jordenjorden.html": ("emeraude", ["Don Karnage - Khan's Courier", "Elsa - Exploring the Unknown", "Taran - Magically Armed"]),
    "retro-blazinazn.html": ("emeraude", ["Luisa Madrigal - Confident Climber", "Buzz Lightyear - Jungle Ranger", "Hades - Looking for a Deal"]),
    "a-revoir.html": ("emeraude", ["Goliath - Transformed Warrior", "Demona - Scourge of the Wyvern Clan", "Gaston - Superior Archer"]),
    "ecole.html": ("saphir", ["Belle - Snowfield Strategist", "Grandmother Willow - Ancient Advisor", "Judy Hopps - Lead Detective"]),
    "tier-list.html": ("rubis", ["Prince Phillip - Vanquisher of Foes", "Judy Hopps - Lead Detective", "Demona - Scourge of the Wyvern Clan"]),
    "journal.html": ("acier", ["Marie - Caught in the Act", "Raya - Determined Explorer", "Scar - Created by the Vine"]),
}
BANDEAU_DECK = {  # deux ou trois cartes par deck, pour le bandeau des fiches de duel
    "leviathan": ("rubis", ["The Leviathan - Guardian of Atlantis", "Olaf - Snowman of Action"]),
    **{i: RUBRIQUES[f"guide-{g}.html"] for i, g in (("detectives", "detectives"), ("circle", "circle"), ("green-steel", "evasif"), ("purple-steel", "amethyste-acier"),
                                                  ("yurple", "ambre-amethyste"), ("retro", "retro"), ("princesses", "princesses"), ("amber-steel", "ambre-acier"))},
}
GUIDES = {"leviathan": "guide.html", "detectives": "guide-detectives.html", "circle": "guide-circle.html", "green-steel": "guide-evasif.html", "purple-steel": "guide-amethyste-acier.html",
          "yurple": "guide-ambre-amethyste.html", "retro": "guide-retro.html", "princesses": "guide-princesses.html", "amber-steel": "guide-ambre-acier.html"}      # archétype de meta.json → son guide
# « En bref » de chaque guide : le plan en une phrase, la carte qui fait tourner le deck, la liste pour commencer
EN_BREF = {
    "leviathan": ("Bannis Olaf avec le Rétro-fusil pour jouer le Léviathan gratuitement : le plateau adverse disparaît, deux fois s'il le faut.", "Olaf, puis le Rétro-fusil", "leviathan-tampa"),
    "detectives": ("Joue deux petits personnages par tour : le deck pioche, prend de l'avance en encre et bannit ce qui te gêne.", "Judy Hopps, instructrice", "detectives-doug"),
    "circle": ("Fais chanter tes personnages, blesse tout le plateau, puis ramène Prince Philippe de ta défausse pour tout bannir.", "Prince Philippe, dans ta défausse", "circle-casemind"),
    "green-steel": ("Pose un personnage par tour, puis Elinor au tour 4 : elle pioche, marque et blesse tant qu'elle reste en vie.", "Elinor, avec Mushu", "evasif-anatidae"),
    "purple-steel": ("Gagne chaque défi avec des petits personnages qui frappent fort, puis épuise tout le plateau adverse avec Démona.", "Shere Khan, puis Démona", "amethyste-acier-moxjeremy"),
    "yurple": ("Prends deux encres d'avance, puis épuise et défie : un adversaire qui ne part pas à l'aventure ne gagne pas.", "Grand-Mère Feuillage et Bayonne", "ambre-amethyste-jsho"),
    "retro": ("Transforme tes personnages en plus gros avec le Rétro-fusil, de Rox jusqu'à Prince Philippe, qui balaie les blessés.", "Milo, puis le Rétro-fusil", "retro-jordenjorden"),
    "princesses": ("Remplis le plateau en deux tours, puis envoie tout le monde à l'aventure le même tour qu'Elinor.", "Elinor en premier, Tac en second", "princesses-nguyen"),
    "amber-steel": ("Pose deux petits personnages par tour, bloque les actions adverses avec Toulouse, et cours vers les 20 Lore.", "Bob, puis Lilo et Stitch", "ambre-acier-quigley")}
DUOS = {}                                                     # page → encres du deck (ou des deux camps d'un duel), rempli par generer()
RUBRIQUES["apprendre.html"] = RUBRIQUES["regles.html"]
RUBRIQUES["deck-demarrage.html"] = ("saphir", ["Madam Mim - Resourceful Trickster", "Baymax - Amped Up", "Arthur - Jousting Knight"])
RUBRIQUES |= {"boutiques.html": RUBRIQUES["tournois.html"], "scelle.html": RUBRIQUES["tournois.html"], "coconut.html": (RUBRIQUES["regles.html"][0], ["Moana - Curious Explorer", "Stitch - Rock Star", "Tinker Bell - Giant Fairy"])}
RUBRIQUES |= {f: RUBRIQUES["ressources.html"] for f in ("actus.html", "fuites.html", "a-venir.html", "podcast.html", "strips.html", "sources.html", "replays.html", "nouvelles.html", "illumineurs.html", "proposer.html", "mentions.html", "a-propos.html")}
RUBRIQUES |= {f"ecole-{l['id']}.html": RUBRIQUES["ecole.html"] for l in ECOLE}
SANS_CARTES = {"compteur.html"}                               # bandeau court : le compteur doit tenir à l'écran
# Séries de promos, par le code imprimé après le numéro (« 12/P3 »)
PROMOS = {"P4": "Promos, année 4", "P3": "Promos, année 3", "P2": "Promos, année 2", "P1": "Promos, année 1", "PD1": "Promos de produits", "RPH": "Ravensburger Play Hub",
          "C1": "Lorcana Challenge, année 1", "C2": "Lorcana Challenge, année 2", "CC1": "Série CC1", "CC2": "Série CC2", "D23": "Expo D23", "DIS": "Parcs et boutiques Disney"}
ENCRES = ["Ambre", "Améthyste", "Émeraude", "Rubis", "Saphir", "Acier"]


def cle(nom: str) -> str:
    """Même règle que donnees.py."""
    return "".join(c for c in unicodedata.normalize("NFD", nom.casefold()) if c.isalnum())


def euros(v: float | None) -> str:
    return "prix inconnu" if v is None else f"{v:.2f} €".replace(".", ",")


def milliers(n: int) -> str:
    return f"{n:,}".replace(",", "\u202f")


def nombre(v: float) -> str:
    return f"{v:.1f}".replace(".", ",")


def date_fr(iso: str) -> str:
    return datetime.date.fromisoformat(iso).strftime("%d/%m/%Y")


def date_age(iso: str, seuil: int = 0) -> str:
    """Date d'un relevé ; site.js ajoute « il y a N jours », et le signale au-delà de seuil jours (0 : jamais)."""
    attente = f' data-seuil="{seuil}"' if seuil else ""
    return f'<time class="age" datetime="{iso}"{attente}>{date_fr(iso)}</time>'


def classe(encre: str) -> str:
    return unicodedata.normalize("NFD", encre.lower()).encode("ascii", "ignore").decode()


VERDICTS = {  # verdict -> (signe, classe) ; le texte reste toujours affiché à côté du signe
    "Favorable": ("++", "pour"), "Plutôt favorable": ("+", "pour"), "Équilibré": ("=", "egal"),
    "Selon ta liste": ("±", "egal"), "Incertain": ("?", "egal"),
    "Plutôt défavorable": ("−", "contre"), "Défavorable": ("−−", "contre"),
}

def lexique() -> dict:
    """Définitions de assets/encyclopedie.json, la seule source : les petits lexiques des pages y puisent."""
    familles = json.loads((ASSETS / "encyclopedie.json").read_text(encoding="utf-8"))["familles"]
    return {t["terme"]: t["def"] for f in familles for t in f["termes"]}


def verdict(v: str) -> str:
    """Pastille de verdict : un signe et le mot, jamais la couleur seule."""
    signe, classe = VERDICTS.get(v) or sys.exit(f"matchups.json : verdict inconnu : {v}")
    return f'<span class="verdict {classe}"><b aria-hidden="true">{signe}</b> {e(v)}</span>'


PREUVES = {  # niveau -> (points, libellé) ; écrit dans chaque ligne #matchups des guides : <!--preuve:niveau|chiffre et date-->
    "mesure": ("●●●", "Mesuré"), "contredit": ("●●●", "Mesuré, contre l'avis"), "avis": ("●●○", "Plusieurs avis"),
    "seul": ("●○○", "Un seul avis"), "aucun": ("○○○", "Pas encore d'avis"), "miroir": ("", ""),
}
PREUVE = re.compile(r"<!--preuve:([a-z]+)(?:\|(.*?))?-->")


def lire_duels() -> dict:
    """assets/duels.json : {(a, b): (% de a en ligne, parties, victoires et défaites de a à Tampa)}, dans les deux sens, et les noms."""
    doc = json.loads((ASSETS / "duels.json").read_text(encoding="utf-8"))
    duels = {}
    for x in doc["duels"]:
        n = sum(p for _, p in x["semaines"])
        pc = sum(v * p for v, p in x["semaines"]) / n
        g, d = x.get("tampa", (0, 0))
        duels[x["a"], x["b"]], duels[x["b"], x["a"]] = (pc, n, g, d), (100 - pc, n, d, g)
    return doc | {"mesures": duels}


DUELS = lire_duels()
LEGENDE_PREUVE = (
    f'<p class="note legende-preuve">D\'où vient chaque verdict : <strong>Mesuré</strong>, la part des parties gagnées par le deck de cette page, '
    f'en ligne sur <a href="{e(DUELS["en_ligne"][1])}" target="_blank" rel="noopener">{e(DUELS["en_ligne"][0])}</a> du {date_fr(DUELS["debut"])} au {date_fr(DUELS["releve"])}, '
    f'et ses matchs au <a href="{e(DUELS["tournoi"][1])}" target="_blank" rel="noopener">{e(DUELS["tournoi"][0])}</a> (par paire d\'encres, à partir de 50 matchs). '
    f'De 48 à 52 %, le duel est équilibré ; à partir de 58 %, il est favorable. Quand la ligne et le tournoi se contredisent, il est noté équilibré. '
    f'<strong>Mesuré, contre l\'avis</strong> : le verdict est à revoir. <strong>Plusieurs avis</strong> ou <strong>Un seul avis</strong> : pas assez de parties pour mesurer.</p>')


def verdict_mesure(a: str, adversaires: list) -> str:
    """Le verdict que donnent les chiffres, sur les pourcentages arrondis : 48 à 52 équilibré, 53 à 57 plutôt favorable, 58 et plus favorable."""
    m = [DUELS["mesures"][a, b] for b in adversaires]
    pc = round(sum(x[0] * x[1] for x in m) / sum(x[1] for x in m))
    g, d = sum(x[2] for x in m), sum(x[3] for x in m)
    if g + d >= 50 and ((pc >= 53 and 100 * g / (g + d) <= 47) or (pc <= 47 and 100 * g / (g + d) >= 53)):
        return "Équilibré"
    return "Favorable" if pc >= 58 else "Plutôt favorable" if pc >= 53 else "Équilibré" if pc >= 48 else "Plutôt défavorable" if pc >= 43 else "Défavorable"


def resume_duels(a: str) -> str:
    """Marqueur <!--duels:id--> : les chiffres en ligne d'une version sans guide, du meilleur au pire."""
    x = sorted(((round(v[0]), v[1], b) for (d, b), v in DUELS["mesures"].items() if d == a), reverse=True)
    detail = ", ".join(f"{pc} % contre {DUELS['noms'][b]}" for pc, _, b in x)
    return f"En ligne, du {date_fr(DUELS['debut'])} au {date_fr(DUELS['releve'])} ({milliers(sum(n for _, n, _ in x))} parties) : {e(detail)}."


def preuve_duels(a: str, liste: str, ecrit: str, ou: str) -> tuple:
    """(niveau, détail) d'une ligne mesurée ; signale le verdict écrit qui ne suit plus les chiffres."""
    adversaires = liste.split(",")
    for b in adversaires:
        if (a, b) not in DUELS["mesures"]:
            sys.exit(f"{ou} : duel absent de duels.json : {a} contre {b}")
    bouts = []
    for b in adversaires:
        pc, n, g, d = DUELS["mesures"][a, b]
        nom = f"contre {DUELS['noms'][b]}, " if len(adversaires) > 1 else ""
        tampa = f", {round(100 * g / (g + d))} % à Tampa ({g + d} matchs)" if g + d >= 50 else ""
        bouts.append(f"{nom}{round(pc)} % en ligne ({milliers(n)} parties){tampa}")
    calcule, ecrit = verdict_mesure(a, adversaires), NUANCES.get(ecrit, ecrit)
    if calcule != ecrit:
        print(f"à revoir : {ou}, {a} contre {liste} : écrit « {ecrit} », mesuré « {calcule} »", file=sys.stderr)
    return "contredit" if POIDS[calcule] * POIDS.get(ecrit, 0) < 0 else "mesure", " ; ".join(bouts)


def preuve(niveau: str, detail: str = "", ou: str = "matchups.json", court: bool = False) -> str:
    """Niveau de preuve d'un verdict : des points et des mots, jamais la couleur seule. Un « mesuré » doit donner son chiffre.
    court : le libellé seul, pour un tableau dont le détail est plus bas."""
    if niveau not in PREUVES:
        sys.exit(f"{ou} : niveau de preuve inconnu : {niveau}")
    if bool(detail) != (niveau in ("mesure", "contredit")):
        sys.exit(f"{ou} : un chiffre va avec « mesure » ou « contredit », et seulement avec eux : {niveau} | {detail}")
    points, nom = PREUVES[niveau]
    suite = f" : {e(detail)}" if detail and not court else ""
    return f'<span class="preuve {niveau}"><b aria-hidden="true">{points}</b> <span><strong>{e(nom)}</strong>{suite}</span></span>' if nom else ""


def preuve_ligne(plan: str, ou: str, deck: str, ecrit: str) -> str:
    """Le niveau de preuve d'une ligne de tableau #matchups, obligatoire. « duels|a,b » : chiffres de duels.json contre ces decks."""
    x = PREUVE.search(plan) or sys.exit(f"{ou} : ligne de matchup sans <!--preuve:…--> : {plan[:80]}")
    if x[1] == "duels":
        return preuve(*preuve_duels(deck, x[2], ecrit, ou), ou)
    return preuve(x[1], x[2] or "", ou)


def preuve_leviathan(x: dict, court: bool = False) -> str:
    """Le niveau de preuve d'une entrée de matchups.json."""
    niveau, detail = x["preuve"]
    if niveau == "duels":
        niveau, detail = preuve_duels("leviathan", detail, x["verdict"], "matchups.json")
    return preuve(niveau, detail, court=court)


def jargon(*mots: str) -> str:
    """Petit lexique repliable des mots de tournoi employés sur la page."""
    defs = lexique()
    dl = "".join(f"<dt>{e(m)}</dt><dd>{e(defs.get(m) or sys.exit(f'encyclopedie.json : terme manquant : {m}'))}</dd>" for m in mots)
    return f'<details class="jargon"><summary>Les mots des tournois</summary><dl>{dl}</dl><p><a href="encyclopedie.html">Tous les termes dans l\'encyclopédie</a></p></details>'


def pastilles(encres: list) -> str:
    """Les encres d'un deck : une seule pastille coupée en deux quand il y en a deux."""
    if len(encres) == 2:
        return f'<span class="encre double"><i class="{classe(encres[0])}"></i><i class="{classe(encres[1])}"></i>{e("/".join(encres))}</span>'
    return " ".join(f'<span class="encre {classe(x)}">{e(x)}</span>' for x in encres)


def json_attr(objet) -> str:
    """JSON placé dans un attribut data-…"""
    return e(json.dumps(objet, ensure_ascii=False, separators=(",", ":")))


def json_page(objet) -> str:
    """JSON placé dans une balise <script> : « </ » y fermerait la balise."""
    return json.dumps(objet, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------- decks ----------

def charger_deck(slug: str, base: dict) -> dict:
    d = json.loads((ASSETS / f"deck-{slug}.json").read_text(encoding="utf-8"))
    par_cle = {c["cle"]: c for c in base["cartes"]}
    inconnues = [x["en"] for x in d["cartes"] if cle(x["en"]) not in par_cle]
    if inconnues:
        raise SystemExit(f"{slug} : cartes inconnues : {', '.join(inconnues)}")
    d["slug"] = slug
    d["liste"] = [(x["qte"], par_cle[cle(x["en"])]) for x in d["cartes"]]
    d["encres"] = [x for x in ENCRES if any(x in c["encres"] for _, c in d["liste"])]
    total = sum(q for q, _ in d["liste"])
    erreurs = [f"{total} cartes au lieu de 60 au moins"] if total < 60 else []
    erreurs += [f"{c['nom']} : {q} exemplaires, maximum {c['max']}" for q, c in d["liste"] if q > c["max"]]
    erreurs += [f"{c['nom']} n'est pas légale en Core" for _, c in d["liste"] if d["format"] == "Core" and not c["core"]]
    if len(d["encres"]) > 2:
        erreurs.append(f"plus de 2 encres : {', '.join(d['encres'])}")
    if erreurs:
        raise SystemExit(f"{slug} : deck invalide\n  " + "\n  ".join(erreurs))
    d["total"] = total
    d["encrables"] = sum(q for q, c in d["liste"] if c["encrable"])
    d["prix"] = sum(q * (c["prix"] or 0) for q, c in d["liste"])
    d["sans_prix"] = sum(c["prix"] is None for _, c in d["liste"])
    return d


def lien_lorcahub(d: dict) -> str:
    """Format documenté sur lorcahub.com/developers : « 4 Nom (set-numéro) », encodé en base64."""
    texte = "\n".join(f"{q} {c['en']} ({c['imp'][0]['set']}-{c['imp'][0]['num']})" for q, c in d["liste"])
    return "https://lorcahub.com/decks/import?" + urllib.parse.urlencode(
        {"data": base64.b64encode(texte.encode()).decode(), "name": d["titre"]})


def courbe(d: dict, haut: int = 0, titre: str = "Nombre de cartes par coût en encre") -> str:
    """Colonnes empilées par coût : encrables en bas, non encrables au-dessus. haut : échelle imposée, pour comparer."""
    oui, non = collections.Counter(), collections.Counter()
    for q, c in d["liste"]:
        (oui if c["encrable"] else non)[c["cout"]] += q
    couts = range(1, max(c["cout"] for _, c in d["liste"]) + 1)
    haut = haut or max(oui[k] + non[k] for k in couts)
    colonnes = lignes = ""
    for k in couts:
        n = oui[k] + non[k]
        bulle = f"Coût {k} : {n} carte{'s' if n > 1 else ''}" + (f", dont {non[k]} non encrable{'s' if non[k] > 1 else ''}" if non[k] else "")
        barres = "".join(f'<i class="{cl}" style="height:{v / haut * 150:.0f}px"></i>' for cl, v in (("non", non[k]), ("oui", oui[k])) if v)
        colonnes += (f'<li{f" tabindex=0" if n else ""} aria-label="{bulle}"><span class="bulle" aria-hidden="true">{bulle}</span>'
                     f'<b>{n or ""}</b>{barres}<small>{k}</small></li>')
        lignes += f"<tr><td>{k}</td><td>{oui[k]}</td><td>{non[k]}</td><td>{n}</td></tr>"
    return f"""<figure class="courbe"><figcaption>{e(titre)}</figcaption>
<p class="legende"><span class="oui">Encrable</span><span class="non">Non encrable</span></p>
<ol>{colonnes}</ol>
<details><summary>Voir en tableau</summary><div class="tableau"><table><tr><th>Coût</th><th>Encrables</th><th>Non encrables</th><th>Total</th></tr>{lignes}</table></div></details>
</figure>"""


def famille(c: dict) -> str:
    return "Chanson" if "Chanson" in c["sous"] else c["type"]


def tuile(i: int, q: int, c: dict, images: str) -> str:
    prix = f"{euros(c['prix'])} pièce" if c["prix"] is not None else euros(None)
    return (f'<li><button type="button" class="carte" data-i="{i}"><span class="visuel"><img src="{e(images + c["imp"][0]["mini"])}" '
            f'alt="" loading="lazy" width="367" height="512"><span class="qte">{q}</span></span>'
            f'<span class="nom">{e(c["nom"])}</span><span class="info">Coût {c["cout"]}, {prix}</span></button></li>')


def page_deck(d: dict, base: dict) -> str:
    ordre = sorted(d["liste"], key=lambda x: (["Personnage", "Action", "Chanson", "Objet", "Lieu"].index(famille(x[1])), x[1]["cout"], x[1]["nom"]))
    groupes, i = "", 0
    for nom, pluriel in [("Personnage", "Personnages"), ("Action", "Actions"), ("Chanson", "Chansons"), ("Objet", "Objets"), ("Lieu", "Lieux")]:
        membres = [x for x in ordre if famille(x[1]) == nom]
        if membres:
            groupes += f'<h3>{pluriel} <span class="compte">{sum(q for q, _ in membres)}</span></h3>\n<ul class="grille">'
            for q, c in membres:
                groupes += tuile(i, q, c, base["images"])
                i += 1
            groupes += "</ul>\n"
    listes = {l: "\n".join(f"{q} {c[l]}" for q, c in ordre) for l in ("nom", "en")}
    note = f" ({d['sans_prix']} carte(s) sans prix connu)" if d["sans_prix"] else ""
    return f"""<h1>{e(d["titre"])}</h1>
<p class="chapo">{e(d["resume"])}</p>
<p>{pastilles(d["encres"])} <span class="etiquette">{e(d["format"])}</span></p>
<div class="resume">
<dl class="chiffres"><div><dt>Cartes</dt><dd>{d["total"]}</dd></div><div><dt>Encrables</dt><dd>{d["encrables"]}</dd></div>
<div><dt>Prix du deck</dt><dd>{euros(d["prix"])}</dd></div></dl>
{courbe(d)}
</div>
<p class="actions"><button type="button" class="copier" data-texte="{e(listes["en"])}" hidden>Copier la liste (anglais)</button>
<button type="button" class="copier second" data-texte="{e(listes["nom"])}" hidden>Copier la liste (français)</button>
<a href="{e(lien_lorcahub(d))}" target="_blank" rel="noopener">Importer dans LorcaHub</a>
<a href="{e(d["source"])}" target="_blank" rel="noopener">Source de la liste</a></p>
<section id="essai" class="essai" data-deck="{e(json.dumps([[k, q] for k, (q, _) in enumerate(ordre)]))}">
<h2>Main d'essai</h2>
<p class="texte-libre">Pioche 7 cartes au hasard, touche celles à renvoyer sous ta pioche (le mulligan), puis pioche tour après tour. Rien n'est enregistré : c'est pour s'entraîner à garder une main.</p>
<p class="actions"><button type="button" data-essai="nouvelle">Piocher une main</button>
<button type="button" class="second" data-essai="mulligan" disabled>Garder cette main</button>
<button type="button" class="second" data-essai="piocher" disabled>Piocher une carte</button></p>
<p class="etat-essai" role="status"></p>
<ul class="main-essai"></ul>
<noscript><p>La main d'essai a besoin de JavaScript.</p></noscript>
</section>
<h2>Decklist</h2>
{groupes}<p class="note">Prix : version la moins chère de chaque carte, tendance Cardmarket du {date_fr(base["prix_du"])}{note}, hors frais de port.</p>
{donnees_page([c for _, c in ordre], base)}"""


# ---------- préparation de tournoi ----------

def court(d: dict) -> str:
    """Nom court d'une liste pour un en-tête de colonne : « SKY », « Standard », « Doug Rice »."""
    t = d["titre"].split(", liste ", 1)[-1]
    t = t[3:] if t.startswith("de ") else t[2:] if t.startswith("d'") else t
    return t[:1].upper() + t[1:]


def page_comparer(decks: list, base: dict) -> str:
    """Deux listes côte à côte : chiffres, cartes différentes, courbes à la même échelle.
    La page est écrite pour la paire par défaut (standard et SKY) ; assets/comparer.js refait
    les mêmes sections pour toute autre paire choisie dans le formulaire."""
    par_slug = {d["slug"]: d for d in decks}
    a, b = par_slug["leviathan-standard"], par_slug["leviathan-sky"]
    tous = sorted({c["cle"]: c for d in decks for _, c in d["liste"]}.values(), key=lambda c: c["cle"])
    indice = {c["cle"]: i for i, c in enumerate(tous)}
    qa, qb = ({c["cle"]: q for q, c in d["liste"]} for d in (a, b))
    cartes = {c["cle"]: c for d in (a, b) for _, c in d["liste"]}
    ecarts = sorted((k for k in cartes if qa.get(k, 0) != qb.get(k, 0)), key=lambda k: (qb.get(k, 0) - qa.get(k, 0), cartes[k]["nom"]))
    commun = sorted((k for k in cartes if qa.get(k, 0) == qb.get(k, 0)), key=lambda k: (cartes[k]["cout"], cartes[k]["nom"]))

    def bouton(k):
        return f'<button type="button" class="lien" data-i="{indice[k]}">{e(cartes[k]["nom"])}</button>'

    lignes = ""
    for k in ecarts:
        x, y = qa.get(k, 0), qb.get(k, 0)
        lignes += f'<tr><th scope="row">{bouton(k)}</th><td>{cartes[k]["cout"]}</td><td>{x or "–"}</td><td>{y or "–"}</td><td>{y - x:+d}</td></tr>'.replace("<td>-", "<td>−")

    def compte(d, test):
        return sum(q for q, c in d["liste"] if test(c))
    mesures = [("Personnages", lambda c: c["type"] == "Personnage"), ("Actions, chansons comprises", lambda c: c["type"] == "Action"),
               ("Chansons", lambda c: famille(c) == "Chanson"), ("Objets", lambda c: c["type"] == "Objet"), ("Lieux", lambda c: c["type"] == "Lieu"),
               ("Cartes encrables", lambda c: c["encrable"]), ("Cartes coûtant 1 ou 2", lambda c: c["cout"] <= 2)]
    chiffres = "".join(f'<tr><th scope="row">{n}</th><td>{compte(a, t)}</td><td>{compte(b, t)}</td></tr>' for n, t in mesures)
    chiffres += f'<tr><th scope="row">Prix du deck</th><td>{euros(a["prix"])}</td><td>{euros(b["prix"])}</td></tr>'
    haut = max(sum(q for q, c in d["liste"] if c["cout"] == k) for d in (a, b) for k in range(0, 12))
    partage = sum(min(qa.get(k, 0), qb.get(k, 0)) for k in cartes)
    dossier = {f[:-5]: nom for nom, pages in DOSSIERS.items() for f, _, _ in pages if f.endswith(".html")}
    listes = {d["slug"]: {"titre": d["titre"], "court": court(d), "prix": d["prix"], "dossier": dossier.get(d["slug"], ""),
                          "cartes": [[indice[c["cle"]], q] for q, c in d["liste"]]} for d in decks}
    menus = {nom: [[f, n] for f, n, _ in pages] for nom, pages in DOSSIERS.items()}

    def choix(nom, libelle, valeur):
        options = "".join(f'<option value="{d["slug"]}"{" selected" if d["slug"] == valeur else ""}>{e(d["titre"])}</option>' for d in decks)
        return f'<div class="champ"><label for="{nom}">{libelle}</label><select id="{nom}" name="{nom}">{options}</select></div>'
    return f"""<h1>Liste standard ou liste de SKY ?</h1>
<p class="chapo">Les deux listes partagent {partage} cartes sur 60. La standard a plus d'outils pour les parties longues, celle de SKY vise la régularité contre l'aggro.</p>
<form id="comparer" data-defaut="leviathan-standard leviathan-sky">{choix("a", "Première liste", a["slug"])}{choix("b", "Seconde liste", b["slug"])}
<button type="button" id="inverser" class="bouton">Inverser</button></form>
<div class="duo" id="avis-leviathan"><section><h2>Choisis la standard</h2><p>Si tu attends des parties longues. Photo de la famille Rivera donne du Lore chaque tour, Roller Bob remet tes pièces dans la pioche, et les quatre exemplaires du Coin déchiré fournissent les cartes.</p></section>
<section><h2>Choisis celle de SKY</h2><p>Si tu attends surtout des decks agressifs. Le lapin blanc aide en jouant second, et rien ne meule tes pièces. Un joueur du deck la juge plus régulière contre l'aggro, mais plus faible contre Detectives.</p></section></div>
<div id="comparaison">
<h2>Les cartes qui changent</h2>
<div class="tableau"><table class="comparatif"><thead><tr><th>Carte</th><th>Coût</th><th>Standard</th><th>SKY</th><th>Écart</th></tr></thead><tbody>{lignes}</tbody></table></div>
<h2>En chiffres</h2>
<div class="tableau"><table class="comparatif"><thead><tr><th></th><th>Standard</th><th>SKY</th></tr></thead><tbody>{chiffres}</tbody></table></div>
<div class="duo courbes">{courbe(a, haut, "Standard : cartes par coût")}{courbe(b, haut, "SKY : cartes par coût")}</div>
<h2>Le socle commun</h2>
<ul class="socle">{"".join(f"<li>{qa[k]} {bouton(k)}</li>" for k in commun)}</ul>
</div>
<p class="note" id="note-leviathan">Avis sur la liste de SKY : <a href="https://youtu.be/ww26lrepLMk" target="_blank" rel="noopener">analyse vidéo d'Inquir Avenue</a>. Aux Worlds, aucune des deux n'a un bilan positif contre Detectives : voir les <a href="matchups.html">matchups</a>.</p>
<script type="application/json" id="listes">{json_page({"listes": listes, "menus": menus})}</script>
{donnees_page(tous, base)}"""


def donnees_page(cartes: list, base: dict) -> str:
    return f'<script type="application/json" id="donnees">{json_page({"images": base["images"], "sets": base["sets"], "cartes": cartes})}</script>'


def page_pioche(decks: list, depart: list) -> str:
    donnees = {d["slug"]: [{"cle": c["cle"], "nom": c["nom"], "qte": q, "type": c["type"], "cout": c["cout"]}
                           for q, c in sorted(d["liste"], key=lambda x: x[1]["nom"])] for d in decks}
    options = "".join(f'<option value="{d["slug"]}">{e(d["titre"])}</option>' for d in decks)
    lignes = "".join(f"""<div class="champ carte-voulue"><label for="c{i}">Carte {i}</label><select id="c{i}" name="carte"></select></div>
<div class="champ"><label for="n{i}">Au moins</label><select id="n{i}" name="nombre"><option>1</option><option>2</option><option>3</option><option>4</option></select></div>""" for i in (1, 2, 3))
    return f"""<h1>Quelles chances de trouver tes cartes ?</h1>
<p class="chapo">Choisis jusqu'à trois cartes : le tableau donne la probabilité de les avoir toutes vues à chaque tour.</p>
<form id="pioche" data-depart='{e(json.dumps(depart))}'>
<div class="champ large"><label for="deck">Deck</label><select id="deck" name="deck">{options}</select></div>
{lignes}
<div class="champ large"><label for="plus">Cartes piochées en plus à chaque tour, dès le tour 2 (Rox, Crois-moi j'ai vu pire…)</label><select id="plus" name="plus"><option value="0">Aucune</option><option value="1">1 par tour</option><option value="2">2 par tour</option></select></div>
<div class="champ large cases"><label><input type="checkbox" name="mulligan" checked> Mulligan : renvoyer toutes les cartes sauf celles cherchées</label></div>
</form>
<p id="phrase" role="status"></p>
<div class="tableau"><table id="resultat"><thead><tr><th>Au début du</th><th>En jouant premier</th><th>En jouant second</th></tr></thead><tbody></tbody></table></div>
<noscript><p>Le calcul a besoin de JavaScript.</p></noscript>
<h2>Comment lire ces chiffres</h2>
<ul class="texte"><li>Le calcul est exact. Il compte la main de 7 cartes, le mulligan, puis la pioche de chaque tour. Le premier joueur ne pioche pas à son premier tour.</li>
<li>« Vue » ne veut pas dire « jouable » : l'encre, les cartes défaussées et celles prises par l'adversaire ne sont pas comptées.</li>
<li>Renvoyer toute ta main sauf les pièces du combo est un repère, pas un conseil. En vraie partie, une carte qui pioche vaut souvent la peine d'être gardée.</li></ul>
<script type="application/json" id="decks">{json_page(donnees)}</script>"""


def charger_journal(m: dict) -> list:
    """Journal trié du plus récent au plus ancien. Une faute de saisie à la main arrête la génération."""
    f = PRIVE / "journal.json"
    journal = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    connus = {x["id"] for x in m["matchups"]} | {"autre"}
    for n, x in enumerate(journal, 1):
        try:
            datetime.date.fromisoformat(x["date"])
            bon = x["adversaire"] in connus and x["liste"] in DECKS and x["parties"] and all(
                isinstance(y["premier"], bool) and isinstance(y["gagnee"], bool) for y in x["parties"])
        except (KeyError, TypeError, ValueError):
            bon = False
        if not bon:
            raise SystemExit(f"journal.json : match n° {n} invalide : {json.dumps(x, ensure_ascii=False)}")
    return sorted(reversed(journal), key=lambda x: x["date"], reverse=True)


def bilan(parties: list) -> str:
    g = sum(x["gagnee"] for x in parties)
    return f"{g}-{len(parties) - g}"


def fourchette(parties: list) -> tuple:
    """Intervalle de Wilson à 95 % : où se situe sans doute le vrai winrate, vu le nombre de parties."""
    n, z = len(parties), 1.96
    p = sum(x["gagnee"] for x in parties) / n
    centre, marge = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0, (centre - marge) / (1 + z * z / n)), min(1, (centre + marge) / (1 + z * z / n))


def ligne_stats(nom: str, parties: list) -> str:
    """Une ligne de tableau. nom est déjà du HTML."""
    if not parties:
        return f'<tr><th scope="row">{nom}</th><td>0</td><td>–</td><td>–</td><td>–</td></tr>'
    bas, haut = fourchette(parties)
    taux = sum(x["gagnee"] for x in parties) / len(parties)
    return (f'<tr><th scope="row">{nom}</th><td>{len(parties)}</td><td>{bilan(parties)}</td><td>{taux * 100:.0f}&nbsp;%</td>'
            f'<td><span class="plage" aria-hidden="true"><i style="left:{bas:.1%};width:{haut - bas:.1%}"></i><b style="left:{taux:.1%}"></b></span>'
            f'{bas * 100:.0f} à {haut * 100:.0f}&nbsp;%</td></tr>')


def page_journal(journal: list, m: dict, decks: list) -> str:
    if not journal:
        return """<h1>Journal de parties</h1>
<p class="chapo">Aucun match pour l'instant. Après le premier, cette page affichera les winrates par adversaire.</p>
<h2>Ajouter un match</h2>
<p>Dans le dossier du projet :</p>
<pre>python3 -I journal.py detectives 1G 2P 1G --liste leviathan-standard
python3 -I site.py</pre>
<p>1 ou 2 : jouer premier ou second. G ou P : partie gagnée ou perdue.</p>"""
    noms = {x["id"]: x["nom"] for x in m["matchups"]} | {"autre": "Autre deck"}
    titres = {d["slug"]: d["titre"] for d in decks}
    toutes = [y for x in journal for y in x["parties"]]
    gagnes = sum(2 * sum(y["gagnee"] for y in x["parties"]) > len(x["parties"]) for x in journal)

    def tableau(titre, lignes):
        return (f'<div class="tableau"><table class="comparatif stats"><thead><tr><th>{titre}</th><th>Parties</th><th>Bilan</th><th>Winrate</th>'
                f'<th>Fourchette probable</th></tr></thead><tbody>{lignes}</tbody></table></div>')

    par_adv = collections.defaultdict(list)
    for x in journal:
        par_adv[x["adversaire"]] += x["parties"]
    lignes = "".join(ligne_stats(e(noms[k]) if k == "autre" else f'<a href="matchups.html#{k}">{e(noms[k])}</a>', v)
                     for k, v in sorted(par_adv.items(), key=lambda x: (-len(x[1]), noms[x[0]])))
    ordre = ligne_stats("En jouant premier", [y for y in toutes if y["premier"]]) + ligne_stats("En jouant second", [y for y in toutes if not y["premier"]])
    jouees = [s for s in DECKS if any(x["liste"] == s for x in journal)]
    par_liste = "".join(ligne_stats(e(titres[s]), [y for x in journal if x["liste"] == s for y in x["parties"]]) for s in jouees)
    section_liste = f"<h2>Par liste</h2>{tableau('Liste', par_liste)}" if len(jouees) > 1 else ""
    historique = ""
    for x in journal:
        detail = ", ".join(("gagnée" if y["gagnee"] else "perdue") + (" en premier" if y["premier"] else " en second") for y in x["parties"])
        infos = ", ".join(filter(None, [date_fr(x["date"]), x.get("contexte"), titres[x["liste"]]]))
        note = f'<p>{e(x["note"])}</p>' if x.get("note") else ""
        historique += (f'<li><strong>{bilan(x["parties"])} contre {e(noms[x["adversaire"]])}</strong><span class="info">{e(infos)}</span>'
                       f'<span class="info">Parties : {detail}</span>{note}</li>')
    return f"""<h1>Journal de parties</h1>
<dl class="chiffres ligne"><div><dt>Matchs gagnés</dt><dd>{gagnes} sur {len(journal)}</dd></div><div><dt>Parties gagnées</dt><dd>{sum(y["gagnee"] for y in toutes)} sur {len(toutes)}</dd></div></dl>
<h2>Par adversaire</h2>
{tableau("Adversaire", lignes)}
<p class="note">La fourchette probable dit où se situe le vrai winrate, avec 95 % de confiance. Tant qu'elle est large, il est trop tôt pour conclure.</p>
<h2>Selon l'ordre de jeu</h2>
{tableau("Ordre", ordre)}
{section_liste}
<h2>Tous les matchs</h2>
<ul class="historique">{historique}</ul>"""


def liens_cartes(base: dict, fichier: str) -> tuple:
    """{Nom anglais|libellé} devient un bouton qui ouvre la carte. Renvoie (fonction pour re.sub, cartes citées)."""
    par_cle, citees = {c["cle"]: c for c in base["cartes"]}, []

    def lien(trouve):
        nom, _, libelle = trouve[1].partition("|")
        c = par_cle.get(cle(nom))
        if not c:
            raise SystemExit(f"{fichier} : carte inconnue : {nom}")
        if c not in citees:
            citees.append(c)
        # un vrai <button> ne se coupe jamais en fin de ligne et troue la phrase : même rôle, clavier dans site.js
        return f'<span role="button" tabindex="0" class="lien" data-i="{citees.index(c)}">{e(libelle or c["nom"])}</span>'

    return lien, citees


def liens_termes(fichier: str):
    """[[terme]] ou [[terme|libellé]] devient un lien vers sa définition dans l'encyclopédie, avec la définition au survol."""
    doc = json.loads((ASSETS / "encyclopedie.json").read_text(encoding="utf-8"))
    index = {cle(t["terme"]): (cle(t["terme"]), t["def"]) for f in doc["familles"] for t in f["termes"]}
    index |= {cle(m["nom"]): (cle(m["nom"]), m["definition"]) for m in json.loads((ASSETS / "mots-cles.json").read_text(encoding="utf-8"))}

    def lien(trouve):
        terme, _, libelle = trouve[1].partition("|")
        if cle(terme) not in index:
            raise SystemExit(f"{fichier} : terme absent de l'encyclopédie : {terme}")
        ancre, definition = index[cle(terme)]
        return f'<a class="mot" href="encyclopedie.html#t-{ancre}" title="{e(definition)}">{e(libelle or terme)}</a>'
    return lien


def rendre(base: dict, source: str, texte: str | None = None) -> tuple:
    """(HTML, cartes citées) : {Nom anglais|libellé} devient un lien vers la carte, <!--image:Nom anglais--> son visuel, [[terme]] un lien vers l'encyclopédie."""
    lien, citees = liens_cartes(base, source)
    corps = re.sub(r"\[\[([^\]]+)\]\]", liens_termes(source), texte if texte is not None else (ASSETS / source).read_text(encoding="utf-8"))
    images = {c["cle"]: base["images"] + c["imp"][0]["mini"] for c in base["cartes"]}

    def image(x):   # le nom de la carte, juste à côté, ouvre la même fiche : l'image ne se répète ni au clavier ni au lecteur d'écran
        rang = re.search(r'data-i="(\d+)"', lien(x))[1]
        return (f'<button type="button" class="carte" data-i="{rang}" tabindex="-1" aria-hidden="true"'
                + f'><img src="{e(images[cle(x[1])])}" alt="" width="367" height="512" loading="lazy" decoding="async"></button>')

    corps = re.sub(r"<!--image:([^>]+?)-->", image, corps)
    return re.sub(r"\{([^}]+)\}", lien, corps), citees


def bloc_encrables(slug: str, base: dict) -> str:
    """<!--encrables:<deck>--> d'un guide : schéma de la réserve d'encre (un hexagone par carte, pleins = encrables) et cartes jamais encrables en images (calculé)."""
    d = charger_deck(slug, base)
    jamais = [(q, c) for q, c in d["liste"] if not c["encrable"]]
    n, total, par_ligne = d["encrables"], d["total"], 16
    trace = "M8 0 15 4V12L8 16 1 12V4Z"
    hexas = "".join(f'<path class="{"plein" if k < n else "vide"}" d="{trace}" transform="translate({(k % par_ligne) * 16 + (k // par_ligne % 2) * 8 + 1} {k // par_ligne * 14 + 1})"/>' for k in range(total))
    haut = (total - 1) // par_ligne * 14 + 18
    en_main = f"{7 * n / total:.1f}".replace(".", ",")
    schema = (f'<figure class="schema-encre"><svg viewBox="0 0 {par_ligne * 16 + 10} {haut}" role="img" aria-label="{n} cartes encrables sur {total}">{hexas}</svg>'
              f'<figcaption><strong>{n} cartes sur {total}</strong> peuvent aller dans l\'encre : {en_main} sur tes 7 cartes de départ, en moyenne. '
              f'<span class="info">Compté sur <a href="{slug}.html">{e(d["titre"])}</a>.</span></figcaption></figure>')
    if not jamais:
        return f'<div class="encrables">{schema}</div>'
    cartes = "".join(f'<li><!--image:{c["en"]}--><span><b>{q}</b> × {{{c["en"]}|{c["nom"].split(" - ")[0]}}}</span></li>' for q, c in jamais)
    return f'<div class="encrables">{schema}<div><h3>Jamais dans l\'encre</h3><ul class="jamais-encre">{cartes}</ul></div></div>'


LISTES_NOMS = {"detectives": "Detectives", "circle": "Circle of Life", "evasif": "Émeraude/Acier", "princesses": "Ambre/Émeraude aggro",
               "amethyste-acier": "Améthyste/Acier", "ambre-amethyste": "Ambre/Améthyste", "leviathan": "Rubis/Émeraude", "retro": "Rétro", "ambre-acier": "Ambre/Acier"}


def en_liste(x: list) -> str:
    return " et ".join([", ".join(x[:-1]), x[-1]] if len(x) > 1 else x)


def bloc_listes(slug: str, base: dict) -> str:
    """<!--listes:<deck>--> d'un guide : cartes qui montent et qui baissent entre deux tournois, et résultats par carte (assets/listes.json,
    écrit par comparer_listes.py). Tout est calculé : un nouveau relevé ne laisse aucune phrase périmée."""
    releve = json.loads((ASSETS / "listes.json").read_text(encoding="utf-8"))
    d, (a, b) = releve["decks"][slug], releve["tournois"]
    if "cartes" not in d:
        return '<p class="texte-libre">Pas assez de listes publiées aux deux derniers grands tournois pour comparer sans se tromper.</p>'
    noms = {c["en"]: c["nom"] for c in base["cartes"]}
    lien = lambda c: f"{{{c}|{noms[c]}}}"
    (na, nb), total = d["listes"], lambda v: (v[0] or 0, v[1] or 0)
    ecart = lambda x: total(x[1])[1] - total(x[1])[0]
    tri = sorted(d["cartes"].items(), key=lambda x: (-ecart(x), x[0]))
    montent, baissent = [x for x in tri if ecart(x) >= 10][:6], [x for x in tri[::-1] if ecart(x) <= -10][:4]
    choix = montent + baissent
    inconnu = any(None in v for _, v in choix)

    def case(v, autre):
        if v is None:
            return "<td>hors top 150</td>"
        return f"<td><strong>{v} %</strong></td>" if autre is not None and v > autre else f"<td>{v} %</td>"
    lignes = "".join(f'<tr><th scope="row">{lien(c)}</th>{case(v[0], v[1])}{case(v[1], v[0])}</tr>\n' for c, v in choix)
    socle = [c for c, v in d["cartes"].items() if None not in v and min(v) >= 90]
    n, k = d["listes30"], d["finales30"]
    assez = [(c, p, t) for c, (p, t) in d["resultats"].items() if 10 <= p <= 80 and c in noms]
    fortes = sorted([x for x in assez if x[2] >= 1.4 and k * x[1] * x[2] / 100 >= 4.95], key=lambda x: -x[2])[:3]
    faibles = sorted([x for x in assez if x[2] <= .7 and k * x[1] / 100 >= 5], key=lambda x: x[2])[:2]
    taux = lambda x: f"{lien(x[0])} ({100 * k / n * x[2]:.0f} %)"
    moyenne = f"{100 * k / n:.1f}".replace(".", ",")
    if fortes or faibles:
        resultat = (f"sur {n} listes des 30 derniers jours, {moyenne} % atteignent une phase finale."
                    + (f" C'est plus avec {en_liste([taux(x) for x in fortes])}." if fortes else "") + (f" C'est moins avec {en_liste([taux(x) for x in faibles])}." if faibles else ""))
    else:
        resultat = f"sur {n} listes des 30 derniers jours, {moyenne} % atteignent une phase finale, et aucune carte ne s'en écarte assez nettement pour conclure."
    petit = f" {a['nom']} ne compte que {na} listes : une seule de plus déplace un chiffre d'environ {100 / na:.0f} points." if na < 50 else ""
    puces = ([f"<li><strong>Ce qui ne bouge pas</strong> : {'une carte est' if len(socle) == 1 else f'{len(socle)} cartes sont'} dans au moins neuf listes sur dix aux deux tournois : {en_liste([lien(c) for c in socle])}.</li>"] if socle else [])
    puces += [f"<li><strong>Populaire ne veut pas dire gagnant</strong> : {resultat}</li>",
              f"<li><strong>Une piste, pas une preuve</strong> : ces résultats ne comptent que {k} phases finales, et les joueurs des deux tournois ne sont pas les mêmes.{petit}</li>"]
    return (f'<p class="texte-libre">{na} listes {LISTES_NOMS[slug]} au DLC de {a["nom"]} ({date_fr(a["date"])}), {nb} à {b["nom"]} ({date_fr(b["date"])}) : la part de celles qui jouent chaque carte, au moins en un exemplaire.</p>\n'
            f'<div class="tableau"><table class="comparatif"><thead><tr><th>Carte</th><th>{a["nom"]}</th><th>{b["nom"]}</th></tr></thead><tbody>\n{lignes}</tbody></table></div>\n'
            + ("<p class=\"note\">« Hors top 150 » : la carte n'est pas parmi les 150 plus jouées du tournoi, tous decks confondus. Sa part exacte n'est pas connue.</p>\n" if inconnu else "")
            + f'<details class="replie"><summary>{"Ce qui ne bouge pas, et les" if socle else "Les"} limites de ces chiffres</summary>\n<ul class="texte">\n{chr(10).join(puces)}\n</ul>\n<p class="note">'
            f'Listes publiées sur Lorcanahunter pour <a href="{a["url"]}" target="_blank" rel="noopener">{a["nom"]}</a> et <a href="{b["url"]}" target="_blank" rel="noopener">{b["nom"]}</a> ; '
            f'résultats par carte sur la <a href="https://lorcanahunter.com/archetype/{d["archetype"]}" target="_blank" rel="noopener">page du deck</a>. Relevé du {date_fr(releve["releve"])}.</p></details>')


def replier_fin(texte: str, source: str) -> str:
    """Fin d'un guide : commentaires du dernier grand tournoi et sources sous un volet (<details>, sans JavaScript). Tableaux et titres restent visibles."""
    texte, n = re.subn(r'(<h2 id="(?:tampa|tournois)">(?:(?!<h2).)*?</table></div>\n)(<ul class="texte">.*?</ul>\n(?:<p class="note">.*?</p>\n)?)',
                       r'\1<details class="replie"><summary>Le détail des listes et des résultats</summary>\n\2</details>\n', texte, flags=re.S)
    texte, m = re.subn(r'(<h2>Sources</h2>\n)(<ul class="texte">.*?</ul>)',
                       lambda x: f'{x[1]}<details class="replie"><summary>Voir les {x[2].count("<li>")} sources</summary>\n{x[2]}</details>', texte, flags=re.S)
    if (n, m) != (1, 1):
        sys.exit(f"{source} : section du tournoi ou des sources introuvable ({n}, {m}), rien à replier")
    return texte


MAJ = re.compile(r"\A<!--maj:(\d{4}-\d{2}-\d{2})\|([^>]+)-->\n")   # 1re ligne d'un guide : jour où ses conseils ont changé, dernier grand tournoi pris en compte


def date_guide(source: str) -> tuple:
    """(date, tournoi) écrits en tête du guide. À la main : la date du fichier change aussi pour une faute corrigée."""
    x = MAJ.match((ASSETS / source).read_text(encoding="utf-8")) or sys.exit(f"{source} : première ligne attendue : <!--maj:AAAA-MM-JJ|le dernier grand tournoi-->")
    datetime.date.fromisoformat(x[1])
    return x[1], x[2]


def ligne_maj(jour: str, tournoi: str, chiffres: bool) -> str:
    """« Mis à jour le… » en haut d'un guide ; chiffres : la page affiche aussi des pourcentages de duels.json, qui ont leur propre date."""
    doc = json.loads((ASSETS / "duels.json").read_text(encoding="utf-8"))
    ligne = f" Les chiffres des matchups viennent des parties en ligne du {date_fr(doc['debut'])} au {date_fr(doc['releve'])}." if chiffres else ""
    return f'<p class="note maj">Conseils mis à jour le <strong>{date_age(jour, 28)}</strong>, après {e(tournoi)}.{ligne}</p>'


def en_bref(a: str, base: dict) -> str:
    """Le haut d'un guide : l'emblème, le plan, et les deux duels à connaître, tirés de duels.json (jamais écrits à la main)."""
    plan, cle_, liste = EN_BREF[a]
    fiches = {frozenset((f["a"], f["b"])): f'duel-{f["a"]}-{f["b"]}.html' for f in lire_fiches()}
    duels = sorted((round(v[0]), b) for (d, b), v in DUELS["mesures"].items() if d == a and frozenset((a, b)) in fiches)
    if not duels:                                               # deck sans fiche de duel : le tableau de son guide
        duels, fiches = sorted((round(v[0]), b) for (d, b), v in DUELS["mesures"].items() if d == a and b in GUIDES), {frozenset((a, b)): "#matchups" for b in GUIDES}
    lien = lambda x: f'<a href="{fiches[frozenset((a, x[1]))]}">{e(DUELS["noms"][x[1]])}</a>, {x[0]} % en ligne'
    return (f'<aside class="en-bref" aria-label="Le deck en bref">{embleme_du_deck(a, 150)}<div><p class="plan">{e(plan)}</p>'
            f'<dl><div><dt>La clé</dt><dd>{e(cle_)}</dd></div><div><dt>Meilleur duel</dt><dd>{lien(duels[-1])}</dd></div><div><dt>Pire duel</dt><dd>{lien(duels[0])}</dd></div>'
            f'<div><dt>Pour commencer</dt><dd><a href="{liste}.html">{e(re.sub("^l", "L", charger_deck(liste, base)["titre"].split(", ", 1)[-1]))}</a></dd></div></dl>'
            f'</div></aside>\n')


def page_guide(base: dict, source: str = "guide-corps.html", archetype: str = "") -> str:
    """assets/<source> est déjà du HTML : seuls les liens vers les cartes {…} et vers l'encyclopédie [[…]] sont remplacés.
    archetype : identifiant de meta.json ; ses replays (assets/replays.json) s'ajoutent avant les sources."""
    texte = re.sub(r"<!--encrables:([a-z0-9-]+)-->", lambda x: bloc_encrables(x[1], base), MAJ.sub("", (ASSETS / source).read_text(encoding="utf-8")))
    actions = re.search(r'<p class="actions">.*?</p>\n', texte, re.S) or sys.exit(f"{source} : barre d'ancres absente")
    texte = texte[:actions.end()] + ligne_maj(*date_guide(source), archetype in EN_BREF) + "\n" + (en_bref(archetype, base) if archetype in EN_BREF else "") + texte[actions.end():]
    texte = re.sub(r"<!--listes:([a-z-]+)-->", lambda x: bloc_listes(x[1], base), texte)
    texte = replier_fin(re.sub(r"<!--duels:([a-z-]+)-->", lambda x: resume_duels(x[1]), texte), source)
    if 'id="matchups"' in texte:
        i = texte.index('id="matchups"')
        j = texte.index("</table>", i)
        k = texte.index("</p>", j) + 4                          # la légende suit la note du tableau
        texte = texte[:i] + re.sub(r'(<tr><th scope="row">.*?</th><td>(.*?)</td><td>)(.*?)(?=</td></tr>)', lambda x: x[1] + PREUVE.sub("", x[3]) + preuve_ligne(x[3], source, archetype, x[2]), texte[i:j], flags=re.S) + texte[j:k] + "\n" + LEGENDE_PREUVE + liens_fiches(archetype) + texte[k:]
    corps, citees = rendre(base, source, texte)
    if archetype:
        siens = [x for x in lire_replays() if archetype in x["decks"]]
        if siens:
            bloc = (f'<h2 id="replays">Le voir jouer</h2>\n<p class="texte-libre">Des parties filmées où ce deck est joué : matchs de tournoi d\'abord, puis parties commentées. '
                    f'Toutes les vidéos : <a href="replays.html?deck={e(archetype)}">les replays de parties</a>.</p>\n'
                    f'<ul class="replays compacts">{"".join(carte_replay(x) for x in trier_replays(siens)[:6])}</ul>\n')
            corps = corps.replace("<h2>Sources</h2>", bloc + "<h2>Sources</h2>", 1) if "<h2>Sources</h2>" in corps else corps + bloc
        if payants := bloc_metafy(archetype):
            corps = corps.replace("<h2>Sources</h2>", payants + "<h2>Sources</h2>", 1) if "<h2>Sources</h2>" in corps else corps + payants
    return f"{corps}\n<!--proposer:Une erreur dans ce guide, ou un conseil à ajouter ?-->\n{donnees_page(citees, base)}"


def bloc_metafy(archetype: str) -> str:
    """Guides payants d'autres joueurs (assets/metafy.json) : un lien et ce que leur page publique annonce, jamais leur contenu."""
    ids = {a["id"] for a in json.loads((ASSETS / "meta.json").read_text(encoding="utf-8"))["archetypes"]}
    liste = json.loads((ASSETS / "metafy.json").read_text(encoding="utf-8"))["guides"]
    for x in liste:
        if x["deck"] not in ids:
            raise SystemExit(f"metafy.json : archétype inconnu {x['deck']} ({x['titre']})")
        if not re.fullmatch(r"https://metafy\.gg/guides/view/[\w/-]+", x["url"]):      # ni « ? » ni « # » : aucun lien de parrainage
            raise SystemExit(f"metafy.json : adresse inattendue : {x['url']}")
    liens = "".join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["titre"])}</a> <span class="info">payant, {"en français" if x["langue"] == "fr" else "en anglais"}</span>'
                    f'<span>Par {e(x["auteur"])}, mis à jour le {date_fr(x["maj"])}. {e(x["quoi"])}</span></li>' for x in liste if x["deck"] == archetype)
    return (f'<h2 id="metafy">Aller plus loin avec un guide payant</h2>\n<p class="texte-libre">Des joueurs vendent leur propre guide de ce deck sur Metafy. '
            f'19 Lore ne touche rien sur ces ventes, et notre guide reste gratuit et complet sans eux.</p>\n<ul class="liens">{liens}</ul>\n') if liens else ""


def lire_replays() -> list:
    """assets/replays.json, contrôlé : archétypes connus de meta.json, adresses YouTube ou Twitch."""
    ids = {a["id"] for a in json.loads((ASSETS / "meta.json").read_text(encoding="utf-8"))["archetypes"]}
    liste = json.loads((ASSETS / "replays.json").read_text(encoding="utf-8"))["replays"]
    for x in liste:
        if set(x["decks"]) - ids:
            raise SystemExit(f"replays.json : archétype inconnu {set(x['decks']) - ids} ({x['titre']})")
        if not re.match(r"https://(www\.youtube\.com/watch\?v=[\w-]{11}|www\.twitch\.tv/videos/\d+)", x["url"]):
            raise SystemExit(f"replays.json : adresse inattendue : {x['url']}")
        if x["type"] not in ("tournoi", "test"):
            raise SystemExit(f"replays.json : type inconnu : {x['type']}")
    return liste


def trier_replays(liste: list) -> list:
    """Matchs de tournoi d'abord, puis les plus récents."""
    return sorted(liste, key=lambda x: (x["type"] != "tournoi", [-int(n) for n in x["date"].split("-")]))


def carte_replay(x: dict) -> str:
    """Une vidéo : vignette (YouTube) ou pastille Twitch, titre, chaîne, date, langue, decks."""
    yt = re.search(r"v=([\w-]{11})", x["url"])
    vignette = (f'<img src="https://i.ytimg.com/vi/{yt[1]}/mqdefault.jpg" alt="" loading="lazy" decoding="async" width="320" height="180">'
                if yt else '<span class="plateforme">Twitch</span>')
    langue = "en français" if x["langue"] == "fr" else "en anglais"
    note = f' <span class="info">{e(x["note"])}</span>' if x.get("note") else ""
    return (f'<li class="replay" data-decks="{e(" ".join(x["decks"]))}"><a href="{e(x["url"])}" target="_blank" rel="noopener">'
            f'<span class="vignette">{vignette}<span class="duree">{e(x["duree"])}</span></span>'
            f'<span class="titre">{e(x["titre"])}</span></a>'
            f'<span class="info">{e(x["chaine"])}, {date_fr(x["date"])}, {langue}</span>'
            f'<span class="quoi">{e(x["quoi"])}{note}</span>'
            + (f'<span class="info">Proposé par {e(x["propose"])}</span>' if x.get("propose") else "") + '</li>')


def page_replays(meta: dict) -> str:
    """Toutes les vidéos de parties, en deux groupes, avec un filtre par deck (assets/replays.js)."""
    liste = trier_replays(lire_replays())
    noms = {a["id"]: a for a in meta["archetypes"]}
    compte = collections.Counter(d for x in liste for d in x["decks"])
    filtres = "".join(f'<button type="button" data-deck="{e(i)}" aria-pressed="false">{e(noms[i]["nom"])} ({n})</button>'
                      for i, n in sorted(compte.items(), key=lambda t: -t[1]))
    groupes = ""
    for t, titre in (("tournoi", "Matchs de tournoi"), ("test", "Parties commentées et tests")):
        x = [r for r in liste if r["type"] == t]
        groupes += f'<h2 id="{t}">{titre}</h2>\n<ul class="replays compacts">{"".join(carte_replay(r) for r in x)}</ul>\n'
    releve = json.loads((ASSETS / "replays.json").read_text(encoding="utf-8"))["releve"]
    return f"""<h1>Replays de parties Disney Lorcana</h1>
<p class="chapo">Voir jouer les decks du méta : finales de tournoi, matchs commentés et parties de test, sur YouTube et Twitch.</p>
<p class="texte-libre">{len(liste)} vidéos publiques, relevées le {date_fr(releve)}. Choisis un deck pour ne garder que ses parties ; chaque guide montre aussi les siennes. Les vidéos s'ouvrent sur YouTube ou Twitch. Peu de temps ? Va droit aux <a href="a-revoir.html">coups à revoir</a>.</p>
<div class="filtre-replays" role="group" aria-label="Filtrer par deck"><button type="button" data-deck="" aria-pressed="true">Tous ({len(liste)})</button>{filtres}</div>
<p class="etat-replays" role="status"></p>
{groupes}<p class="note">Les rediffusions Twitch disparaissent au bout de quelques semaines ; les vidéos YouTube restent en ligne tant que leur chaîne les garde.</p>
<!--proposer:Tu as filmé une partie, ou repéré un bon replay ?-->"""


def horodatage(s: int) -> str:
    h, m = s // 3600, s % 3600 // 60
    return (f"{h} h {m:02d} min" if h else f"{m} min") + f" {s % 60:02d} s"


def picto(nom: str) -> str:
    """Icône Phosphor posée dans la page ; décorative, le texte à côté dit la même chose."""
    return f'<svg class="picto" viewBox="0 0 256 256" aria-hidden="true">{PICTOS[nom]}</svg>'


def page_a_revoir(base: dict) -> str:
    """Les grands moments (assets/moments.json) : situation, coup, leçon, et un lien YouTube à la seconde exacte. Aucune image de la diffusion, sauf la vignette YouTube."""
    doc = json.loads((ASSETS / "moments.json").read_text(encoding="utf-8"))
    blocs = []
    for x in doc["moments"]:
        if not re.fullmatch(r"[\w-]{11}", x["video"]) or not all(isinstance(x[k], int) for k in ("debut", "fin")) or not 0 < x["fin"] - x["debut"] <= 120:
            raise SystemExit(f"moments.json : vidéo, début ou fin inattendus ({x['id']})")
        langue = "en français" if x["langue"] == "fr" else "en anglais"
        blocs.append(f'''<article class="moment" id="{e(x["id"])}" data-video="{x["video"]}" data-debut="{x["debut"]}" data-fin="{x["fin"]}" data-chaine="{e(x["chaine"])}">
<a class="vignette-moment" href="https://www.youtube.com/watch?v={x["video"]}&amp;t={x["debut"]}s" target="_blank" rel="noopener"><img src="https://i.ytimg.com/vi/{x["video"]}/mqdefault.jpg" alt="" loading="lazy" decoding="async" width="320" height="180"><span>Voir à {horodatage(x["debut"])}</span></a>
<div><h2>{e(x["titre"])}</h2>
<p class="info">{e(x["tournoi"])}, {date_fr(x["date"])}<br>{e(x["affiche"])}</p>
<p class="situation">{x["situation"]}</p>
<p>{x["coup"]}</p>
<p><strong>À retenir :</strong> {x["retenir"]}</p>
<p class="info">Vidéo de {e(x["chaine"])}, commentée {langue}.</p></div></article>''')
    corps, citees = rendre(base, "moments.json", "\n".join(blocs))
    moments, duree = doc["moments"], sum(x["fin"] - x["debut"] for x in doc["moments"])
    chapitres = "".join(f'<li><button type="button" data-moment="{e(x["id"])}"><strong>{e(x["titre"])}</strong><span>{e(x["tournoi"])}</span></button></li>' for x in moments)
    best_of = f"""<section class="best-of" id="best-of" aria-labelledby="best-of-titre" data-js>
<div class="ecran" id="ecran"><img src="https://i.ytimg.com/vi/{moments[0]["video"]}/hqdefault.jpg" alt="" width="480" height="360"><button type="button" id="lancer">{picto("play-circle")}<span>Lancer le best of</span></button></div>
<div class="regie"><h2 id="best-of-titre">Le best of</h2>
<p id="best-of-texte">{len(moments)} moments à la suite, {round(duree / 60)} minutes. Le lecteur YouTube se charge quand tu appuies.</p>
<ol>{chapitres}</ol>
<p class="telecommande"><button type="button" class="second" id="avant" disabled>{picto("skip-back")}Précédent</button><button type="button" class="second" id="apres" disabled>Suivant{picto("skip-forward")}</button></p></div></section>"""
    return f"""<h1>À revoir</h1>
<p class="chapo">Les coups qui ont fait basculer de grands matchs, expliqués en français, avec la vidéo ouverte à la bonne seconde.</p>
{best_of}
{corps}
<p class="note">Moments choisis et vérifiés sur les vidéos le {date_fr(doc["releve"])}. Elles appartiennent à leurs chaînes et restent sur YouTube : rien n'est copié ici. Pour les matchs entiers : <a href="replays.html">les replays de parties</a>.</p>
<!--proposer:Tu as vu un coup qui mérite sa place ici ?-->
{donnees_page(citees, base)}"""


def episodes_podcast() -> list:
    """Épisodes de assets/podcast.json, du plus récent au plus ancien, avec leur MP3 s'il existe (fait par podcast.py)."""
    eps = sorted(json.loads((ASSETS / "podcast.json").read_text(encoding="utf-8"))["episodes"], key=lambda x: x["date"], reverse=True)[:PODCAST_GARDES]
    for x in eps:
        for c in ("id", "date", "titre", "resume", "chapitres", "sources"):
            if c not in x:
                raise SystemExit(f"podcast.json : champ {c} manquant dans l'épisode {x.get('id')}")
        info = DOCS / "podcast" / f"{x['id']}.json"
        x["audio"] = json.loads(info.read_text(encoding="utf-8")) if info.exists() and info.with_suffix(".mp3").exists() else None
        if x["audio"] and len(x["audio"]["debuts"]) != len(x["chapitres"]):
            raise SystemExit(f"podcast : {x['id']} a changé de chapitres depuis son MP3 : python3 -I podcast.py --refaire {x['id']}")
    return eps


def minutes(s: float) -> str:
    s = int(s)
    return f"{s // 60}:{s % 60:02d}"


def replique(t: str) -> str:
    """Un paragraphe du podcast : « Jessica : … » affiche le nom de l'animateur en gras."""
    m = re.match(r"^(Jessica|Nicolas|Pierre) : ", t)
    return f"<p><strong>{m.group(1)}</strong> : {e(t[m.end():])}</p>" if m else f"<p>{e(t)}</p>"


def page_podcast() -> str:
    """Le résumé audio des vidéos de la semaine : lecteur, chapitres, texte et sources (assets/podcast.js)."""
    blocs = ""
    for n, x in enumerate(episodes_podcast()):
        a = x["audio"]
        if a:
            chap = "".join(f'<li><button type="button" class="saut" data-debut="{d}"><span class="minute">{minutes(d)}</span> {e(c["titre"])}</button></li>'
                           for c, d in zip(x["chapitres"], a["debuts"]))
            lecteur = (f'<audio controls preload="{"metadata" if n == 0 else "none"}" src="podcast/{e(x["id"])}.mp3" data-titre="{e(x["titre"])}" data-date="{date_fr(x["date"])}"></audio>'
                       f'<div class="reglages-podcast"><span>{minutes(a["duree"])} · {f"{a['octets'] / 1e6:.1f}".replace(".", ",")} Mo</span>'
                       f'<button type="button" class="vitesse" aria-label="Vitesse de lecture">Vitesse 1×</button>'
                       f'<a href="podcast/{e(x["id"])}.mp3" download>Télécharger le MP3</a></div>'
                       f'<h3>Chapitres</h3><ol class="chapitres-podcast">{chap}</ol>')
        else:
            lecteur = '<p class="note">Le son de cet épisode n\'est pas encore prêt : son texte est ci-dessous.</p>'
        texte = "".join(f'<h4>{e(c["titre"])}</h4>' + "".join(replique(t) for t in c["texte"]) for c in x["chapitres"])
        sources = "".join(f'<li><a href="https://www.youtube.com/watch?v={e(v["id"])}">{e(v["titre"])}</a> <span class="chaine">{e(v["chaine"])}</span></li>' for v in x["sources"])
        blocs += (f'<article class="episode" id="ep-{e(x["id"])}"><h2><span class="date-ep">{date_fr(x["date"])}</span> {e(x["titre"])}</h2>'
                  f'<p>{e(x["resume"])}</p>{lecteur}'
                  f'<details><summary>Lire le texte de l\'épisode</summary><div class="texte-ep">{texte}</div></details>'
                  f'<h3>Les vidéos résumées</h3><ul class="sources-podcast">{sources}</ul></article>\n')
    return f"""<h1>Le podcast</h1>
<p class="chapo">L'Encre du lundi : les dernières vidéos Lorcana résumées en un épisode de quelques minutes, à écouter en voiture.</p>
<p class="texte-libre">Chaque semaine, les vidéos récentes (tournois, méta, conseils de jeu) sont résumées en français, avec le lien vers chacune. La voix est une voix de synthèse. Les commandes de la voiture et de l'écran verrouillé marchent : avancer ou reculer de 15 secondes, pause.</p>
<p class="texte-libre">Pour recevoir chaque épisode tout seul, abonne-toi au flux <a href="podcast.xml">podcast.xml</a> dans ton appli de podcast (AntennaPod, Pocket Casts : « Ajouter un podcast par adresse »). Adresse : <code>{ADRESSE}podcast.xml</code></p>
{blocs or '<p>Pas encore d\'épisode.</p>'}<p class="note">Les {PODCAST_GARDES} derniers épisodes restent en ligne. Les résumés reprennent ce que disent les vidéos, sans rien des guides payants ; regarde les vidéos pour le détail.</p>"""


def flux_podcast() -> str:
    """Flux RSS des épisodes qui ont leur MP3, pour les applis de podcast."""
    def rfc(iso):
        d = datetime.date.fromisoformat(iso)
        return f"{('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')[d.weekday()]}, {d.day:02d} {('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')[d.month - 1]} {d.year} 08:00:00 +0100"
    items = ""
    for x in episodes_podcast():
        a = x["audio"]
        if not a:
            continue
        notes = e(x["resume"]) + "&lt;br&gt;&lt;br&gt;" + "&lt;br&gt;".join(f"{minutes(d)} {e(c['titre'])}" for c, d in zip(x["chapitres"], a["debuts"])) \
            + "&lt;br&gt;&lt;br&gt;Vidéos : " + " ; ".join(f"{e(v['chaine'])}, {e(v['titre'])}" for v in x["sources"])
        items += f"""  <item>
   <title>{e(x["titre"])}</title>
   <guid isPermaLink="false">lorcana-podcast-{e(x["id"])}</guid>
   <pubDate>{rfc(x["date"])}</pubDate>
   <link>{ADRESSE}podcast.html#ep-{e(x["id"])}</link>
   <description>{notes}</description>
   <enclosure url="{ADRESSE}podcast/{e(x["id"])}.mp3" length="{a["octets"]}" type="audio/mpeg"/>
   <itunes:duration>{a["duree"]}</itunes:duration>
   <itunes:explicit>false</itunes:explicit>
  </item>
"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
 <channel>
  <title>L'Encre du lundi (Lorcana)</title>
  <link>{ADRESSE}podcast.html</link>
  <language>fr</language>
  <description>Les dernières vidéos Disney Lorcana résumées en français, chaque semaine : tournois, méta, conseils de jeu.</description>
  <itunes:image href="{ADRESSE}icone-512.png"/>
  <itunes:category text="Leisure"><itunes:category text="Games"/></itunes:category>
  <itunes:explicit>false</itunes:explicit>
{items} </channel>
</rss>
"""


def page_matchups(m: dict, base: dict, journal: list, meta_doc: dict) -> str:
    """Textes de assets/matchups.json."""
    lien, citees = liens_cartes(base, "matchups.json")

    def texte(t):
        return "".join(re.sub(r"^\{(.+)\}$", lien, x) if x.startswith("{") else e(x) for x in re.split(r"(\{[^}]+\})", t))

    perso = collections.defaultdict(list)
    for x in journal:
        perso[x["adversaire"]] += x["parties"]

    def mien(i):
        return f"<td>{bilan(perso[i]) if perso[i] else '–'}</td>" if journal else ""

    def bloc(titre, points):
        return f"<h3>{titre}</h3><ul>{''.join(f'<li>{texte(x)}</li>' for x in points)}</ul>" if points else ""

    archetypes = {a["id"]: a for a in meta_doc["archetypes"]}
    for x in m["matchups"]:
        if x.get("archetype") and x["archetype"] not in archetypes:
            raise SystemExit(f"matchups.json : archétype inconnu dans meta.json : {x['archetype']}")
    # Le plus joué d'abord : c'est l'adversaire qu'on a le plus de chances de croiser. Sans part mesurée : à la fin.
    parts, source = parts_decks(meta_doc), meta_doc["parts"]
    liste = sorted(m["matchups"], key=lambda x: -parts.get(x.get("archetype"), 0))
    # Deux versions d'un même deck : la part est celle du deck entier, on le dit sur chaque ligne
    combien = collections.Counter(x.get("archetype") for x in liste)

    def part(x):
        a = x.get("archetype")
        if a not in parts:
            return '<td class="nombre"><span class="meme">non<br>mesurée</span></td>'
        meme = f'<span class="meme">{combien[a]} versions</span>' if combien[a] > 1 else ""
        return f'<td class="nombre">{nombre(parts[a])} %{meme}</td>'
    sommaire = "".join(f'<tr><th scope="row"><a href="#{x["id"]}">{e(x["nom"]).replace("/", "/<wbr>")}</a></th><td>{pastilles(x["encres"])}</td>{part(x)}<td>{verdict(x["verdict"])}{preuve_leviathan(x, court=True)}</td>{mien(x["id"])}</tr>' for x in liste)
    fiches_faites = {f["b"] for f in lire_fiches() if f["a"] == "leviathan"}

    def famille(x):
        a = archetypes.get(x.get("archetype"))
        if not a:
            return ""
        guide = f' <a class="famille" href="{e(a["lien"])}">Son guide</a>' if a.get("lien", "").startswith("guide-") else ""
        fiche = f' <a class="famille" href="duel-leviathan-{a["id"]}.html">La fiche du duel</a>' if a["id"] in fiches_faites else ""
        return f' <a class="famille" href="meta.html#{a["id"]}">Ce deck dans le méta</a>{guide}{fiche}'

    fiches = ""
    for x in liste:
        sources = ", ".join(f'<a href="{e(m["sources"][s][1])}" target="_blank" rel="noopener">{e(m["sources"][s][0])}</a>' for s in x["sources"])
        vecu = f'<p>Mon bilan : {bilan(perso[x["id"]])} en parties (<a href="journal.html">journal</a>).</p>' if perso[x["id"]] else ""
        fiches += f"""<section class="matchup" id="{x["id"]}"><h2>{e(x["nom"])}</h2>
<p class="situation">{pastilles(x["encres"])} {verdict(x["verdict"])}{famille(x)}</p>
<p>{preuve_leviathan(x)}</p>
<p class="chapo">{texte(x["resume"])}</p>
<div class="duo"><div>{bloc("Plan de jeu", x["plan"])}</div><div>{bloc("Ce qui te menace", x["menaces"])}{bloc("À éviter", x["pieges"])}</div></div>
{vecu}<p class="note">{e(x["observe"])} Sources : {sources}.</p><p class="retour"><a href="#tableau-matchups">Retour au tableau des matchups</a></p></section>
"""
    return f"""<h1>Matchups de Leviathan Retro</h1>
<p class="chapo">Que faire contre chaque adversaire du format Core, d'après des parties de tournoi et des vidéos publiques. Les plus joués en premier.</p>
{ligne_maj(*m["maj"], True)}
{jargon("Matchup", "Méta", "Core", "DLC", "Mulligan", "Meuler")}
<div class="tableau" id="tableau-matchups"><table class="comparatif gauche"><thead><tr><th>Adversaire</th><th>Encres</th><th>Part <span class="meme">du méta</span></th><th>Verdict</th>{"<th>Mon bilan</th>" if journal else ""}</tr></thead><tbody>{sommaire}</tbody></table></div>
<p class="note">Part du méta : celle du deck parmi les {milliers(source["decks"])} decks connus du tournoi (source : <a href="{e(source["url"])}" target="_blank" rel="noopener">{e(source["source"])}</a>), relevée le {date_age(source["releve"], 30)}. C'est le même chiffre que sur les autres pages du site ; « 2 versions » : il compte les deux versions du deck. « Non mesurée » : nous n'avons pas relevé la part de ce deck. Le miroir, Leviathan Retro : {nombre(parts["leviathan"])} %.</p>
<p class="note">Peu de parties sont analysées, et elles ont été relevées à partir des commentaires des vidéos : prends les verdicts comme des repères. Les estimations de Tuaphyx datent de fin octobre 2026. Les autres decks, leurs résultats et leurs cartes clés : <a href="meta.html">le méta du chapitre</a>.</p>
{LEGENDE_PREUVE}
{fiches}{donnees_page(citees, base)}"""


def lire_fiches() -> list:
    return json.loads((ASSETS / "fiches-duel.json").read_text(encoding="utf-8"))["fiches"]


def liens_fiches(a: str) -> str:
    """Les fiches de duel d'un deck, en ligne de liens (guides)."""
    liens = [(DUELS["noms"][f["b"] if f["a"] == a else f["a"]], f'duel-{f["a"]}-{f["b"]}.html') for f in lire_fiches() if a in (f["a"], f["b"])]
    if not liens:
        return ""
    return (f'<h3 id="fiches">Les fiches de duel</h3>\n<p class="texte-libre">Main de départ, plan et menaces, vus des deux côtés :</p>\n<ul class="fiches-duel">'
            + "".join(f'<li><a href="{f}">contre {e(n)}</a></li>' for n, f in sorted(liens)) + "</ul>\n")


def page_duels(m: dict) -> str:
    """Index des fiches : un tableau croisé, le pourcentage en ligne de la ligne contre la colonne mène à la fiche."""
    fiches = {frozenset((f["a"], f["b"])): f'duel-{f["a"]}-{f["b"]}.html' for f in lire_fiches()}
    avec = {i for x in fiches for i in x}
    ids = [a["id"] for a in m["archetypes"] if a["id"] in avec]
    noms = DUELS["noms"]

    def case(a, b):
        if a == b:
            return '<td class="vide">–</td>'
        v = verdict_mesure(a, [b])
        pc = round(DUELS["mesures"][a, b][0])
        return f'<td class="{VERDICTS[v][1]}"><a href="{fiches[frozenset((a, b))]}" aria-label="{e(noms[a])} contre {e(noms[b])} : {pc} %, {e(v.lower())}">{pc}<span aria-hidden="true"> {VERDICTS[v][0]}</span></a></td>'
    lignes = "".join(f'<tr><th scope="row">{e(noms[a])}</th>{"".join(case(a, b) for b in ids)}</tr>' for a in ids)
    return f"""<h1>Matchups Disney Lorcana, duel par duel</h1>
<p class="chapo">{len(fiches)} duels du méta, vus des deux côtés : qui gagne, quelle main garder, quel plan suivre.</p>
<p class="texte-libre">Trouve ton deck à gauche, celui d'en face en haut, puis ouvre la case. Le nombre est ton pourcentage de victoires en ligne ; le signe donne le verdict, tournois compris.</p>
<div class="tableau" tabindex="0" role="region" aria-label="Tous les duels"><table class="grille-duels"><thead><tr><th scope="col">Ton deck</th>{"".join(f'<th scope="col">{e(noms[b])}</th>' for b in ids)}</tr></thead><tbody>{lignes}</tbody></table></div>
<p class="note">++ favorable, + plutôt favorable, = équilibré, − plutôt défavorable, −− défavorable. Parties relevées sur <a href="{e(DUELS["en_ligne"][1])}" target="_blank" rel="noopener">{e(DUELS["en_ligne"][0])}</a> du {date_fr(DUELS["debut"])} au {date_fr(DUELS["releve"])}.</p>
<!--proposer:Une erreur dans une fiche, ou un conseil à ajouter ?-->"""


def page_nouvelles() -> str:
    """Les vidéos des 14 derniers jours (nouvelles_videos.py), jour par jour ; filtres dans assets/nouvelles.js."""
    d = json.loads((ASSETS / "nouvelles-videos.json").read_text(encoding="utf-8"))
    types = {"tournoi": ("Tournois", "Tournoi"), "deck": ("Decks et parties", "Deck"), "parler": ("Podcasts et conseils", "Podcast ou conseil")}
    langues = {"fr": "français", "en": "anglais", "de": "allemand"}
    compte = collections.Counter(x["type"] for x in d["videos"])
    francais = sum(x["langue"] == "fr" for x in d["videos"])
    noms_jours = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche")
    corps = ""
    for jour, liste in itertools.groupby(d["videos"], key=lambda x: x["date"]):
        j = datetime.date.fromisoformat(jour)
        lignes = "".join(f'<li data-id="{e(x["id"])}" data-type="{x["type"]}" data-langue="{x["langue"]}"><a href="https://www.youtube.com/watch?v={e(x["id"])}" target="_blank" rel="noopener" lang="{x["langue"]}">{e(x["titre"])}</a>'
                         f'<span class="info">{e(x["nom"])} · {types[x["type"]][1]} · {langues.get(x["langue"], "anglais")}</span></li>' for x in liste)
        corps += f'<h2>{noms_jours[j.weekday()]} {j.strftime("%d/%m")}</h2>\n<ul class="nouvelles">{lignes}</ul>\n'
    return f"""<h1>Nouvelles vidéos</h1>
<p class="chapo">Tournois, decks et podcasts : ce que les chaînes Lorcana ont publié ces deux dernières semaines.</p>
<div class="filtre-replays" role="group" aria-label="Filtrer les vidéos"><button type="button" data-type="" aria-pressed="true">Tout ({len(d["videos"])})</button>{"".join(f'<button type="button" data-type="{t}" aria-pressed="false">{n[0]} ({compte[t]})</button>' for t, n in types.items())}<button type="button" data-fr aria-pressed="false">En français ({francais})</button></div>
<p class="etat-replays" role="status"></p>
{corps}<p class="actions"><button type="button" class="plus-videos" hidden>Voir plus</button></p>
<p class="note">Relevé du {date_fr(d["releve"])}, sur {d["chaines"]} chaînes. Le tri se fait sur les titres : une vidéo peut être mal rangée. Les ouvertures de boosters et la cote des cartes n'y sont pas. Ces chaînes sont indépendantes du site.</p>
<!--proposer:Une chaîne ou une vidéo manque ?-->"""


def page_illumineurs() -> str:
    """Les chaînes françaises (assets/chaines.json) et leur dernière vidéo (chaines.py). Plus de 90 jours sans vidéo : « À redécouvrir »."""
    chaines = [c for c in json.loads((ASSETS / "chaines.json").read_text(encoding="utf-8"))["chaines"] if not c.get("masquee")]
    v = json.loads((ASSETS / "chaines-videos.json").read_text(encoding="utf-8"))
    limite = (datetime.date.fromisoformat(v["releve"]) - datetime.timedelta(days=90)).isoformat()
    vues = sorted(chaines, key=lambda c: v["videos"].get(c["id"], [""])[0], reverse=True)

    def carte(c):
        d = v["videos"].get(c["id"])
        video = (f'<p class="derniere"><span class="info">{date_fr(d[0])}</span> <a href="https://www.youtube.com/watch?v={e(d[1])}" target="_blank" rel="noopener">{e(d[2])}</a></p>') if d else ""
        return f'<li><h3><a href="https://www.youtube.com/channel/{e(c["id"])}" target="_blank" rel="noopener">{e(c["nom"])}</a></h3><p>{e(c["quoi"])}</p>{video}</li>'
    actives = [c for c in vues if v["videos"].get(c["id"], [""])[0] >= limite]
    autres = [c for c in vues if c not in actives]
    bloc = lambda titre, liste: f'<h2>{titre}</h2>\n<ul class="illumineurs">{"".join(map(carte, liste))}</ul>\n' if liste else ""
    return f"""<h1>Les Illumineurs à suivre</h1>
<p class="chapo">Les chaînes YouTube qui parlent de Disney Lorcana en français, avec leur dernière vidéo.</p>
{bloc("En ce moment", actives)}{bloc("À redécouvrir", autres)}<p class="note">Relevé du {date_fr(v["releve"])}. « À redécouvrir » : pas de nouvelle vidéo Lorcana depuis plus de trois mois. Ces chaînes sont indépendantes du site.</p>
<!--proposer:Une chaîne française manque à la liste ?-->"""


def page_duel(f: dict, base: dict, m: dict) -> tuple:
    """Fiche d'un duel (assets/fiches-duel.json) : les chiffres de duels.json, puis le plan des deux camps. Renvoie (titre, HTML)."""
    archetypes = {a["id"]: a for a in m["archetypes"]}
    a, b = f["a"], f["b"]
    if (a, b) not in DUELS["mesures"] or {a, b} != set(f["camps"]):
        raise SystemExit(f"fiches-duel.json : {a} contre {b} : camp ou chiffres manquants")
    pc, n, g, d = DUELS["mesures"][a, b]
    court = DUELS["noms"]

    raies = {i: "".join(f'<i class="{classe(t)}"></i>' for t in archetypes[i]["encres"]) for i in (a, b)}   # chaque camp dans ses deux encres

    def partage(ou, x, total):
        x = round(x)
        return (f'<div class="partage"><p class="ou">{ou}</p><p class="scores-duel"><span><b>{x} %</b> {e(court[a])}</span><span>{e(court[b])} <b>{100 - x} %</b></span></p>'
                f'<div class="barre-duel" aria-hidden="true"><span style="width:{x}%">{raies[a]}</span><span>{raies[b]}</span></div><p class="note">{total}</p></div>')

    chiffres = partage(f'En ligne, du {date_fr(DUELS["debut"])} au {date_fr(DUELS["releve"])}', pc, f'{milliers(n)} parties sur <a href="{e(DUELS["en_ligne"][1])}" target="_blank" rel="noopener">{e(DUELS["en_ligne"][0])}</a>')
    if g + d >= 50:
        chiffres += partage(e(DUELS["tournoi"][0]), 100 * g / (g + d), f'{g + d} matchs, par paire d\'encres (<a href="{e(DUELS["tournoi"][1])}" target="_blank" rel="noopener">Lorcanahunter</a>)')

    entraines = json.loads((ASSETS / "mulligan.json").read_text(encoding="utf-8"))["decks"]   # pas de lien vers l'entraîneur pour un deck qu'il ne connaît pas
    entrainer = ' · <a href="mulligan.html">S\'entraîner au mulligan</a>'

    def camp(i, autre):
        c, x = f["camps"][i], archetypes[i]
        blocs = "".join(f'<h3>{t}</h3><ul>{"".join(f"<li>{p}</li>" for p in c[k])}</ul>' for k, t in (("garder", "Garde en main de départ"), ("renvoyer", "Renvoie"), ("plan", "Ton plan"), ("craindre", "Ce qui te menace")))
        guide = "guide.html" if i == "leviathan" else x["lien"]
        return (f'<section id="{i}"><h2>Tu joues {e(court[i])}</h2><p class="situation">{pastilles(x["encres"])} {verdict(verdict_mesure(i, [autre]))}</p>'
                f'<p class="texte-libre"><strong>{c["resume"]}</strong></p>{blocs}'
                f'<p><a href="{e(guide)}">Le guide du deck</a>{entrainer if i in entraines else ""}</p></section>')

    titre = f"{court[a]} contre {court[b]}"
    texte = f"""<h1>{e(titre)}</h1>
<p class="chapo">Le duel vu des deux côtés, à relire entre deux rondes.</p>
<div class="chiffres-duel">{chiffres}</div>
<p class="actions choix-camp"><a href="#{a}">Je joue {e(court[a])}</a> <a href="#{b}">Je joue {e(court[b])}</a></p>
<div class="duo camps">{camp(a, b)}{camp(b, a)}</div>
<p class="note">Les plans et les mains de départ viennent des guides du site, où les sources sont citées. Les verdicts suivent les chiffres.</p>"""
    corps, citees = rendre(base, "fiches-duel.json", texte)
    return titre, f"{corps}\n<!--proposer:Une erreur dans cette fiche, ou un conseil à ajouter ?-->\n{donnees_page(citees, base)}"


# ---------- autres pages ----------

def visuel(base: dict, en: str) -> str:
    """Adresse de la plus belle version d'une carte : enchantée, sinon épique, sinon la première."""
    c = next((c for c in base["cartes"] if c["cle"] == cle(en)), None)
    if not c:
        raise SystemExit(f"bandeau : carte inconnue : {en}")
    rang = {"Enchantée": 0, "Épique": 1}
    return base["images"] + min(c["imp"], key=lambda i: rang.get(i["rarete"], 2))["mini"]


def blocs_decks(decks: list, base: dict) -> str:
    blocs = ""
    for d in decks:
        vedettes = "".join(f'<img src="{e(base["images"] + c["imp"][0]["mini"])}" alt="" width="367" height="512" loading="lazy" decoding="async">'
                           for c in (next(c for _, c in d["liste"] if c["cle"] == cle(n)) for n in d["vedettes"]))
        blocs += (f'<a class="deck" href="{d["slug"]}.html"><span class="eventail">{vedettes}</span><span><strong>{e(d["titre"])}</strong>'
                  f'<span>{e(d["resume"])}</span><span class="info">{d["total"]} cartes, {euros(d["prix"])}</span></span></a>')
    return f'<div class="decks">{blocs}</div>'


def lire_nouveautes() -> list:
    """Les nouveautés visibles du public (assets/nouveautes.json), la plus récente en tête."""
    entrees = json.loads((ASSETS / "nouveautes.json").read_text(encoding="utf-8"))["entrees"]
    for x in entrees:
        datetime.date.fromisoformat(x["date"])
        if not x["titre"] or not x["lien"]:
            raise SystemExit(f"nouveautes.json : entrée incomplète {x}")
    return sorted(entrees, key=lambda x: x["date"], reverse=True)


AGENDAS = {"lorcana.ics": ("Toutes les dates", "Lorcana : toutes les dates"), "lorcana-europe.ics": ("Europe seulement", "Lorcana : Europe")}


def flux_agenda(agenda: dict, base: dict, fichier: str) -> str:
    """Calendrier auquel un agenda s'abonne (iCalendar, RFC 5545) : grands tournois et sorties de chapitres.
    L'UID ne dépend pas de la date : un tournoi décalé est déplacé chez l'abonné, pas ajouté une deuxième fois."""
    def saison(iso):                                          # d'août à juillet : le Challenge d'une même ville revient l'année suivante
        return int(iso[:4]) - (iso[5:7] < "08")

    def ligne(champ, valeur):
        """Une ligne fait 75 octets au plus ; la suite commence par une espace, sans couper un caractère accentué."""
        sortie, n = "", 0
        for x in f"{champ}:{valeur}":
            taille = len(x.encode("utf-8"))
            if n + taille > 75:
                sortie, n = sortie + "\r\n ", 1
            sortie, n = sortie + x, n + taille
        return sortie + "\r\n"

    def texte(x):
        return x.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

    page = f"{ADRESSE}tournois.html#calendrier"
    evenements = [(x["debut"], x["fin"], x["nom"], x["lieu"], f'{cle(x["nom"])}-{saison(x["debut"])}',
                   f'Dates relevées sur la page officielle le {date_fr(agenda["verifie"])}. Vérifie-les avant de réserver : {agenda["source"]}')
                  for x in agenda["evenements"] if x.get("europe") or fichier == "lorcana.ics"]
    depuis = min(x["debut"] for x in agenda["evenements"])
    for c in base["chapitres"]:
        if c["sortie"] >= depuis:
            for jour, nom, quand in ((c["avant"], "Avant-première", "avant"), (c["sortie"], "Sortie", "sortie")):
                if jour:
                    evenements.append((jour, jour, f'{nom} : {c["nom"]}', "En boutique", f'chapitre-{c["code"]}-{quand}', f'Chapitre {c["code"]} de Disney Lorcana.'))
    uids = [x[4] for x in evenements]
    if len(set(uids)) != len(uids):
        raise SystemExit(f"{fichier} : deux événements ont le même identifiant")
    corps = ""
    for debut, fin, nom, lieu, uid, note in sorted(evenements):
        lendemain = datetime.date.fromisoformat(fin) + datetime.timedelta(days=1)      # DTEND est exclu : le lendemain du dernier jour
        corps += ("BEGIN:VEVENT\r\n" + ligne("UID", f"{uid}@{DOMAINE}") + ligne("DTSTAMP", agenda["verifie"].replace("-", "") + "T000000Z")
                  + ligne("DTSTART;VALUE=DATE", debut.replace("-", "")) + ligne("DTEND;VALUE=DATE", lendemain.strftime("%Y%m%d"))
                  + ligne("SUMMARY", texte(nom)) + ligne("LOCATION", texte(lieu)) + ligne("DESCRIPTION", texte(note)) + ligne("URL", page)
                  + "TRANSP:TRANSPARENT\r\nEND:VEVENT\r\n")                             # TRANSPARENT : ne marque pas l'abonné comme occupé
    return ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n" + ligne("PRODID", f"-//{DOMAINE}//Agenda Lorcana//FR") + "CALSCALE:GREGORIAN\r\nMETHOD:PUBLISH\r\n"
            + ligne("X-WR-CALNAME", texte(AGENDAS[fichier][1])) + "REFRESH-INTERVAL;VALUE=DURATION:PT12H\r\nX-PUBLISHED-TTL:PT12H\r\n" + corps + "END:VCALENDAR\r\n")


def flux_nouveautes() -> str:
    """Flux RSS des nouveautés du site."""
    def rfc(iso):
        d = datetime.date.fromisoformat(iso)
        return f"{('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')[d.weekday()]}, {d.day:02d} {('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')[d.month - 1]} {d.year} 08:00:00 +0100"
    items = "".join(f"""  <item>
   <title>{e(x["titre"])}</title>
   <guid isPermaLink="false">lorcana-nouveaute-{x["date"]}-{cle(x["titre"])}</guid>
   <pubDate>{rfc(x["date"])}</pubDate>
   <link>{ADRESSE}{e(x["lien"])}</link>
   <description>{e(x["texte"])}</description>
  </item>
""" for x in lire_nouveautes())
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
 <channel>
  <title>{e(NOM_SITE)} : les nouveautés</title>
  <link>{ADRESSE}</link>
  <language>fr</language>
  <description>Les nouveautés du site Disney Lorcana en français : guides, outils, méta, puzzles.</description>
{items} </channel>
</rss>
"""


def alleger_css(t: str) -> str:
    """La feuille de style servie : sans commentaires ni blancs inutiles (la version lisible reste dans assets/)."""
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"\s*([{};,])\s*", r"\1", re.sub(r"\s+", " ", t)).replace(";}", "}").strip()


def vitraux(m: dict, matchups: dict) -> str:
    """Accueil : un emblème par deck qui a un guide, du plus joué au moins joué."""
    parts, blocs = parts_decks(m), ""
    for f, a in sorted(avis_guides(m, matchups)[0], key=lambda x: -parts[x[1]["id"]]):
        blocs += (f'<li><a class="vitrail" href="{f}"><img src="embleme-{a["id"]}.svg" alt="" width="220" height="220" loading="lazy" decoding="async"><strong>{e(a["nom"]).replace("/", "/<wbr>")}</strong>'   # <wbr> : « Ambre/Améthyste » est plus large que sa colonne
                  f'{pastilles(a["encres"])}<span class="info">{nombre(parts[a["id"]])} % à Tampa</span></a></li>')
    return f'<ul class="vitraux">{blocs}</ul>'


def embleme_du_deck(archetype: str, cote: int = 120) -> str:
    """L'emblème d'un deck (emblemes.py) : ses deux encres et son symbole. Décoratif : le nom du deck est toujours écrit à côté."""
    return f'<img class="embleme" src="embleme-{archetype}.svg" alt="" width="{cote}" height="{cote}" loading="lazy" decoding="async">'


def page_accueil(base: dict, actus: dict, m: dict, matchups: dict, prive: bool) -> str:
    edition = actus["editions"][0]
    puzzles = [[p["id"], p["titre"]] for p in json.loads((ASSETS / "puzzles.json").read_text(encoding="utf-8"))["puzzles"]]
    defi = f"""<section class="defi" aria-labelledby="defi-titre"><h2 id="defi-titre">Le défi du jour</h2>
<div class="defis" id="defis" data-puzzles="{e(json.dumps(puzzles, ensure_ascii=False))}">
<a class="defi-carte" id="defi-puzzle" href="puzzles.html">{picto("puzzle-piece")}<strong>Puzzle du jour</strong><span id="defi-puzzle-titre">Trouve la ligne qui gagne le tour.</span><span class="etat" id="defi-puzzle-etat"></span></a>
<a class="defi-carte" href="jeu.html">{picto("mask-happy")}<strong>Carte mystère</strong><span>Retrouve la carte cachée dans l'encre, avec le moins d'indices possible.</span><span class="etat" id="defi-carte-etat"></span></a>
</div><p class="note">Les mêmes défis pour tout le monde, renouvelés chaque jour. Ta série reste dans ce navigateur.</p></section>"""
    tous = lire_nouveautes()
    ligne = lambda x: f'<li data-date="{x["date"]}"><a href="{e(x["lien"])}">{e(x["titre"])}</a><span>{e(x["texte"])} <span class="info">{date_fr(x["date"])}</span></span></li>'
    neuf = f"""<section class="quoi-de-neuf" id="quoi-de-neuf"><h2>Quoi de neuf</h2>
<p class="note" id="depuis" aria-live="polite"></p>
<ul class="liens texte">{"".join(ligne(x) for x in tous[:3])}</ul>
<details><summary>Les dix précédentes</summary><ul class="liens texte">{"".join(ligne(x) for x in tous[3:13])}</ul></details>
<p class="note">Toutes les nouveautés, à suivre dans un lecteur de flux : <a href="nouveautes.xml">nouveautes.xml</a>.</p></section>"""
    nouvelles = "".join(f'<li>{e(x["titre"])}</li>' for x in edition["retenir"][:3])
    dernier = [c for c in base["chapitres"] if c["sortie"] <= base["fait_le"]][-1]
    suivant = next((c for c in base["chapitres"] if c["sortie"] > base["fait_le"]), None)
    # le lien disparaît seul quand la dernière avant-première relevée est passée
    futures = [x for x in json.loads((ASSETS / "championnats.json").read_text(encoding="utf-8"))["evenements"] if x.get("genre") == "avant-premiere" and x["debut"] >= datetime.date.today().isoformat()]
    avant = '<a href="boutiques.html?type=avant">Trouver une avant-première</a>' if futures else ""
    prochain = (f' Prochain : <a href="a-venir.html">{e(suivant["nom"])}</a>, le {date_fr(suivant["sortie"])}'
                f' (avant-premières le {date_fr(suivant["avant"])}).' if suivant else "")
    cartes = f'{milliers(len(base["cartes"]))} cartes avec leur texte, leur légalité et leur prix.'
    def tuile(f, nom, phrase, encre, image=""):
        img = f'<img src="{e(visuel(base, image))}" alt="" width="367" height="512" loading="lazy" decoding="async">' if image else ""   # masquées sur téléphone : lazy évite de les télécharger
        return f'<a class="tuile {encre}{" large" if image else ""}" href="{f}"><span><strong>{e(nom)}</strong><span>{e(phrase)}</span></span>{img}</a>'

    def liens(*paires):
        return '<ul class="raccourcis">' + "".join(f'<li><a href="{f}">{picto(i)}<span>{e(n)}</span></a></li>' for f, n, i in paires) + "</ul>"

    # Trois chemins plutôt que douze tuiles égales : le jour de tournoi d'abord, puis débuter, puis les cartes. Les liens portent le nom du menu.
    journal = [("journal.html", "Journal", "notebook")] if prive else []
    chemins = f"""<div class="chemins">
<section class="chemin tournoi"><h2>Jour de tournoi</h2>
<div class="paire">{tuile("decks.html", "Decks et matchups", "Le guide de chaque deck, et le plan contre chaque adversaire.", "rubis", "Mulan - Martial Arts Master")}
{tuile("compteur.html", "Compteur de partie", "Le Lore de deux à quatre joueurs, son historique et le temps de la ronde.", "ambre", "Aurora - Delightful Musician")}</div>
{liens(("se-preparer.html", "Se préparer", "treasure-chest"), ("quel-deck.html", "Quel deck jouer ?", "compass"), ("mon-tournoi.html", "Mon tournoi", "path"), ("carnet.html", "Carnet de parties", "chart-line-up"), ("mini-tournoi.html", "Mini-tournoi", "trophy"), ("arbitre.html", "Arbitre", "gavel"), ("boutiques.html", "Calendrier", "calendar-dots"), *journal)}</section>
<section class="chemin debut"><h2>Je débute</h2>
{tuile("apprendre.html", "Apprendre à jouer", "Le jeu en six étapes, avec de vraies cartes.", "saphir", "Ariel - Collector of Oddities")}
{liens(("deck-demarrage.html", "Premier deck", "treasure-chest"), ("regles.html", "Règles", "scroll"), ("ecole.html", "École", "graduation-cap"), ("encyclopedie.html", "Encyclopédie", "book-open-text"), ("puzzles.html", "S'entraîner", "puzzle-piece"))}</section>
<section class="chemin cartes-chemin"><h2>Les cartes</h2>
<form class="recherche" action="cartes.html" role="search"><label for="q">Chercher une carte <kbd class="touche" title="Raccourci clavier">/</kbd></label>
<div><input type="search" id="q" name="q" data-cartes placeholder="Olaf, chanson, Atlantide…" aria-keyshortcuts="/"><button>Chercher</button></div></form>
{tuile("cartes.html", "Cartes", cartes, "amethyste", "Rapunzel - Outgoing Artist")}
{liens(("collection.html", "Ma collection", "treasure-chest"), ("tresors.html", "Trésors", "crown"), ("testeur.html", "Testeur de deck", "flask"))}</section>
</div>"""
    moments = json.loads((ASSETS / "moments.json").read_text(encoding="utf-8"))["moments"]
    vedette = moments[0]
    return f"""<h1>Decks, méta et guides Disney Lorcana en français</h1>
<p class="chapo">Bienvenue chez les Illumineurs ! À 19 Lore, il ne manque qu'un point pour gagner. Ici, les decks, les règles et les cartes de Disney Lorcana, en français, pour aller le chercher.</p>
<section class="galerie" aria-labelledby="choisir"><h2 id="choisir">Choisis ton deck</h2>
<p class="texte-libre">Neuf grands decks, du plus joué au moins joué au Challenge de Tampa. Chaque emblème ouvre son guide.</p>
{vitraux(m, matchups)}
<p class="actions"><a href="tier-list.html">Lequel est le plus fort ?</a><a href="quel-deck.html">Lequel me va ?</a><a href="decks.html">Toutes les listes et leur prix</a></p></section>
{chemins}
{defi}
<div class="une">
{neuf}
<div class="cote">
<section class="vedette"><a href="a-revoir.html#best-of"><span class="affiche"><img src="https://i.ytimg.com/vi/{vedette["video"]}/hqdefault.jpg" alt="" loading="lazy" decoding="async" width="480" height="360">{picto("play-circle")}</span><strong>Le best of des tournois</strong><span>Les coups qui ont fait basculer un match, à la suite et expliqués.</span></a></section>
<section><h2>Actualités du {date_fr(edition["date"])}</h2>
<ul class="texte">{nouvelles}</ul>
<p><a href="actus.html">Lire toutes les actualités</a></p></section>
<section><h2>Dernier chapitre</h2>
<p class="texte-libre"><a href="cartes.html?set={dernier["code"]}">{e(dernier["nom"])}</a>, sorti le {date_fr(dernier["sortie"])}.{prochain}</p>
<p class="actions">{avant}<a href="scelle.html">S'entraîner au scellé</a><a href="chroniques.html">L'histoire de Lorcana</a></p></section>
</div></div>
"""


def page_decks(decks: list, base: dict) -> str:
    dossiers, sauts = "", []
    for nom, pages in DOSSIERS.items():
        listes = [d for d in decks if f"{d['slug']}.html" in {f for f, _, _ in pages}]
        outils = "".join(f'<li><a href="{f}">{e(libelle)}</a> : {e(phrase)}</li>' for f, libelle, phrase in pages if phrase)
        ancre = f"d-{cle(nom)}"
        sauts.append(f'<a href="#{ancre}">{e(nom)}</a>')
        arche = next(a for a, g in GUIDES.items() if g == pages[0][0])
        dossiers += f"<div class=\"entete-deck\">{embleme_du_deck(arche, 96)}<div><h2 id=\"{ancre}\">{e(nom)}</h2>\n<p>{pastilles(listes[0]['encres'])}</p></div></div>\n{blocs_decks(listes, base)}\n<ul class=\"texte outils\">{outils}</ul>"
    return f"""<h1>Decks Disney Lorcana</h1>
<p class="chapo">Les decks travaillés ici, avec leurs listes et de quoi les jouer.</p>
<p class="actions">{"".join(sauts)}<a href="#d-outils">Pour n'importe quel deck</a></p>
{dossiers}
<h2 id="d-outils">Pour n'importe quel deck</h2>
<ul class="texte outils"><li><a href="testeur.html">Testeur de deck</a> : colle une liste pour voir sa légalité, sa courbe et son prix.</li>
<li><a href="pioche.html">Chances de pioche</a> : la probabilité de trouver tes cartes à chaque tour.</li>
<li><a href="deck-demarrage.html">Decks de démarrage</a> : les listes du coffret, et dix cartes à ajouter.</li>
<li><a href="budget.html">Le prix des decks</a> : ce que coûte chaque liste, et les cartes à acheter en premier.</li>
<li><a href="meta.html">Le méta du chapitre</a> : les decks qui gagnent en ce moment.</li></ul>"""


def page_ressources(groupes: list) -> str:
    corps = ""
    for g in groupes:
        liens = "".join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["nom"])}</a>{"" if x["langue"] == "fr" else " <span class=info>en anglais</span>"}'
                        f'<span>{e(x["quoi"])}</span></li>' for x in g["liens"] if not x.get("masquee"))
        corps += f'<section><h2>{e(g["titre"])}</h2><ul class="liens">{liens}</ul></section>'
    return f"""<h1>Ressources Lorcana</h1>
<p class="chapo">Les sites utiles pour jouer, construire un deck et suivre la compétition.</p>
<div class="ressources">{corps}</div>
<p class="note">Ces sites sont indépendants de celui-ci, et la plupart sont faits par des fans. Pour savoir d'où viennent nos chiffres et nos cartes : <a href="sources.html">les sources du site</a>.</p>"""


def page_sources(sorties: dict) -> str:
    """D'où viennent les données (assets/sources.json, géré par sources.py), puis tous les liens cités, relevés dans les pages elles-mêmes."""
    doc = json.loads((ASSETS / "sources.json").read_text(encoding="utf-8"))
    noms = {f: n for _, _, pages in SOUS_MENUS for f, n, _ in pages} | {f: n for _, pages in ONGLETS for f, n in pages} | {"matchups.html": "Matchups de Leviathan Retro", "budget.html": "Prix des decks", "decks.html": "Decks", "cartes.html": "Cartes"}
    familles = ""
    for g in doc["familles"]:
        lignes = ""
        for x in g["sources"]:
            if x.get("masquee"):
                continue
            pour = ", ".join(f'<a href="{f}">{e(noms.get(f, f))}</a>' for f in x["pages"] if f in sorties or sys.exit(f"sources.json : {x['nom']} : la page {f} n'existe pas"))
            detail = " ".join(filter(None, (f'Relevée {e(x["rythme"])}.' if x.get("rythme") else "", f"Sert à : {pour}." if pour else "")))
            lignes += (f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["nom"])}</a>{"" if x["langue"] == "fr" else " <span class=info>en anglais</span>"}<span>{e(x["quoi"])}'
                       + (f'<small>{detail}</small>' if detail else "") + "</span></li>")
        familles += f'<section><h2>{e(g["titre"])}</h2><ul class="liens">{lignes}</ul></section>' if lignes else ""
    sites, par_page = {}, []
    for f, t in sorties.items():
        if not f.endswith(".html") or f in QUOTIDIENNES or f in DEPLACEES or f in ("ressources.html", "mentions.html", "journal.html"):
            continue
        titre = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)[1])
        vus = {}
        for url, texte in re.findall(r'<a [^>]*?href="(https?://[^"]+)"[^>]*>(.*?)</a>', t[t.find("<main"):t.rfind("</main>")], re.S):
            vus.setdefault(url, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", texte)).strip() or url)
            sites.setdefault(re.sub(r"^https?://(?:www\.)?([^/]+).*", r"\1", url).replace("youtu.be", "youtube.com"), set()).add(url)
        if vus:
            par_page.append(f'<details><summary><span>{titre}</span> <span class="info">{len(vus)} lien{"s" * (len(vus) > 1)}</span></summary><ul class="texte"><li><a href="{f}">Ouvrir la page</a></li>'
                            + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{x}</a></li>' for u, x in vus.items()) + "</ul></details>")
    total = sum(map(len, sites.values()))
    grands = "".join(f"<tr><th scope=row>{e(s_)}</th><td>{len(u)}</td></tr>" for s_, u in sorted(sites.items(), key=lambda x: (-len(x[1]), x[0]))[:12])
    chaines = json.loads((ASSETS / "veille-chaines.json").read_text(encoding="utf-8"))["chaines"]
    suivies = sum(c["statut"] in ("suivie", "essai") for c in chaines)
    return f"""<h1>Les sources de 19 Lore</h1>
<p class="chapo">D'où viennent les cartes, les règles, les prix et les chiffres de ce site. Chaque conseil doit pouvoir se vérifier.</p>
<div class="ressources">{familles}</div>
<h2 id="videos">Les vidéos et les joueurs</h2>
<p class="texte-libre">{suivies} chaînes YouTube consacrées en tout ou partie à Lorcana sont lues chaque jour. Les conseils des guides viennent des joueurs qui ont placé ces decks en tournoi : leur vidéo ou leur article est cité à côté de chaque conseil. À voir aussi : <a href="illumineurs.html">les chaînes françaises</a> et <a href="ressources.html">les sites utiles</a>.</p>
<h2 id="priorites">Quand deux sources se contredisent</h2>
<ol class="texte"><li>Le texte officiel de Ravensburger passe avant tout le reste.</li><li>Pour un matchup, les parties mesurées passent avant un avis. Un petit échantillon est signalé comme tel.</li><li>Un résultat récent passe avant un ancien, et une date accompagne chaque relevé.</li></ol>
<h2 id="liens">Tous les liens cités</h2>
<p class="texte-libre">{total} liens différents dans les pages du site, vers {len(sites)} sites. Cette liste se met à jour toute seule quand une page change.</p>
<div class="tableau"><table class="comparatif gauche"><thead><tr><th scope="col">Site</th><th scope="col">Liens cités</th></tr></thead><tbody>{grands}</tbody></table></div>
<h3>Page par page</h3>
<div class="citations">{"".join(par_page)}</div>
<p class="note">Une source manque, ou un lien ne marche plus ? Écris à <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>"""


def page_proposer() -> str:
    """Appel à contributions : le formulaire est chez Tally, ouvert par un simple lien (rien n'est chargé de chez eux ici)."""
    bouton = (f'<a class="bouton" href="{e(FORMULAIRE)}" target="_blank" rel="noopener">Ouvrir le formulaire</a>' if FORMULAIRE
              else '<span class="info">Le bouton apparaîtra ici quand le lien Tally sera renseigné (FORMULAIRE dans site.py).</span>')
    return f"""<h1>Proposer du contenu</h1>
<p class="chapo">Un replay, une liste, une correction, une idée de puzzle : ce site est ouvert aux propositions de tous les Illumineurs.</p>
<p class="actions">{bouton}</p>
<p class="note">Le formulaire s'ouvre sur Tally, un service hébergé en Europe. Pas de compte à créer, et aucun e-mail n'est demandé.</p>
<div class="duo">
<section><h2 id="quoi">Ce que tu peux proposer</h2><ul>
<li><strong>Un replay</strong> : le lien YouTube ou Twitch, les deux decks joués et ce qu'on y apprend.</li>
<li><strong>Une liste de deck</strong> : les 60 cartes, où tu l'as jouée et avec quel résultat.</li>
<li><strong>Une correction</strong> : la page concernée, ce qui est faux et, si possible, une source.</li>
<li><strong>Un conseil pour un guide</strong> : une ligne de jeu, un matchup, une erreur à éviter.</li>
<li><strong>Une idée de puzzle</strong> : le plateau, ta main, l'encre disponible et la bonne réponse.</li>
</ul></section>
<section><h2 id="regles">Les règles</h2><ul>
<li>Pas de carte dévoilée avant son annonce officielle.</li>
<li>Rien de copié d'un guide payant ou du texte d'un autre site.</li>
<li>Tes propres vidéos, ou des vidéos déjà publiques.</li>
<li>Aucune donnée personnelle ni accusation sur un autre joueur.</li>
</ul></section>
</div>
<h2 id="suite">Ce qui se passe ensuite</h2>
<ol class="texte">
<li>Chaque proposition est lue et vérifiée avant d'être publiée. Rien n'apparaît tout seul sur le site.</li>
<li>Le texte peut être corrigé, raccourci ou reformulé. En l'envoyant, tu acceptes qu'il soit publié ici, gratuitement.</li>
<li>Si elle est retenue, elle est signée « Proposé par » avec ton pseudo, ou reste anonyme si tu n'en donnes pas.</li>
<li>Il n'y a pas de réponse individuelle. Les ajouts sont annoncés dans <a href="index.html#quoi-de-neuf">Quoi de neuf</a>.</li>
</ol>
<p class="texte-libre">Pour faire retirer une de tes propositions, renvoie le formulaire en choisissant « Retrait ».</p>"""


def page_mentions() -> str:
    """Mentions légales et vie privée. À revoir si l'hébergeur, le domaine ou un service externe change (images, vignettes, formulaire)."""
    contact = f'<a href="mailto:{CONTACT}">{CONTACT}</a>' + (', ou le <a href="proposer.html">formulaire du site</a>' if FORMULAIRE else "")
    tally = "<li><strong>Le formulaire</strong> « Proposer du contenu » est chez Tally (Belgique). Ce que tu y écris est lu pour décider d'une publication. Aucun e-mail n'est demandé.</li>\n" if FORMULAIRE else ""
    return f"""<h1>Mentions légales et vie privée</h1>
<p class="chapo">Qui fait ce site, qui l'héberge, et ce qui se passe avec tes données. En bref : pas de compte, pas de publicité, pas de mesure d'audience.</p>
<h2 id="editeur">L'éditeur</h2>
<p class="texte-libre">Ce site est édité par un particulier, à titre non professionnel et gratuit. Comme le permet l'article 1-1 de la <a href="https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000049568614" target="_blank" rel="noopener">loi du 21 juin 2004 pour la confiance dans l'économie numérique</a>, l'éditeur ne publie pas son identité et indique ici celle de l'hébergeur. Le site n'a ni publicité, ni lien rémunéré, ni vente. Les liens vers des guides payants d'autres joueurs, sur Metafy, ne lui rapportent rien.</p>
<h2 id="hebergeur">L'hébergeur</h2>
<p class="texte-libre">GitHub, Inc., 88 Colin P. Kelly Jr. St., San Francisco, CA 94107, États-Unis (service <a href="https://docs.github.com/en/pages" target="_blank" rel="noopener">GitHub Pages</a>).</p>
<p class="texte-libre">Le nom de domaine et la boîte e-mail du site sont chez OVH SAS, 2 rue Kellermann, 59100 Roubaix, France.</p>
<h2 id="contact">Nous écrire</h2>
<p class="texte-libre">Pour une erreur, une demande de retrait ou une question sur cette page : {contact}.</p>
<p class="texte-libre">Tu es nommé sur ce site, dans un résultat de tournoi ou une vidéo par exemple ? Écris à la même adresse pour faire corriger ou retirer ton nom, ou pour demander un droit de réponse. Tu peux aussi adresser ta demande de droit de réponse à l'hébergeur, qui la transmet.</p>
<h2 id="messages">Tes messages et tes droits</h2>
<p class="texte-libre">Si tu écris, l'éditeur du site reçoit ton adresse e-mail et ce que tu mets dans ton message. Il est responsable de ces données.</p>
<ul class="texte">
<li><strong>Pourquoi :</strong> te répondre et corriger le site, rien d'autre. La base légale est l'intérêt légitime de l'éditeur à traiter les demandes qu'il reçoit.</li>
<li><strong>Qui les voit :</strong> l'éditeur, et OVHcloud (France), qui héberge la boîte e-mail. Elles ne sont ni vendues ni transmises à d'autres.</li>
<li><strong>Combien de temps :</strong> le temps de traiter ta demande, puis un an au plus après le dernier message.</li>
<li><strong>Tes droits :</strong> tu peux demander à voir, corriger ou effacer tes données, à limiter leur usage, ou t'y opposer, à la même adresse. Si la réponse ne te convient pas, tu peux <a href="https://www.cnil.fr/fr/plaintes" target="_blank" rel="noopener">saisir la CNIL</a>.</li>
</ul>
<h2 id="navigateur">Ce qui reste dans ton navigateur</h2>
<p class="texte-libre">Ta collection, tes souhaits, tes decks en construction, les scores du compteur, ton carnet de parties, tes tournois, tes réponses aux quiz et aux puzzles, les nouvelles vidéos déjà affichées et tes réglages sont enregistrés sur ton appareil. Une copie des pages y est gardée aussi, pour le mode hors ligne. Rien n'est envoyé. Sur la carte des <a href="boutiques.html">championnats en boutique</a>, « Autour de moi » demande ta position à ton navigateur, seulement si tu t'en sers : le site ne la reçoit pas et elle n'est pas enregistrée. Ces données servent seulement aux fonctions que tu utilises, donc le site n'affiche pas de bandeau de consentement. Si tu organises un mini-tournoi, les pseudos des joueurs restent sur ton appareil ; le lien de suivi les contient, donc quiconque a ce lien peut les lire. Pour tout effacer, supprime les données de ce site dans les réglages de ton navigateur : fais d'abord un export de ta collection si tu y tiens.</p>
<h2 id="exterieur">Ce qui passe par d'autres serveurs</h2>
<p class="texte-libre">Afficher une page ou une image demande de contacter le serveur qui l'héberge. Il voit alors ton adresse IP, comme sur n'importe quel site.</p>
<ul class="texte">
<li><strong>GitHub</strong> enregistre l'adresse IP des visiteurs pour des raisons de sécurité : voir <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">sa politique de confidentialité</a>, en anglais. Ces données peuvent être traitées aux États-Unis.</li>
<li><strong>Ravensburger</strong> fournit les images des cartes. Celles de la page Spoilers viennent de son site disneylorcana.com, qui les distribue par le service d'images de WordPress (Automattic).</li>
<li><strong>YouTube</strong> (Google) fournit les vignettes des replays. Les vidéos s'ouvrent chez YouTube ou Twitch, si tu touches le lien. Seule exception : le best of de la page <a href="a-revoir.html">À revoir</a> charge le lecteur YouTube dans la page, en mode de confidentialité avancée, et seulement quand tu appuies sur « Lancer ». YouTube peut alors enregistrer des données dans ton navigateur.</li>
{tally}</ul>
<p class="texte-libre">Le site demande au navigateur de ne pas dire à ces serveurs quelle page tu regardes. Il n'utilise lui-même aucun cookie.</p>
<h2 id="droits">Droits et marques</h2>
<p class="texte-libre">Site de fan gratuit et non officiel, ni publié ni approuvé par Disney ou Ravensburger. Disney Lorcana, ses personnages, ses visuels et les textes des cartes appartiennent à Disney et Ravensburger. Les prix viennent de Cardmarket et sont donnés à titre indicatif. Icônes : <a href="https://phosphoricons.com/" target="_blank" rel="noopener">Phosphor Icons</a> (<a href="phosphor-MIT.txt">licence MIT</a>).</p>
<h2 id="fuites">Fuites et demandes de retrait</h2>
<p class="texte-libre">La page <a href="fuites.html">Spoilers et fuites</a> signale des cartes dont la presse ou les réseaux parlent avant leur annonce. Ces informations ne sont pas vérifiées et peuvent être fausses. Le site n'y montre aucune image de carte non annoncée.</p>
<p class="texte-libre">Tu as des droits sur un contenu cité ou affiché ici ? Écris à {contact} en indiquant la page et ce qu'il faut retirer. La demande est traitée dès sa lecture.</p>
<p class="texte-libre">Les voix du <a href="podcast.html">podcast</a> et des vidéos parlées sont des voix de synthèse. Dernière mise à jour de cette page : 30 décembre 2026.</p>"""


def page_a_propos() -> str:
    """Qui écrit, comment et pourquoi : ce que Google demande de rendre clair. À tenir à jour si la méthode change."""
    return f"""<h1>Qui fait 19 Lore, et comment</h1>
<p class="chapo">Un site gratuit pour jouer et progresser à Disney Lorcana en français, avec des sources que tu peux vérifier.</p>
<h2 id="qui">Qui</h2>
<p class="texte-libre">Un joueur français, seul et sur son temps libre. Le site n'a ni publicité, ni compte, ni partenariat, et n'est lié ni à Disney ni à Ravensburger.</p>
<h2 id="comment">Comment les pages sont faites</h2>
<ul class="texte">
<li><strong>Les règles</strong> suivent les <a href="{REGLES_FR}" target="_blank" rel="noopener">règles complètes officielles</a>, dont la version est indiquée sur la page.</li>
<li><strong>Les cartes</strong> viennent de <a href="https://lorcanajson.org/" target="_blank" rel="noopener">LorcanaJSON</a> et les prix de Cardmarket.</li>
<li><strong>Le méta et les matchups</strong> s'appuient sur les résultats des grands tournois et sur les parties en ligne de Duels.ink. La <a href="tier-list.html#methode">méthode de la tier list</a> est expliquée.</li>
<li><strong>Toutes les sources</strong> sont réunies sur <a href="sources.html">une page</a>, avec chaque lien cité.</li>
<li><strong>Les conseils de jeu</strong> sont des avis. Chaque guide porte la date de sa dernière mise à jour.</li>
<li><strong>L'intelligence artificielle</strong> aide à écrire les textes, à programmer le site et à dessiner les petits films. L'éditeur décide des guides et des avis qui sont publiés. Le podcast et les vidéos parlées de la <a href="{CHAINE}" target="_blank" rel="noopener">chaîne YouTube</a> utilisent des voix de synthèse.</li>
<li><strong>Les listes de vidéos et de tournois</strong> sont relevées automatiquement.</li>
</ul>
<h2 id="pourquoi">Pourquoi</h2>
<p class="texte-libre">Beaucoup de guides Lorcana n'existent qu'en anglais. Ici, tout est en français, avec le nom français des cartes.</p>
<h2 id="erreur">Une erreur ?</h2>
<p class="texte-libre">Écris à <a href="mailto:{CONTACT}">{CONTACT}</a> : une erreur signalée est vérifiée, puis corrigée. Le reste est dans les <a href="mentions.html">mentions légales</a>.</p>"""


def page_actus(actus: dict) -> str:
    def liens(entrees):
        return "".join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["titre"])}</a><span class="info">{e(x["auteur"])}, en {e(x["langue"])}</span></li>' for x in entrees)

    def edition(x):
        dehors = lambda u: ' target="_blank" rel="noopener"' if u.startswith("http") else ""   # lien vers une page du site : même onglet
        nouvelles = "".join(f'<li><strong>{e(n["titre"])}</strong><span>{e(n["texte"])} <a href="{e(n["url"])}"{dehors(n["url"])}>{e(n["source"])}</a></span></li>' for n in x["retenir"])
        blocs = "".join(f'<div><h3>{t}</h3><ul class="liens">{liens(x[k])}</ul></div>' for t, k in (("Vidéos", "videos"), ("Guides gratuits", "guides")) if x[k])
        return f'<ul class="liens texte">{nouvelles}</ul>' + (f'<div class="duo">{blocs}</div>' if blocs else "")

    derniere, *avant = actus["editions"]
    archives = "".join(f'<details><summary>Semaine du {date_fr(x["date"])}</summary>{edition(x)}</details>' for x in avant)
    return f"""<h1>Actualités Disney Lorcana</h1>
<p class="chapo">Ce qu'il faut retenir de la semaine du {date_fr(derniere["date"])}.</p>
<h2>À retenir</h2>
{edition(derniere)}
{archives}
<p class="actions"><a href="tendances.html">Les chiffres du méta, semaine par semaine</a><a href="meta.html">Le méta du chapitre, deck par deck</a></p>"""


ETATS_FUITE = {"non-verifiee": ("Non vérifiée", "une seule source, ou une origine inconnue"), "confirmee": ("Confirmée", "Ravensburger a montré la carte depuis"),
               "fausse": ("Fausse", "démentie, ou différente de la vraie carte")}


ALERTE_FUITES = """<div class="alerte" role="note"><h2>À prendre avec des pincettes</h2>
<p>Rien dans cette partie n'est annoncé par Ravensburger, sauf mention « Confirmée ». Ces cartes circulent sur les réseaux : leur nom, leur texte ou leur image peuvent être faux, incomplets ou fabriqués. N'achète rien et ne construis pas de deck sur cette base.</p></div>"""


def page_fuites(base: dict) -> str:
    """Prochain chapitre (assets/fuites.json) : d'abord les cartes montrées par Ravensburger, avec leur visuel officiel ; puis les fuites, du texte et la source, jamais d'image."""
    d = json.loads((ASSETS / "fuites.json").read_text(encoding="utf-8"))
    etiquette = lambda x: f'<span class="etat-fuite {x}">{ETATS_FUITE[x][0]}</span>'

    def carte(x):   # du texte seulement : l'image d'une autre carte du même personnage passait pour la carte qui a fuité
        return f'<li><b lang="en">{e(x["nom"])}</b>{"" if x["qui"] in x["nom"] else f' <span>{e(x["qui"])}</span>'}<p>{e(x["texte"])}</p></li>'

    def fiche(x):
        if x["etat"] not in ETATS_FUITE or not x["sources"] or not all(s["url"].startswith("https://") for s in x["sources"]) or (x["etat"] == "confirmee" and not x.get("suite", "").startswith("https://")):
            raise SystemExit(f"fuites.json : {x['titre']} : état inconnu, source sans https ou confirmation sans lien « suite »")
        suite = f' <a href="{e(x["suite"])}" target="_blank" rel="noopener">L\'annonce officielle</a>.' if x.get("suite") else ""
        liens = ", ".join(f'<a href="{e(s["url"])}" target="_blank" rel="noopener nofollow">{e(s["nom"])}</a> ({date_fr(s["date"])})' for s in x["sources"])
        return (f'<details class="fuite" open><summary>{etiquette(x["etat"])}{e(x["titre"])}</summary><ul class="noms-fuite">{"".join(map(carte, x["cartes"]))}</ul>'
                f'<p class="texte-libre">{e(x["note"])}{suite}</p><p class="note">Rapporté par {liens}. Noms en anglais, tels qu\'ils circulent.</p></details>')

    def montree(x):   # visuel affiché depuis le site officiel du jeu, jamais copié dans le dépôt
        if not x["image"].startswith("https://i0.wp.com/disneylorcana.com/") or not x["url"].startswith("https://disneylorcana.com/"):
            raise SystemExit(f"fuites.json : {x['nom']} : une carte montrée doit avoir son image et sa page sur disneylorcana.com")
        src = lambda l: e(f'{x["image"]}?w={l}&ssl=1')
        return (f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener"><img src="{src(387)}" srcset="{src(260)} 260w, {src(387)} 387w, {src(537)} 537w" sizes="(max-width: 640px) 44vw, 260px" width="537" height="750" loading="lazy" decoding="async" '
                f'alt="{e(x["alt"])}"></a><h4>{e(x["nom"])}</h4><p>{e(x["note"])}</p></li>')
    citees = lambda x: (f'<h3>Montrées aussi, sans visuel sur le site officiel</h3>\n<ul class="texte">{"".join(f'<li><b lang="en">{e(c["nom"])}</b> : {e(c["texte"])}</li>' for c in x["cartes"])}</ul>\n'
                        f'<p class="note">{e(x["note"])} <a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["source"])}</a>.</p>\n')
    blocs = "".join(f'<h2>{e(c["nom"])}</h2>\n<p class="info">{e(c["dates"])}</p>\n'
                    + (f'<h3 class="officiel"><span class="etat-fuite confirmee">Officiel</span>Cartes montrées par Ravensburger</h3>\n<ul class="montrees">{"".join(map(montree, c["montrees"]))}</ul>\n<p class="note">Visuels affichés depuis le site officiel du jeu, relevés le {date_fr(d["releve"])}. © Disney / Ravensburger.</p>\n' if c.get("montrees") else "")
                    + (citees(c["citees"]) if c.get("citees") else "")
                    + f'<h2 id="fuites">Fuites et rumeurs</h2>\n{ALERTE_FUITES}\n{"".join(map(fiche, c["fuites"]))}\n' for c in d["chapitres"])
    return f"""<h1>Spoilers et fuites</h1>
<p class="chapo">Le prochain chapitre de Lorcana : d'abord les cartes que Ravensburger a montrées, en images, puis celles qui circulent avant leur annonce.</p>
{blocs}<h2>Ce que veulent dire les étiquettes</h2>
<ul class="texte">{"".join(f"<li>{etiquette(k)}{e(t)}.</li>" for k, (_, t) in ETATS_FUITE.items())}</ul>
<h2>Ce que le site fait, et ne fait pas</h2>
<ul class="texte"><li>Pour les fuites, il donne le nom des cartes et ce qu'on en dit, avec un lien vers un article, une vidéo ou un message public. Il ne montre pas leur image tant que Ravensburger ne l'a pas fait.</li>
<li>Il ne publie rien qui vienne d'un groupe privé, et ne nomme pas les particuliers.</li>
<li>Il retire une fuite sur demande de l'éditeur du jeu ou de la personne concernée : <a href="mailto:{CONTACT}">{CONTACT}</a>.</li></ul>
<p class="texte-libre">Tu as vu une fuite sur Reddit, Discord ou Facebook ? Écris à la même adresse avec le lien du message public, sans joindre d'image.</p>
<p class="note">Page relue le {date_fr(d["releve"])}. Les cartes officielles sont dans <a href="cartes.html">la recherche de cartes</a>, les annonces dans <a href="actus.html">les actualités</a>.</p>"""


def puzzles_par_mot(mots: list) -> dict:
    """{mot-clé: [(identifiant, titre)]} d'après le champ « mots » de puzzles.json."""
    par_mot = {m["nom"]: [] for m in mots}
    for p in json.loads((ASSETS / "puzzles.json").read_text(encoding="utf-8"))["puzzles"]:
        for m in p.get("mots", []):
            if m not in par_mot:
                raise SystemExit(f"puzzles.json : {p['id']} : mot-clé inconnu : {m}")
            par_mot[m].append((p["id"], p["titre"]))
    return par_mot


def page_regles(mots: list, base: dict) -> str:
    cartes, cites = base["cartes"], []

    def bouton(c):
        cites.append(c)
        return f'<button type="button" class="lien" data-i="{len(cites) - 1}">{e(c["nom"])}</button>'

    inconnus = {m for c in cartes for m in c["mots"]} ^ {m["nom"] for m in mots}
    if inconnus:
        raise SystemExit(f"mots-cles.json ne correspond pas aux cartes : {', '.join(sorted(inconnus))}")
    lexique, pages = "", {x["mot"]: f' · <a href="mot-{x["id"]}.html">{e(x["mot"])} en détail</a>' for x in MOTS}
    puzzles = puzzles_par_mot(mots)
    for m in mots:
        n = sum(m["nom"] in c["mots"] for c in cartes if c["core"])
        lien = f'cartes.html?{urllib.parse.urlencode({"mot": m["nom"], "core": 1})}'
        voir = f'<a href="{e(lien)}">{n} carte{"s" if n > 1 else ""} en Core</a>' if n else '<span class="info">aucune carte en Core</span>'
        lexique += (f'<section id="{cle(m["nom"])}"><h3>{e(m["nom"])}{" " + m["valeur"] if "valeur" in m else ""} <span class="compte" lang="en">{e(m["en"])}</span></h3>'
                    f'<p>{e(m["definition"])}</p><p class="info">{e(m["detail"])}</p><p>{voir}{pages.get(m["nom"], "")}</p>'
                    + (f'<p>S\'entraîner : {", ".join(f"""<a href="puzzles.html#{i}">{e(t)}</a>""" for i, t in puzzles[m["nom"]])}</p>' if puzzles[m["nom"]] else "") + '</section>')
    situations = "".join(f'<li><a href="puzzles.html#{p["id"]}">{e(p["titre"])}</a>{f""" <span class="info">point {e(p["regle"]["numero"])}</span>""" if p.get("regle") else ""}</li>'
                         for p in json.loads((ASSETS / "puzzles.json").read_text(encoding="utf-8"))["puzzles"] if p["theme"] == "Règles")
    bannies = "".join(f"<li>{bouton(c)} : bannie en {f} depuis le {date_fr(d)}.</li>" for c in cartes for f, d in c.get("ban", {}).items())
    aujourdhui = base["fait_le"]
    chapitres = "".join(f'<tr><th scope="row"><a href="cartes.html?set={c["code"]}">{c["code"]}. {e(c["nom"])}</a></th><td>{date_fr(c["sortie"])}</td><td>{"Oui" if c["core"] else "Non"}</td></tr>'
                        if c["sortie"] <= aujourdhui else
                        f'<tr><th scope="row">{c["code"]}. {e(c["nom"])}</th><td>{date_fr(c["sortie"])}</td><td>À paraître</td></tr>' for c in reversed(base["chapitres"]))
    corrigees = "".join(f'<li>{bouton(c)}<p class="effet">{e(x)}</p></li>' for c in sorted(cartes, key=lambda c: cle(c["nom"])) for x in c.get("errata", []))
    questions = "".join(f"<li>{bouton(c)}</li>" for c in sorted(cartes, key=lambda c: cle(c["nom"])) if "faq" in c)
    return f"""<h1>Règles de Disney Lorcana</h1>
<p class="chapo">L'essentiel pour jouer, et les points qui font débat à table.</p>
<p class="actions"><a href="#essentiel">L'essentiel</a><a href="#mots">Mots-clés</a><a href="#situations">En situation</a><a href="#formats">Formats</a><a href="#errata">Errata</a><a href="#questions">Questions</a><a href="#documents">Documents officiels</a></p>

<h2 id="essentiel">L'essentiel</h2>
<div class="duo">
<div><h3>Gagner et perdre</h3><ul>
<li>Tu gagnes dès que tu as 20 éclats de Lore.</li>
<li>Tu perds si ta pioche est vide à la fin de ton tour.</li>
<li>Au début, chacun pioche 7 cartes et peut changer sa main une fois : les cartes renvoyées vont sous la pioche, tu en repioches autant, puis tu mélanges.</li></ul>
<h3>Construire un deck</h3><ul>
<li>Au moins 60 cartes, et deux encres au maximum.</li>
<li>Quatre exemplaires au plus de la même carte, nom et version compris. Quelques cartes ont leur propre limite.</li></ul></div>
<div><h3>Ton tour</h3><ol>
<li><strong>Redresser</strong> toutes tes cartes.</li>
<li><strong>Vérifier</strong> : tes personnages déjà en jeu peuvent agir, et tes lieux rapportent leur Lore.</li>
<li><strong>Piocher</strong> une carte, sauf le premier joueur à son premier tour.</li>
<li><strong>Agir</strong>, dans l'ordre que tu veux : encrer une carte (une fois par tour), jouer des cartes, partir à l'aventure, défier, chanter, déplacer un personnage sur <a href="lieux.html">un lieu</a>.</li></ol>
<h3>Défier</h3><ul>
<li>Ton personnage doit être redressé et en jeu depuis le début de ton tour. Le personnage adverse doit être épuisé.</li>
<li>Les deux s'infligent leur force en même temps. Un personnage est banni quand ses dommages atteignent sa volonté.</li></ul></div>
</div>

<div>
<h2 id="mots">Les {len(mots)} mots-clés</h2>
<div class="lexique">{lexique}</div>

<h2 id="situations">Les règles en situation</h2>
<p>Une situation de jeu, plusieurs réponses possibles, et la règle expliquée. À essayer avant un tournoi.</p>
<ul class="texte">{situations}</ul>

<h2 id="formats">Formats et cartes bannies</h2>
<ul class="texte"><li><strong>Core</strong> : les chapitres récents seulement. Une ancienne carte reste jouable si elle est rééditée dans un chapitre légal.</li>
<li><strong>Infinity</strong> : les cartes de tous les chapitres, avec sa propre liste de cartes bannies.</li></ul>
<h3>Cartes bannies</h3>
<ul class="texte">{bannies}</ul>
<p class="note">Vérifie l'<a href="{BANS_FR}" target="_blank" rel="noopener">annonce officielle</a> avant un tournoi.</p>
<h3>Chapitres</h3>
<div class="tableau"><table class="comparatif"><thead><tr><th>Chapitre</th><th>Sortie</th><th>Légal en Core</th></tr></thead><tbody>{chapitres}</tbody></table></div>

<h2 id="errata">Errata</h2>
<p>Ces cartes se jouent avec le nouveau texte, même si la tienne porte l'ancien.</p>
<ul class="texte corrections">{corrigees}</ul>
<p>D'autres cartes françaises ont une erreur de traduction, sans errata officiel : <a href="mal-imprimees.html">toutes les cartes mal imprimées</a>.</p>

<h2 id="questions">Questions de règles</h2>
<p>Ces cartes ont des réponses détaillées. Ouvre une carte, puis « Questions de règles ».</p>
<ul class="socle">{questions}</ul>

<h2 id="documents">Documents officiels</h2>
<ul class="texte"><li><a href="{REGLES_FR}" target="_blank" rel="noopener">Règles complètes</a> (PDF, version 2.3.0 du 16/10/2026)</li>
<li><a href="{TOURNOI_FR}" target="_blank" rel="noopener">Règlement de tournoi</a> (PDF, 14/07/2026)</li>
<li><a href="https://www.disneylorcana.com/fr-FR/resources" target="_blank" rel="noopener">Toutes les ressources</a>, dont les notes de chaque chapitre. En cas de doute, c'est la version de cette page qui compte.</li></ul>
<a class="haut" href="#">↑ Haut de page</a>
</div>
{donnees_page(cites, base)}"""


def page_encyclopedie(base: dict, mots: list) -> str:
    """assets/encyclopedie.json, plus les mots-clés des règles (assets/mots-cles.json) : un seul endroit pour chaque définition."""
    doc = json.loads((ASSETS / "encyclopedie.json").read_text(encoding="utf-8"))
    lien, citees = liens_cartes(base, "encyclopedie.json")

    def texte(t):
        return "".join(re.sub(r"^\{(.+)\}$", lien, x) if x.startswith("{") else e(x) for x in re.split(r"(\{[^}]+\})", t))

    def terme(t, en, definition, exemple="", voir="", ancre=""):
        anglais = f' <span class="compte" lang="en">{e(en)}</span>' if en and en != t else ""
        plus = (f'<span class="exemple">Exemple : {texte(exemple)}</span>' if exemple else "") + (f' <a href="{e(voir)}" aria-label="{e(t)} : voir sur le site">Voir</a>' if voir else "")
        return f'<div class="terme" id="t-{cle(ancre or t)}"><dt>{e(t)}{anglais}</dt><dd>{texte(definition)}{" " + plus if plus else ""}</dd></div>'

    familles = doc["familles"] + [{"id": "mots", "nom": "Les mots-clés des cartes", "phrase": "Imprimés en gras sur les cartes. Le détail et les cartes concernées sont dans les règles.",
                                   "termes": [{"terme": m["nom"] + (" " + m["valeur"] if "valeur" in m else ""), "ancre": m["nom"], "en": m["en"], "def": m["definition"], "lien": f"regles.html#{cle(m['nom'])}"} for m in mots]}]
    vus = collections.Counter(cle(t.get("ancre") or t["terme"]) for f in familles for t in f["termes"])
    if [k for k, n in vus.items() if n > 1]:
        sys.exit(f"encyclopedie.json : terme en double : {[k for k, n in vus.items() if n > 1]}")
    corps = "".join(f'<section class="famille-encyclo" id="{f["id"]}"><h2>{e(f["nom"])}</h2><p class="info">{e(f["phrase"])}</p>'
                    f'<dl class="encyclo">{"".join(terme(t["terme"], t.get("en", ""), t["def"], t.get("ex", ""), t.get("lien", ""), t.get("ancre", "")) for t in f["termes"])}</dl></section>' for f in familles)
    ancres = "".join(f'<a href="#{f["id"]}">{e(f["nom"])}</a>' for f in familles)
    total = sum(len(f["termes"]) for f in familles)
    return f"""<h1>Encyclopédie Disney Lorcana</h1>
<p class="chapo">{e(doc["intro"])}</p>
<form class="filtre-encyclo" role="search"><label for="terme">Chercher parmi les {total} termes</label><input type="search" id="terme" autocomplete="off" placeholder="Aggro, sec, top cut, Insaisissable…" aria-keyshortcuts="/"></form>
<p class="actions">{ancres}</p>
<p id="aucun" role="status"></p>
{corps}
<a class="haut" href="#">↑ Haut de page</a>
{donnees_page(citees, base)}"""


# Verdicts écrits librement dans les guides, ramenés à l'échelle de VERDICTS pour la grille du méta
NUANCES = {"Le point faible": "Défavorable", "Légèrement défavorable": "Plutôt défavorable", "Légèrement favorable": "Plutôt favorable",
           "Équilibré à légèrement favorable": "Équilibré", "Selon leur liste": "Selon ta liste"}
POIDS = {"Favorable": 2, "Plutôt favorable": 1, "Équilibré": 0, "Plutôt défavorable": -1, "Défavorable": -2}


def parts_decks(m: dict) -> dict:
    """{archétype: part du terrain en %} : champ « part » de meta.json (source et date dans « parts »). Le seul chiffre
    de part d'un deck affiché sur le site : jamais celle de sa paire d'encres, qui réunit plusieurs decks."""
    sans = [a["id"] for a in m["archetypes"] if "part" not in a]
    if sans:
        raise SystemExit(f"meta.json : « part » absente pour {', '.join(sans)}")
    return {a["id"]: a["part"] for a in m["archetypes"]}


def avis_guides(m: dict, matchups: dict) -> tuple:
    """(decks, avis) : decks = [(guide, archétype)] de ceux qui ont un guide ; avis[(guide, guide adverse)] = [verdicts].
    Lus dans les tableaux de matchups des guides (lien vers le guide adverse dans la ligne) et dans matchups.json pour Leviathan."""
    decks = [(("guide.html" if a["id"] == "leviathan" else a["lien"]), a) for a in m["archetypes"] if a["id"] == "leviathan" or (a.get("lien") or "").startswith("guide-")]
    par_archetype = {a["id"]: f for f, a in decks}
    avis = {}                                                   # (guide de la ligne, guide de la colonne) -> [verdicts]
    for f, a in decks:
        if f == "guide.html":
            for x in matchups["matchups"]:
                if x.get("archetype") in par_archetype:
                    avis.setdefault((f, par_archetype[x["archetype"]]), []).append(x["verdict"])
            continue
        corps = (ASSETS / f"{f[:-5]}-corps.html").read_text(encoding="utf-8")
        table = corps[corps.index('id="matchups"'):]
        table = table[:table.index("</table>")]
        for th, td in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td>', table):
            v = NUANCES.get(td, td)
            if v not in VERDICTS:
                sys.exit(f"{f} : verdict de matchup inconnu : {td} (l'ajouter à NUANCES ou VERDICTS)")
            for cible in re.findall(r'href="(guide[^"#]*\.html)"', th):
                avis.setdefault((f, cible), []).append(v)
    return decks, avis


def en_texte(source: str, base: dict) -> str:
    """Texte lisible d'un passage de guide : {Nom anglais|libellé} et [[terme|forme]] deviennent leur libellé, les balises disparaissent."""
    noms = {c["cle"]: c["nom"] for c in base["cartes"]}
    t = re.sub(r"\{([^}|]+)\|([^}]+)\}", r"\2", source)
    t = re.sub(r"\{([^}]+)\}", lambda x: noms.get(cle(x[1]), x[1]), t)
    t = re.sub(r"\[\[([^]|]+)\|([^]]+)\]\]", r"\2", t)
    t = re.sub(r"\[\[([^]]+)\]\]", r"\1", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def page_puzzles(base: dict) -> str:
    """Puzzles « gagne ce tour » (assets/puzzles.json, assets/puzzles.js) : une situation figée, des lignes de jeu
    au choix, la correction de chacune. Sans JavaScript, la solution reste lisible dans un bloc dépliable."""
    doc = json.loads((ASSETS / "puzzles.json").read_text(encoding="utf-8"))
    lien, citees = liens_cartes(base, "puzzles.json")

    def texte(t):
        return "".join(re.sub(r"^\{(.+)\}$", lien, x) if x.startswith("{") else e(x) for x in re.split(r"(\{[^}]+\})", t))

    def cartes(noms):
        lis = []
        for n in noms:
            bouton = lien([None, n])                      # même bouton qu'un lien : il ouvre la fiche de la carte
            c = citees[int(re.search(r'data-i="(\d+)"', bouton)[1])]
            lis.append(f'<li><button type="button" class="lien carte-puzzle" data-i="{citees.index(c)}">'
                       f'<img src="{e(visuel(base, n))}" alt="{e(c["nom"])}" width="140" height="196" loading="lazy" decoding="async"></button></li>')
        return f'<ul class="cartes-puzzle">{"".join(lis)}</ul>'

    def bloc(titre, contenu, large=False):
        return f'<div class="bloc-puzzle{" large" if large else ""}"><h3>{titre}</h3>{contenu}</div>' if contenu else ""

    articles, ids = [], set()
    for k, p in enumerate(doc["puzzles"], 1):
        if p["id"] in ids or sum(c["juste"] for c in p["choix"]) != 1:
            raise SystemExit(f"puzzles.json : {p['id']} : identifiant en double ou pas exactement une bonne réponse")
        ids.add(p["id"])
        # Pas de lien de carte dans une option : un bouton ne peut pas en contenir un autre (texte() vérifie quand même les noms)
        for c in p["choix"]:
            texte(c["texte"])
        choix = "".join(f'<li><button type="button" class="choix-puzzle" data-juste="{str(c["juste"]).lower()}">{e(en_texte(c["texte"], base))}</button>'
                        f'<div class="correction-puzzle" tabindex="-1" hidden><p class="avis">{"✔ Juste" if c["juste"] else "✘ Non"}</p><p>{texte(c["explication"])}</p></div></li>'
                        for c in p["choix"])
        solution = "".join(f'<li>{"✔" if c["juste"] else "✘"} {texte(c["texte"])} {texte(c["explication"])}</li>' for c in p["choix"])
        jeu = cartes(p["jeu"]) + (f'<p class="info">{e(p["jeu_note"])}</p>' if p.get("jeu_note") else "")
        regle = ""
        if r := p.get("regle"):                          # point de règle : l'encart cite la source, à montrer à un arbitre
            regle = (f'<strong>La règle :</strong> {e(r["texte"])} <span class="info">Règles complètes, <a href="{REGLES_FR}#page={r["page"]}" target="_blank" rel="noopener">'
                     f'point {e(r["numero"])}</a>, page {r["page"]}{f", mise à jour du {date_fr(r['date'])}" if r.get("date") else ""}.</span>')
        articles.append(f"""<article class="puzzle" id="{e(p["id"])}" data-theme="{e(p["theme"])}">
<h2 id="h-{e(p["id"])}">{k}. {e(p["titre"])}</h2>
<p class="info">{e(p["theme"])} · {"difficulté " + "★" * p["niveau"]}</p>
<div class="situation-puzzle">
{bloc("Toi", f'<p>{texte(p["toi"])}</p>')}{bloc("L'adversaire", f'<p>{texte(p["adversaire"])}</p>' + (cartes(p["adverse"]) if p.get("adverse") else ""), len(p.get("adverse", [])) >= 3)}
{bloc("Ton jeu", jeu if p["jeu"] else "", len(p["jeu"]) >= 3)}{bloc("Ta main", cartes(p["main"]) if p["main"] else "", len(p["main"]) >= 3)}{bloc("Ta défausse", f'<p>{texte(p["defausse"])}</p>' if p["defausse"] else "")}
</div>
<p class="objectif"><strong>{"Question" if p["objectif"].endswith("?") else "Objectif"} :</strong> {texte(p["objectif"])}</p>
<ol class="choix-puzzles">{choix}</ol>
<p class="lecon" hidden><strong>À retenir :</strong> {texte(p["lecon"])}</p>{f'<p class="lecon regle-puzzle" hidden>{regle}</p>' if regle else ""}
<details class="solution-puzzle"><summary>Voir toutes les réponses</summary><ul>{solution}</ul><p><strong>À retenir :</strong> {texte(p["lecon"])}</p>{f"<p>{regle}</p>" if regle else ""}</details>
</article>""")
    return f"""<h1>Puzzles Disney Lorcana</h1>
<p class="chapo">Une situation de jeu figée : trouve la ligne qui gagne le tour, ou ce que dit vraiment la règle. Chaque réponse est expliquée, chiffres à l'appui.</p>
<p class="defi-jour" id="puzzle-du-jour" aria-live="polite" data-js><strong>Puzzle du jour : </strong> un nouveau chaque jour, le même pour tout le monde.</p>
<p class="info" id="score-puzzles" aria-live="polite"></p>
<div class="filtre-puzzles" role="group" aria-label="Thème des puzzles" data-js><button type="button" aria-pressed="true" data-theme="">Tous ({len(articles)})</button>{"".join(f'<button type="button" aria-pressed="false" data-theme="{e(t)}">{e(t)} ({n})</button>' for t, n in collections.Counter(p["theme"] for p in doc["puzzles"]).items())}</div>
{"".join(articles)}
<p class="note">Les situations sont inventées pour l'exercice ; les cartes et leurs chiffres sont ceux du jeu. Un doute sur une règle : <a href="regles.html">les règles</a> et <a href="encyclopedie.html">l'encyclopédie</a>.</p>
<!--proposer:Une situation vécue ferait un bon puzzle ?-->
{donnees_page(citees, base)}"""


def slug(t: str) -> str:
    """Ancre lisible : minuscules, sans accent, tirets (« Île-de-France » → « ile-de-france »)."""
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).strip("-")


def page_boutiques() -> str:
    """Championnats de set à venir en France, une ligne par championnat (assets/championnats.json, relevé par tournois.py sur
    Play Hub), avec le Local Qualifier de la boutique quand elle est dans la liste communautaire (assets/boutiques.json).
    boutiques.js trie et filtre ces lignes, et dessine la carte et les chiffres à partir de leurs data-* : une seule source."""
    doc = json.loads((ASSETS / "boutiques.json").read_text(encoding="utf-8"))
    champs = json.loads((ASSETS / "championnats.json").read_text(encoding="utf-8"))
    france = json.loads((ASSETS / "france.json").read_text(encoding="utf-8"))
    jours = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    for b in doc["boutiques"]:
        if b["lq"] not in ("Nord", "Sud"):
            raise SystemExit(f"boutiques.json : qualifier inconnu pour {b['nom']} : {b['lq']}")
    liees = {b["playhub"]: b for b in doc["boutiques"] if "playhub" in b}
    evenements = sorted(champs["evenements"], key=lambda x: (x["debut"], x["heure"], x["id"]))

    def ligne(x: dict) -> str:
        lieu = champs["boutiques"][str(x["boutique"])]
        b = lieu | liees.get(x["boutique"], {})
        d = datetime.date.fromisoformat(x["debut"])
        genre = x.get("genre", "")                             # rien : championnat de set ; sinon qualificatif (Suisse), ligue ou tournoi
        avant = genre == "avant-premiere"
        lq = b.get("lq", "") if genre not in ("ligue", "tournoi", "avant-premiere") else ""
        marque = f"LQ {lq}" if lq else {"qualificatif": "Qualificatif", "ligue": "Ligue", "tournoi": "Tournoi", "avant-premiere": "Avant-première"}.get(genre, "")
        marque = f' <span class="lq">{marque}</span>' if marque else ""
        prix = f' · {x["prix"]:.2f}'.replace(".", ",").replace(",00", "") + (" €" if x["monnaie"] == "EUR" else " CHF") if x.get("prix") else ""
        details = f' · {x["format"]}{prix}' if avant else ""
        genres = "avant" if avant else "ligue" if genre in ("ligue", "tournoi") else "championnat" + (" qualif" if lq or genre else "")
        place = ""
        if lieu.get("lat") and lieu.get("lng"):
            place = f' data-x="{(lieu["lng"] - france["ouest"]) * france["kx"]:.1f}" data-y="{(france["nord"] - lieu["lat"]) * france["ky"]:.1f}"'
        # Un début à 21 h ou plus tard est le plus souvent une erreur de saisie sur Play Hub
        doute = ' <span class="doute">à vérifier</span>' if x["heure"] >= "21:00" else ""
        reste, etat, jauge = "", "inconnu", '<span class="info">Places non précisées</span>'
        if x["places"]:
            reste = max(0, x["places"] - x["inscrits"])
            etat = "plein" if not reste else "peu" if reste * 4 <= x["places"] else "libre"
            texte = f'{reste} place{"s" if reste > 1 else ""} libre{"s" if reste > 1 else ""}' if reste else "Complet"
            jauge = (f'<strong>{texte}</strong><span class="jauge" aria-hidden="true"><i style="width:{min(100, round(100 * x["inscrits"] / x["places"]))}%"></i></span>'
                     f'<span class="info">{x["inscrits"]} inscrit{"s" if x["inscrits"] > 1 else ""} sur {x["places"]}</span>')
        return (f'<li data-boutique="{x["boutique"]}" data-region="{slug(b["region"])}" data-lq="{lq.lower() or "autres"}" data-genre="{genres}" data-jour="{x["debut"]}" data-reste="{reste}"{place}>'
                f'<div class="ou"><strong>{e(b["nom"])}</strong>{marque}<span class="info"><span class="ville">{e(b["ville"])}</span>{" · " if b["ville"] else ""}{e(b["region"])}</span></div>'
                f'<div class="quand"><strong>{jours[d.weekday()]} {d.day} {mois[d.month - 1]}</strong><span class="info">{x["heure"].replace(":", " h ")}{doute}{details}</span></div>'
                f'<div class="places {etat}">{jauge}</div>'
                f'<a class="inscription" href="https://tcg.ravensburgerplay.com/events/{x["id"]}" target="_blank" rel="noopener" aria-label="Play Hub : {e(b["nom"])}, {d.day} {mois[d.month - 1]}">Play Hub<span class="invisible"> : {jours[d.weekday()]} {d.day} {mois[d.month - 1]} à {x["heure"].replace(":", " h ")}</span></a></li>')   # texte repris par sources.html : sans nom de boutique

    lignes = "\n".join(map(ligne, evenements))
    avec = {x["boutique"] for x in evenements}
    libres = sum(max(0, x["places"] - x["inscrits"]) for x in evenements if x["places"])
    complets = sum(1 for x in evenements if x["places"] and x["inscrits"] >= x["places"])
    # Boutiques des qualifiers sans championnat annoncé : liste repliée, pour ne pas les perdre
    sans = sorted((b for b in doc["boutiques"] if b.get("playhub") not in avec), key=lambda b: b["nom"].casefold())
    attente = "".join(f'<li>{e(b["nom"])} <span class="info">{e(", ".join(filter(None, (b.get("ville"), b["region"]))))} · LQ {b["lq"]}</span></li>' for b in sans)
    attente = f'<details class="sans-date"><summary>{len(sans)} boutiques de Local Qualifier sans championnat annoncé</summary><ul>{attente}</ul></details>' if sans else ""
    regions = sorted({(liees.get(i) or champs["boutiques"][str(i)])["region"] for i in avec}, key=slug)
    traces = "".join(f'<path data-region="{slug(n)}" d="{d}"/>' for n, d in france["regions"].items())
    choix = "".join(f'<option value="{slug(n)}">{e(n)}</option>' for n in regions)
    carte = f"""<div class="carte-boutiques" id="carte-boutiques" hidden>
<div class="carte-france"><svg viewBox="0 0 {france["largeur"]} {france["hauteur"]}" data-ouest="{france["ouest"]}" data-nord="{france["nord"]}" data-kx="{france["kx"]}" data-ky="{france["ky"]}" role="img" aria-label="Carte des boutiques de France et de Suisse romande qui ont un tournoi à venir. Le bouton Liste donne les mêmes tournois."><g class="regions-carte">{traces}</g><g class="moi-carte"></g><g class="points-carte"></g></svg>
<p class="info legende-carte"><span><i class="plein"></i>Au moins une boutique de Local Qualifier</span><span><i></i>Autres boutiques</span><span>Un nombre : plusieurs boutiques proches</span></p></div>
<div class="choix-carte" id="choix-carte" aria-live="polite"><p class="info">Touche un point pour voir les dates et t'inscrire. Choisis une région pour zoomer.</p></div>
</div>"""
    return f"""<h1>Tournois en boutique</h1>
<p class="chapo">Les avant-premières et les championnats de set à venir en France et en Suisse romande, avec la date, les places restantes et le lien d'inscription.</p>
<dl class="chiffres-champs"><div><dt>tournois à venir</dt><dd id="n-champs">{len(evenements)}</dd></div><div><dt>boutiques</dt><dd id="n-boutiques">{len(avec)}</dd></div><div><dt>places libres</dt><dd id="n-libres">{f"{libres:,}".replace(",", chr(0x202f))}</dd></div><div><dt>tournois complets</dt><dd id="n-complets">{complets}</dd></div></dl>
<p class="info">Places relevées sur Play Hub le {date_age(champs["releve"], 10)}. Elles partent vite : vérifie avant de te déplacer.</p>
<form class="filtre-boutiques" role="search" data-js>
<div class="champ large"><label for="filtre-boutique">Chercher une boutique, une ville ou une région</label><input type="search" id="filtre-boutique" autocomplete="off"></div>
<div class="champ"><label for="filtre-region">Région</label><select id="filtre-region" autocomplete="off"><option value="">Toutes les régions</option>{choix}</select></div>
<div class="champ"><label for="filtre-date">Dates</label><select id="filtre-date" autocomplete="off"><option value="">Toutes les dates</option><option value="7">Les 7 prochains jours</option><option value="14">Les 14 prochains jours</option><option value="30">Les 30 prochains jours</option></select></div>
<div class="champ"><label for="filtre-lq">Type</label><select id="filtre-lq" autocomplete="off"><option value="">Tous les tournois</option><option value="avant">Avant-premières</option><option value="championnat">Championnats de set</option><option value="qualif">Qualificatifs</option><option value="nord">Local Qualifier Nord</option><option value="sud">Local Qualifier Sud</option><option value="ligue">Ligues et petits tournois</option></select></div>
<div class="champ"><label for="filtre-rayon">Autour de moi</label><select id="filtre-rayon" autocomplete="off"><option value="">Partout</option><option value="25">À moins de 25 km</option><option value="50">À moins de 50 km</option><option value="100">À moins de 100 km</option><option value="200">À moins de 200 km</option></select></div>
<div class="champ"><label for="tri-champs">Trier par</label><select id="tri-champs" autocomplete="off"><option value="date">Date</option><option value="places">Places libres</option><option value="ville">Ville</option><option value="boutique">Boutique</option><option value="km" hidden disabled>Distance</option></select></div>
<label class="puce"><input type="checkbox" id="filtre-places" autocomplete="off"> Places restantes</label></form>
<div class="barre-champs" data-js><p class="info" id="compte-boutiques" aria-live="polite"></p>
<div class="vue-champs" role="group" aria-label="Affichage"><button type="button" data-vue="liste" aria-pressed="true">Liste</button><button type="button" data-vue="carte" aria-pressed="false">Carte</button></div></div>
{carte}
<h2 id="liste" class="invisible">Liste des tournois</h2>
<ul class="champs" id="champs">
{lignes}
</ul>
<div class="centre"><button type="button" id="plus-champs" hidden></button></div>
{attente}
<p class="note">Boutiques des Local Qualifiers : <a href="{e(doc["source"])}" target="_blank" rel="noopener">liste communautaire (feuille Google)</a>, relevée le {date_fr(doc["releve"])}. Tournois, inscrits et liens : Ravensburger Play Hub. « LQ » : boutique rattachée au Local Qualifier Nord ou Sud. Les ligues et petits tournois ne sont relevés qu'à moins de 95 km de Genève ; pour les autres, vois <a href="https://tcg.ravensburgerplay.com/events" target="_blank" rel="noopener">Play Hub</a>. « À vérifier » signale un début à 21 h ou plus tard, souvent une erreur de saisie. « Autour de moi » demande ta position à ton navigateur, au moment où tu choisis une distance : elle reste dans la page, le site ne la reçoit pas et ne la garde pas. Distances à vol d'oiseau. Contour des régions : IGN Admin Express, via <a href="https://github.com/gregoiredavid/france-geojson" target="_blank" rel="noopener">france-geojson</a>. Autre carte : <a href="https://lorcanahunter.com/championships#list" target="_blank" rel="noopener">les championnats sur Lorcanahunter</a>.</p>"""


def page_teams() -> str:
    """Équipes francophones (assets/teams.json, relevé à la main) : les plus en vue, puis par région, puis les équipes arrêtées.
    Filtrées par teams.js. Aucun classement : les effectifs et l'activité viennent de Lorcanahunter, à la date du relevé."""
    doc = json.loads((ASSETS / "teams.json").read_text(encoding="utf-8"))
    pays = {"Toute la France": 0, "Belgique": 2, "Suisse": 3, "Québec": 4, "À situer": 5}      # les régions françaises : 1

    def team(t: dict) -> str:
        lieu = (("Joue vers " if t.get("deduit") else "") + t["lieu"]) if t.get("lieu") else t["region"] if t.get("vedette") else ""
        taille = f'{t["joueurs"]} joueur{"s" if t["joueurs"] > 1 else ""}' if t.get("joueurs") else ""
        if t.get("tournois"):
            taille += f', {t["tournois"]} tournoi{"s" if t["tournois"] > 1 else ""} en trois mois'
        infos = "".join(f'<span class="info bloc">{e(x)}</span>' for x in (lieu, taille) if x)
        texte = f'<p>{e(t["texte"])}</p>' if t.get("texte") else ""
        liens = "".join(f'<a href="{e(u)}" target="_blank" rel="noopener" aria-label="{e(n)}, {e(t["nom"])}">{e(n)}</a>' for n, u in t.get("liens", {}).items())
        liens = f'<p class="liens-team">{liens}</p>' if liens else ""
        # Sans logo, un blason au tag de l'équipe ; son encre est tirée du nom, elle ne dit rien des decks joués
        encre = ("ambre", "amethyste", "emeraude", "rubis", "saphir", "acier")[sum(map(ord, t["nom"])) % 6]
        blason = (f'<img class="blason" src="logos-teams/{e(t["logo"])}" alt="" width="72" height="72" loading="lazy" decoding="async">' if t.get("logo")
                  else f'<span class="blason {encre}{" long" if len(t["tag"]) > 4 else ""}" aria-hidden="true">{e(t["tag"].strip(" ~_"))}</span>')
        niveau = "h3" if t.get("vedette") or t.get("arretee") else "h4"
        return (f'<li class="team" data-region="{slug(t["region"])}"><div class="tete-team">{blason}<div><{niveau}>{e(t["nom"])} <span class="tag-team">{e(t["tag"])}</span></{niveau}>{infos}</div></div>{texte}{liens}</li>')

    teams = doc["teams"]
    vues = sorted((t for t in teams if t.get("vedette")), key=lambda t: -t["tournois"])
    fin = [t for t in teams if t.get("arretee")]
    par = collections.defaultdict(list)
    for t in teams:
        if not t.get("vedette") and not t.get("arretee"):
            par[t["region"]].append(t)
    ordre = lambda r: (pays.get(r, 1), slug(r))
    blocs = "".join(f'<details class="bloc-teams region-teams"><summary><h3 id="{slug(r)}">{e(r)} <span class="info">({len(par[r])})</span></h3></summary><ul class="teams">{"".join(map(team, sorted(par[r], key=lambda t: slug(t["nom"]))))}</ul></details>' for r in sorted(par, key=ordre))
    choix = "".join(f'<option value="{slug(r)}">{e(r)}</option>' for r in sorted({t["region"] for t in teams if not t.get("arretee")}, key=ordre))
    return f"""<h1>Les teams francophones</h1>
<p class="chapo">{len(teams) - len(fin)} équipes Lorcana de France, de Belgique, de Suisse et du Québec. Trouve celle de ta région, ou celle que tu viens d'affronter.</p>
<form class="filtre-boutiques" role="search">
<div class="champ"><label for="filtre-team">Nom, tag ou ville</label><input type="search" id="filtre-team" autocomplete="off"></div>
<div class="champ"><label for="region-team">Région</label><select id="region-team" autocomplete="off"><option value="">Partout</option>{choix}</select></div>
<p class="info" id="compte-teams" aria-live="polite"></p></form>
<section class="bloc-teams"><h2 id="en-vue">Les plus en vue</h2><ul class="teams">{"".join(map(team, vues))}</ul></section>
<section class="groupe-teams"><h2 id="regions">Région par région</h2>{blocs}</section>
<section class="bloc-teams"><h2 id="arretees">Elles ont marqué la scène</h2><p class="info">Ces équipes n'existent plus, mais leurs tags reviennent encore dans les résultats.</p><ul class="teams">{"".join(map(team, fin))}</ul></section>
<p class="note">Relevé du {date_fr(doc["releve"])}. Joueurs et tournois : <a href="https://lorcanahunter.com/teams" target="_blank" rel="noopener">Lorcanahunter</a>, ou <a href="https://lorcahub.com/teams" target="_blank" rel="noopener">LorcaHub</a> pour les équipes qui n'y sont pas. Présentations : les équipes elles-mêmes. Chaque logo appartient à son équipe ; les autres blasons sont dessinés par le site. « Joue vers » : lieu déduit des villes de leurs derniers tournois. Cette liste n'est ni officielle ni complète, et ce n'est pas un classement. Une erreur, une équipe à ajouter ou à retirer ? Écris à <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>"""


# Pictos de la page Joueurs absents de Phosphor : dessinés ici dans le même style (aplat léger et trait de 16)
_TRAIT = 'fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"'
PICTOS_DLC = {
    "medaille": f'<circle cx="128" cy="164" r="60" opacity=".2"/><circle cx="128" cy="164" r="60" {_TRAIT}/><path d="M92,114 52,28H100L128,88 156,28H204L164,114M128,140V188" {_TRAIT}/>',
    "etoile": f'<polygon points="128,30 155,97 227,102 172,148 189,218 128,180 67,218 84,148 29,102 101,97" opacity=".2"/><polygon points="128,30 155,97 227,102 172,148 189,218 128,180 67,218 84,148 29,102 101,97" {_TRAIT}/>',
    "globe": f'<circle cx="128" cy="128" r="96" opacity=".2"/><circle cx="128" cy="128" r="96" {_TRAIT}/><ellipse cx="128" cy="128" rx="40" ry="96" {_TRAIT}/><path d="M37,96H219M37,160H219" {_TRAIT}/>',
    "flamme": f'<path d="M136,24C144,72 204,96 204,156A76,76 0 0 1 52,156C52,124 70,104 86,88 90,108 98,116 108,118 100,84 112,48 136,24Z" opacity=".2"/><path d="M136,24C144,72 204,96 204,156A76,76 0 0 1 52,156C52,124 70,104 86,88 90,108 98,116 108,118 100,84 112,48 136,24Z" {_TRAIT}/><path d="M128,196A36,36 0 0 0 164,160" {_TRAIT}/>',
    "gemme": f'<path d="M72,44H184L232,104 128,224 24,104Z" opacity=".3"/><path d="M72,44H184L232,104 128,224 24,104ZM24,104H232M96,104 128,44 160,104 128,224Z" {_TRAIT}/>',
    "point": '<path d="M128,84 172,128 128,172 84,128Z"/>'}


def picto_dlc(nom: str, classe: str = "") -> str:
    return f'<svg class="picto {classe}" viewBox="0 0 256 256" aria-hidden="true">{PICTOS_DLC.get(nom) or PICTOS[nom]}</svg>'


def page_forme_dlc() -> str:
    """Joueurs en forme en DLC (assets/forme-dlc.json, écrit par outils/forme_dlc.py) : trois paliers sans rang, dans l'ordre alphabétique."""
    doc = json.loads((ASSETS / "forme-dlc.json").read_text(encoding="utf-8"))
    T = doc["tournois"]
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    quand = lambda t: f'{mois[int(t["date"][5:7]) - 1]} {t["date"][:4]}'

    logos = {t["nom"]: t["logo"] for t in json.loads((ASSETS / "teams.json").read_text(encoding="utf-8"))["teams"] if t.get("logo")}
    rangs = {1: ("Vainqueur", "trophy"), 2: ("Finaliste", "medaille"), 4: ("Top 4", "medaille"), 8: ("Top 8", "etoile")}

    def joueur(j: dict, equipe: str = "") -> str:
        lignes = "".join(f'<li class="place-{k}">{picto_dlc(rangs.get(k, ("", "point"))[1])}<strong>{rangs.get(k, (f"Top {k}",))[0]}</strong> <span>{e(T[i]["nom"])} <span class="info">{quand(T[i])}</span></span></li>' for k, i in j["resultats"])
        icone, fait = j["exploit"]
        medaillon = (f'<img class="medaillon" src="logos-teams/{e(logos[equipe])}" alt="" width="52" height="52" loading="lazy" decoding="async">' if equipe in logos
                     else f'<span class="medaillon">{picto_dlc(icone)}</span>')
        return (f'<li class="team joueur-dlc"><div class="tete-joueur">{medaillon}<div><h3>{e(j["nom"])}</h3><span class="info">{e(f"{equipe} · {fait}" if equipe else fait)}</span></div></div>'
                f'<ul class="resultats-dlc">{lignes}</ul></li>')
    textes = {"legendaires": ("Légendaires", "Dans les dix premiers, quel que soit le calcul."), "super-rares": ("Super rares", "Toujours dans les vingt premiers."), "rares": ("Rares", "Toujours dans les quarante premiers.")}
    paliers = "".join(f'<section class="palier-{p["id"]}"><h2 id="{p["id"]}">{picto_dlc("gemme", "gemme")}{textes[p["id"]][0]} <span class="info">({len(p["joueurs"])})</span></h2><p>{textes[p["id"]][1]}</p><ul class="teams">{"".join(map(joueur, p["joueurs"]))}</ul></section>' for p in doc["paliers"])
    gagnants = "".join(f'<tr><th scope="row"><a href="{e(t["url"])}" target="_blank" rel="noopener">{e(t["nom"])}</a></th><td>{quand(t)}</td><td>{picto_dlc("trophy") if t["vainqueur"] else ""}{e(t["vainqueur"]) or "–"}</td><td class="n">{f"{t['n']:,}".replace(",", " ")}</td></tr>' for t in T.values())
    equipes = "".join(joueur(j, q["nom"]) for q in doc["equipes"] for j in q["joueurs"])
    dates = sorted(t["date"] for t in T.values())
    return f"""<h1>Joueurs en forme en DLC</h1>
<p class="chapo">Les joueurs les plus réguliers des grands tournois Lorcana, en trois paliers. À l'intérieur d'un palier, l'ordre est alphabétique.</p>
<p class="actions"><a href="#vainqueurs">Derniers vainqueurs</a><a href="#francophones">Teams francophones</a><a href="#calcul">Comment c'est calculé</a></p>
{paliers}
<section><h2 id="vainqueurs">Les derniers vainqueurs</h2><div class="tableau"><table class="vainqueurs-dlc"><thead><tr><th scope="col">Tournoi</th><th scope="col">Date</th><th scope="col">Vainqueur</th><th scope="col" class="n">Joueurs</th></tr></thead><tbody>{gagnants}</tbody></table></div></section>
<section><h2 id="francophones">Dans les teams francophones</h2><p>Les joueurs qui portent le tag d'une <a href="teams.html">team francophone</a> et ont fini au moins une fois dans les seize premiers. Le tag dit l'équipe, pas la nationalité.</p><ul class="teams">{equipes}</ul></section>
<section><h2 id="calcul">Comment c'est calculé</h2>
<ul class="texte-libre"><li>{len(T)} tournois, {"d’" if quand({"date": dates[0]})[0] in "ao" else "de "}{quand({"date": dates[0]})} à {quand({"date": dates[-1]})}, et {doc["joueurs"]} joueurs, à partir des 32 premiers de chaque tournoi. La place vient du score de la phase finale, et les vainqueurs ont été comparés au <a href="https://lorcanaplayer.com/disney-lorcana-challenge-season-2-tracker/" target="_blank" rel="noopener">suivi de Lorcana Player</a> et aux récaps officiels.</li>
<li>Une meilleure place, un tournoi plus grand et un résultat plus récent comptent davantage. On garde les cinq meilleurs résultats de chacun.</li>
<li>Le même classement est refait de sept façons différentes. L'ordre exact change d'un calcul à l'autre : c'est pour cela qu'il n'y a pas de rang ici. Le palier retient la plus mauvaise place de chaque joueur.</li>
<li>Les tournois dont la phase finale n'est pas relevée ne comptent pas (Singapour, Hong Kong, Taipei, le championnat d'Asie et les seconds tournois de Gand et de Londres), ni les qualifications de dernière chance.</li></ul>
<p class="note">Relevé du {date_fr(doc["releve"])}. Résultats : <a href="https://lorcanahunter.com/disney-lorcana-challenge/top32" target="_blank" rel="noopener">Lorcanahunter</a>. Les noms sont ceux donnés en tournoi. Cette page mesure des résultats en grand tournoi, pas le niveau d'un joueur, et n'a rien d'officiel. Tu y figures et tu préfères ne pas y être, ou tu vois une erreur ? Écris à <a href="mailto:{CONTACT}">{CONTACT}</a>.</p></section>"""


def lire_strips() -> list:
    return json.loads((ASSETS / "strips.json").read_text(encoding="utf-8"))["episodes"]


def page_strips() -> str:
    """« L'Atelier d'encre » : les vidéos, les scènes animées de strips.py, puis la BD de assets/strips.json."""
    episodes = lire_strips()
    ids = [x["id"] for x in episodes]
    if len(set(ids)) != len(ids):
        raise SystemExit("strips.json : deux épisodes ont le même id")
    blocs = []
    for ep in episodes:
        cases = "".join(f'<li>{svg}</li>' for svg in STRIPS.episode(ep))
        blocs.append(f'<article class="strip" id="{e(ep["id"])}"><h3>{e(ep["titre"])}</h3>'
                     f'<ol class="planches">{cases}</ol>'
                     f'<p class="morale"><strong>La morale :</strong> {e(ep["morale"])} <a href="{e(ep["lecon"])}">La leçon de l\'école</a></p></article>')
    films, episodes_animes = blocs_video(), []
    for fabrique in STRIPS.ANIMES:
        titre, svg, css, texte = fabrique()
        ident = fabrique.__name__.removeprefix("anime_")
        episodes_animes.append(f'<article class="episode-anime"><h3>{e(titre)}</h3><style>{css}</style><figure class="anime" id="anim-{ident}">{svg}</figure>'
                               f'<p class="actions"><button type="button" class="lancer-anime" aria-controls="anim-{ident}">Lancer l\'épisode</button></p>'
                               f'<details><summary>Le texte de l\'épisode</summary><ol>{"".join(f"<li>{e(t)}</li>" for t in texte)}</ol></details></article>')
    galerie = "".join(f'<li><figure><img src="gardien-{q}.svg" alt="" width="220" height="200" loading="lazy" decoding="async"><figcaption><strong>{e(v[0])}</strong> <span>{e(v[6][0].upper() + v[6][1:])}</span> <span class="info">{pastilles(list(v[2]))}</span><span>{e(v[3])}</span><a href="{GUIDES[v[1]]}">Le guide de son deck</a></figcaption></figure></li>'
                      for q, v in STRIPS.GARDIENS.items())
    return f"""<h1>L'Atelier d'encre</h1>
<p class="chapo">Huit gardiens d'encre jouent les règles et les petites misères des joueurs de Lorcana, en moins de trente secondes.</p>
<section class="en-mouvement" aria-labelledby="videos"><h2 id="videos">Les vidéos</h2>
<div class="rangee-films">{"".join(films)}</div>
<p class="actions"><a href="{CHAINE}" target="_blank" rel="noopener">Toutes nos vidéos sur YouTube</a></p>
<h2 id="animations">Les règles animées, sans le son</h2>
<div class="rangee-animes">{"".join(episodes_animes)}</div></section>
<h2 id="bd">La BD</h2>
{"".join(blocs)}
<section class="en-mouvement" aria-labelledby="mouvement"><h2 id="mouvement">Les gardiens d’encre</h2>
<p class="texte-libre">Un par grand deck du chapitre. Chacun porte les deux encres de son deck.</p>
<ul class="gardiens">{galerie}</ul></section>
<p class="note">Personnages et dessins originaux, créés pour ce site. Un nouvel épisode s'annonce dans les <a href="index.html#quoi-de-neuf">nouveautés</a>.</p>"""


def blocs_video() -> list:
    """Les épisodes vidéo en tête des épisodes animés ; seulement ceux que video.py --site a écrits dans docs/videos/. Rien ne se charge avant la lecture, sauf l'image."""
    return [f'<article class="episode-anime episode-video" id="{v.ID}"><h3>{e(v.TITRE)}</h3><p class="info">Vidéo avec le son, {v.DUREE:.0f} secondes</p>'
            f'<video controls playsinline preload="none" width="720" height="1280" poster="videos/{v.ID}.jpg" src="videos/{v.ID}.mp4" aria-label="{e(v.TITRE)}, épisode animé"></video>'
            f'<details><summary>Le texte de l\'épisode</summary><ol>{"".join(f"<li>{e(t)}</li>" for t in v.TEXTE)}</ol></details>{v.SUITE}</article>'
            for v in VIDEOS if (DOCS / "videos" / f"{v.ID}.mp4").exists()]


def titres_puzzles() -> dict:
    return {x["id"]: x["titre"] for x in json.loads((ASSETS / "puzzles.json").read_text(encoding="utf-8"))["puzzles"]}


def page_ecole() -> str:
    """Sommaire de l'École de stratégie : une carte par leçon, dans l'ordre de ecole.json."""
    cartes = "".join(f'<li><a class="carte-lecon" href="ecole-{l["id"]}.html"><span class="numero">Leçon {i}</span><strong>{e(l["titre"])}</strong>'
                     f'<span>{e(l["resume"])}</span></a></li>' for i, l in enumerate(ECOLE, 1))
    return f"""<h1>École de stratégie</h1>
<p class="chapo">Huit leçons pour mieux jouer, quel que soit ton deck : l'encre, la course au Lore, les défis, le tempo, les menaces, le mulligan, la construction et le tournoi. Chaque leçon se termine par un puzzle pour t'exercer.</p>
<p class="texte-libre">Tu débutes ? Commence par <a href="apprendre.html">Apprendre à jouer</a> : ces leçons supposent que tu connais déjà les règles. Les mots soulignés en pointillé mènent à leur définition dans l'<a href="encyclopedie.html">encyclopédie</a>.</p>
<ol class="lecons">{cartes}</ol>
<h2 id="ensuite">Et ensuite ?</h2>
<p class="texte-libre">Chaque deck du méta a son guide : moteur, main de départ, plan contre chaque adversaire. Commence par la <a href="tier-list.html">tier list</a> pour voir lesquels jouer en ce moment, puis entraîne-toi avec l'<a href="mulligan.html">entraîneur de mulligan</a> et les <a href="puzzles.html">puzzles</a>.</p>"""


def page_lecon(base: dict, i: int) -> str:
    """Une leçon : son texte (assets/ecole/<id>.html), ses puzzles d'exercice, puis la leçon précédente et la suivante."""
    l = ECOLE[i]
    corps, citees = rendre(base, f"ecole/{l['id']}.html")
    titres = titres_puzzles()
    for pid in l["puzzles"]:
        if pid not in titres:
            raise SystemExit(f"ecole.json : puzzle inconnu dans la leçon {l['id']} : {pid}")
    if l["puzzles"]:
        liens = "".join(f'<li><a href="puzzles.html#{pid}">{e(titres[pid])}</a></li>' for pid in l["puzzles"])
        corps += f'\n<h2 id="exercice">Mets-toi à l\'épreuve</h2>\n<p class="texte-libre">Applique la leçon sur une situation de partie :</p>\n<ul class="exercices">{liens}</ul>\n'
    avant = f'<a href="ecole-{ECOLE[i - 1]["id"]}.html" rel="prev"><span>Leçon précédente</span>{e(ECOLE[i - 1]["titre"])}</a>' if i else '<a href="ecole.html"><span>Retour</span>Sommaire de l\'école</a>'
    apres = f'<a href="ecole-{ECOLE[i + 1]["id"]}.html" rel="next"><span>Leçon suivante</span>{e(ECOLE[i + 1]["titre"])}</a>' if i + 1 < len(ECOLE) else '<a href="tier-list.html"><span>Pour finir</span>La tier list du chapitre</a>'
    corps += f'\n<nav class="suite-lecons" aria-label="Autres leçons">{avant}{apres}</nav>\n'
    return f"{corps}\n{donnees_page(citees, base)}"


def page_mot(base: dict, mots: list, decks: list, i: int) -> str:
    """Un mot-clé (assets/mots.json) : son texte, des cartes en image, les decks du site qui le jouent, puis les autres pages."""
    m = MOTS[i]
    regle = next((x for x in mots if x["nom"] == m["mot"]), None) or sys.exit(f"mots.json : mot-clé inconnu : {m['mot']}")
    corps, citees = rendre(base, f"mots/{m['id']}.html")
    par_cle = {c["cle"]: c for c in base["cartes"]}
    figures = ""
    for en in m["cartes"]:
        c = par_cle.get(cle(en)) or sys.exit(f"mots.json : carte inconnue : {en}")
        if m["mot"] not in c["mots"]:
            sys.exit(f"mots.json : {en} n'a pas {m['mot']}")
        if c not in citees:
            citees.append(c)
        figures += (f'<figure class="exemple-carte"><button type="button" class="carte" data-i="{citees.index(c)}" aria-label="Voir {e(c["nom"])} en grand">'
                    f'<img src="{e(base["images"] + c["imp"][0]["mini"])}" alt="" width="367" height="512" loading="lazy"></button><figcaption>{e(c["nom"])}</figcaption></figure>')
    n = sum(m["mot"] in c["mots"] for c in base["cartes"] if c["core"])
    joues = "".join(f'<li><a href="{d["slug"]}.html">{e(d["titre"])}</a> : {q} cartes sur {d["total"]}</li>' for q, d in
                    sorted(((sum(q for q, c in d["liste"] if m["mot"] in c["mots"]), d) for d in decks), key=lambda x: -x[0])[:5] if q > 1)
    autres = "".join(f'<a href="mot-{x["id"]}.html">{e(x["mot"])}</a>' for x in MOTS if x is not m)
    exercices = "".join(f'<li><a href="puzzles.html#{pid}">{e(t)}</a></li>' for pid, t in puzzles_par_mot(mots)[m["mot"]])
    if exercices:
        exercices = f'<h2 id="entrainer">S\'entraîner sur {e(m["mot"])}</h2>\n<ul class="texte">{exercices}</ul>\n'
    return f"""{corps}
<h2 id="cartes">Des cartes avec {e(m["mot"])}</h2>
<p class="texte-libre">En anglais, le mot-clé s'appelle <span lang="en">{e(regle["en"])}</span>. <a href="{e("cartes.html?" + urllib.parse.urlencode({"mot": m["mot"], "core": 1}))}">Voir les {n} cartes légales en Core</a>.</p>
<div class="exemples">{figures}</div>
{exercices}<h2 id="decks">Les decks du site qui en jouent le plus</h2>
<ul class="texte">{joues}</ul>
<h2 id="autres">Les autres mots-clés expliqués</h2>
<p class="actions">{autres}<a href="regles.html#mots">Les {len(mots)} mots-clés</a><a href="quiz.html">Le quiz</a></p>
<p class="note">Texte comparé aux <a href="{REGLES_FR}" target="_blank" rel="noopener">règles complètes</a> version 2.3.0 le {date_fr(m["relu"])}. En tournoi, c'est l'arbitre qui tranche.</p>
{donnees_page(citees, base)}"""


TIERS = {"S": "Les decks à battre", "A": "Solides, à prévoir dans ta préparation", "B": "Jouables, avec un plan précis", "C": "À surveiller"}


def page_tierlist(base: dict, m: dict, matchups: dict) -> str:
    """Tier list datée (assets/tierlist.json) : un avis du site, appuyé sur la part de méta (meta.json → part) et les verdicts des guides."""
    doc = json.loads((ASSETS / "tierlist.json").read_text(encoding="utf-8"))
    par_id = {a["id"]: a for a in m["archetypes"]}
    decks, avis = avis_guides(m, matchups)
    guide_de = {a["id"]: f for f, a in decks}
    parts, vus, blocs = parts_decks(m), set(), []
    for t in doc["tiers"]:
        if t["rang"] not in TIERS:
            raise SystemExit(f"tierlist.json : rang inconnu : {t['rang']}")
        fiches = []
        for d in t["decks"]:
            a = par_id.get(d["archetype"]) or sys.exit(f"tierlist.json : archétype inconnu : {d['archetype']}")
            vus.add(a["id"])
            part = parts[a["id"]]
            f = guide_de.get(a["id"])
            bilan = ""
            if f:
                rangee = [v for (g, _), vs in avis.items() if g == f for v in vs]
                pour, contre = sum(VERDICTS[v][1] == "pour" for v in rangee), sum(VERDICTS[v][1] == "contre" for v in rangee)
                s_ = lambda n: "s" * (n > 1)
                bilan = (f'<li>D\'après son guide, contre les autres decks à guide : <b>{pour}</b> matchup{s_(pour)} favorable{s_(pour)}, '
                         f'<b>{len(rangee) - pour - contre}</b> équilibré{s_(len(rangee) - pour - contre)} ou incertain{s_(len(rangee) - pour - contre)}, <b>{contre}</b> défavorable{s_(contre)}.</li>')
            liens = [f'<a href="{e(f)}">Son guide</a>'] if f else []
            liens.append(f'<a href="meta.html#{e(a["id"])}">Sa fiche du méta</a>')
            fiches.append(f'<article class="fiche-tier" id="{e(a["id"])}">{embleme_du_deck(a["id"], 104) if a["id"] in GUIDES else ""}<h3>{e(a["nom"])} {pastilles(a["encres"])}</h3>'
                          f'<p>{d["pourquoi"]}</p><ul class="chiffres-tier">'
                          + (f'<li><b>{nombre(part)} %</b> des decks à Tampa.</li>' if part else "")
                          + f'{bilan}</ul><p class="liens-fiche">{" · ".join(liens)}</p></article>')
        blocs.append(f'<section class="tier tier-{t["rang"].lower()}"><h2 id="tier-{t["rang"].lower()}"><span class="rang">{t["rang"]}</span> {e(TIERS[t["rang"]])}</h2>{"".join(fiches)}</section>')
    manquants = [a["id"] for a in m["archetypes"] if a["id"] not in vus]
    if manquants:
        raise SystemExit(f"tierlist.json : archétypes du méta absents : {', '.join(manquants)}")
    corps, citees = rendre(base, "tierlist.json", "\n".join(blocs))
    rangs = "".join(f'<a href="#tier-{t["rang"].lower()}">{t["rang"]}</a>' for t in doc["tiers"])
    return f"""<h1>Tier list Disney Lorcana, chapitre {m['chapitre']}</h1>
<p class="chapo">Les decks du format Core classés par force, au {date_fr(doc['date'])}. Un avis du site, appuyé sur les grands tournois, la part de chaque deck et les matchups de nos guides : à recouper avec tes propres parties.</p>
<p class="actions">{rangs}<a href="#methode">La méthode</a></p>
{corps}
<h2 id="methode">Comment ce classement est fait</h2>
<div class="texte-libre">{doc['methode']}</div>
<p class="texte-libre">Mis à jour chaque semaine avec le <a href="meta.html">méta du chapitre</a>.</p>
{jargon("Tier list", "Méta", "Conversion", "Archétype")}
{donnees_page(citees, base)}"""



def page_antiseche(base: dict, m: dict, matchups: dict) -> str:
    """Une fiche courte par deck qui a un guide : la main de départ (tirée de la section #depart du guide) et une ligne
    par adversaire (tableau #matchups du guide, ou matchups.json pour Leviathan), à lire entre deux rondes ou à imprimer."""
    decks, _ = avis_guides(m, matchups)
    parts = parts_decks(m)
    par_guide = {f: a for f, a in decks}

    def part(aid):
        return f'<span class="part">{nombre(parts[aid])} % à Tampa</span>' if aid in parts else ""

    choix, fiches = "", ""
    for f, a in decks:
        source = "guide-corps.html" if f == "guide.html" else f"{f[:-5]}-corps.html"
        corps = (ASSETS / source).read_text(encoding="utf-8")
        i = corps.index('id="depart"')
        depart = corps[i:corps.index("<h2", i + 5)]
        listes = {h: re.findall(r"<li(?: class=\"sans-image\")?>(.*?)</li>", ul, re.S) for h, ul in re.findall(r"<h3>(.*?)</h3><ul>(.*?)</ul>", depart, re.S)}
        if set(listes) != {"À garder", "À renvoyer"}:
            raise SystemExit(f"{source} : la section #depart doit avoir « À garder » et « À renvoyer »")
        main = "".join(f'<div><h3>{h}</h3><ul>{"".join(f"<li>{e(en_texte(x, base))}</li>" for x in listes[h])}</ul></div>' for h in ("À garder", "À renvoyer"))
        lignes = []
        if f == "guide.html":
            for x in sorted(matchups["matchups"], key=lambda x: -parts.get(x.get("archetype"), 0)):
                conseils = [x["resume"]] + x["plan"][:2]
                lignes.append((x["nom"], x["verdict"], part(x.get("archetype")), conseils, preuve_leviathan(x)))
        else:
            i = corps.index('id="matchups"')
            table = corps[i:corps.index("</table>", i)]
            rangs = []
            for th, td, plan in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td><td>(.*?)</td></tr>', table, re.S):
                cible = re.search(r'href="(guide[^"#]*\.html)"', th)
                aid = par_guide[cible[1]]["id"] if cible and cible[1] in par_guide else (a["id"] if en_texte(th, base) == "Miroir" else None)
                rangs.append((-parts.get(aid, 0), len(rangs), (en_texte(th, base), NUANCES.get(td, td), part(aid), [en_texte(plan, base)], preuve_ligne(plan, source, a["id"], td))))
            lignes = [r[2] for r in sorted(rangs)]
        adv = "".join(f'<li><p class="adversaire"><strong>{e(n)}</strong> {verdict(v)} {p}</p>{pr}{"".join(f"<p>{e(en_texte(c, base))}</p>" for c in cs)}</li>'
                      for n, v, p, cs, pr in lignes)
        nom = a["nom"]
        choix += f'<button type="button" data-deck="{e(a["id"])}" aria-pressed="false">{e(nom)}</button>'
        fiches += (f'<section class="antiseche" id="as-{e(a["id"])}" data-deck="{e(a["id"])}"><h2>{e(nom)} {pastilles(a["encres"])}</h2>'
                   f'<p class="note">Résumé du <a href="{e(f)}">guide</a>{" et des <a href=\"matchups.html\">matchups</a>" if f == "guide.html" else ""}. '
                   f'Adversaires du plus joué au moins joué (part de chaque deck à Tampa).</p>'
                   f'<h3 class="titre-bloc">Main de départ</h3><div class="duo main-depart">{main}</div>'
                   f'<h3 class="titre-bloc">Contre qui je joue</h3><ol class="adversaires">{adv}</ol></section>\n')
    return f"""<h1>Antisèche de tournoi</h1>
<p class="chapo">Le guide d'un deck en une page : la main à garder et le plan contre chaque adversaire, à relire entre deux rondes.</p>
<div class="choix-antiseche" role="group" aria-label="Choisir le deck">{choix}</div>
<p class="actions"><button type="button" class="second" id="imprimer" data-js>Imprimer cette fiche</button></p>
{fiches}<p class="note">Fiches générées à partir des guides : elles changent quand un guide change. Part des decks : {e(m["parts"]["source"])}, relevée le {date_fr(m["parts"]["releve"])}.</p>
{LEGENDE_PREUVE}"""


def page_mulligan(base: dict, m: dict, matchups: dict, decks: list) -> str:
    """Entraîneur de mulligan (assets/mulligan.js) : une main, un adversaire tiré selon le méta, un ordre de jeu ;
    la correction suit les règles de assets/mulligan.json, tirées des sections « main de départ » des guides."""
    doc = json.loads((ASSETS / "mulligan.json").read_text(encoding="utf-8"))
    archetypes = {a["id"]: a for a in m["archetypes"]}
    par_cle = {c["cle"]: c for c in base["cartes"]}
    par_slug = {d["slug"]: d for d in decks}
    tous, indice = [], {}
    donnees = {}
    for aid, x in doc["decks"].items():
        if aid not in archetypes:
            raise SystemExit(f"mulligan.json : archétype inconnu : {aid}")
        listes = []
        for slug in x["listes"]:
            d = par_slug.get(slug) or sys.exit(f"mulligan.json : liste inconnue : {slug}")
            for _, c in d["liste"]:
                if c["cle"] not in indice:
                    indice[c["cle"]] = len(tous)
                    tous.append(c)
            listes.append({"slug": slug, "titre": d["titre"], "cartes": [[indice[c["cle"]], q] for q, c in d["liste"]]})
        dans_listes = {c["cle"] for slug in x["listes"] for _, c in par_slug[slug]["liste"]}

        def cles(noms):
            for n in noms:
                if cle(n) not in par_cle:
                    raise SystemExit(f"mulligan.json ({aid}) : carte inconnue : {n}")
                if cle(n) not in dans_listes:
                    print(f"mulligan.json ({aid}) : {n} n'est dans aucune de ses listes (règle sans effet)")
            return [cle(n) for n in noms]

        def adversaires(ids):
            ids = [i for x in ids for i in (doc["agressifs"] if x == "@agressifs" else [x])]
            for i in ids:
                if i not in archetypes:
                    raise SystemExit(f"mulligan.json ({aid}) : archétype inconnu : {i}")
            return ids

        regles = []
        for r in x["regles"]:
            if r["conseil"] not in ("garder", "renvoyer", "libre"):
                raise SystemExit(f"mulligan.json ({aid}) : conseil inconnu : {r['conseil']}")
            regles.append({k: v for k, v in r.items() if k != "cartes"} | {"cles": cles(r["cartes"])}
                          | ({"contre": adversaires(r["contre"])} if "contre" in r else {}) | ({"sauf_contre": adversaires(r["sauf_contre"])} if "sauf_contre" in r else {}) | ({"avec": cles(r["avec"])} if "avec" in r else {}))
        mains = [{k: v for k, v in h.items() if k != "cartes"} | ({"cles": cles(h["cartes"])} if "cartes" in h else {}) for h in x["mains"]]
        a = archetypes[aid]
        donnees[aid] = {"nom": a["nom"], "guide": "guide.html" if aid == "leviathan" else a.get("lien", ""), "listes": listes, "regles": regles, "mains": mains}
    parts = parts_decks(m)
    adv = [{"id": a["id"], "nom": a["nom"], "poids": parts[a["id"]]} for a in m["archetypes"]]
    choix = "".join(f'<button type="button" data-deck="{e(i)}" aria-pressed="false">{e(x["nom"])}</button>' for i, x in donnees.items())
    return f"""<h1>Entraîneur de mulligan</h1>
<p class="chapo">Une main de 7 cartes, un adversaire tiré selon le méta et un ordre de jeu : choisis les cartes à renvoyer, puis compare avec les conseils du guide.</p>
<p class="texte-libre"><strong>Tu débutes ?</strong> Garde les cartes qui coûtent 1 à 3 encres et renvoie le reste. Sur des centaines de parties jouées par des bots, cette règle simple a fait jeu égal avec les consignes détaillées des guides. Les consignes servent ensuite à t'adapter à l'adversaire.</p>
<div class="choix-mulligan" role="group" aria-label="Choisir le deck">{choix}</div>
<p class="liste-mulligan"><label>Liste <select id="liste-mulligan"></select></label></p>
<section id="mulligan" class="mulligan" aria-live="polite">
<p class="situation" id="situation"></p>
<ul class="main-mulligan" id="main-mulligan"></ul>
<p class="actions"><button type="button" id="valider-mulligan" disabled>Valider</button>
<button type="button" class="second" id="nouvelle-mulligan">Nouvelle main</button></p>
<div id="correction" class="correction" hidden></div>
<p class="score-mulligan" id="score-mulligan"></p>
</section>
<p class="note">Touche une carte pour la renvoyer sous ta pioche. La correction ne note que les cartes sur lesquelles le guide tranche ; les autres sont « au choix ». Le score reste dans ce navigateur. Les règles viennent de la section « Choisir ta main de départ » de chaque guide : relis-la sur la page du guide, ou dans l'<a href="antiseche.html">antisèche</a>.</p>
<h2 id="regle-mulligan">Le mulligan à Disney Lorcana</h2>
<p class="texte-libre">Au début de la partie, tu pioches sept cartes. Tu peux en changer une seule fois : mets les cartes de ton choix sous ta pioche, pioches-en autant, puis mélange. Tu choisis carte par carte, sans devoir tout renvoyer.</p>
<p class="texte-libre">Une bonne main a de quoi encrer et de quoi jouer dans les premiers tours. Le reste dépend de ton deck, de l'adversaire et de qui commence : c'est ce que cet outil fait travailler. Pour la méthode, lis la leçon <a href="ecole-mulligan.html">Garder ou renvoyer sa main de départ</a> ; pour les chiffres, le <a href="pioche.html">calcul des chances de pioche</a>.</p>
<script type="application/json" id="mulligan-donnees">{json_page({"decks": donnees, "adversaires": adv})}</script>
{donnees_page(tous, base)}"""


def schema_matchups(m: dict, matchups: dict) -> str:
    """Schéma « qui bat qui » : une flèche va du deck favori vers le deck défavorisé.
    Pour chaque paire, l'avis des deux guides est combiné : poids du premier moins poids du second (POIDS)."""
    decks, avis = avis_guides(m, matchups)
    court = {"Circle of Life et chansons": "Circle of Life", "Émeraude/Acier évasif": "Émeraude/Acier",
             "Rétro vert-violet": "Rétro"}

    def poids(f, g):
        vs = list(dict.fromkeys(avis.get((f, g), [])))
        return None if not vs else (POIDS.get(vs[0], 0) if len(vs) == 1 else 0)

    liens, bilan = [], {f: [0, 0, 0] for f, _ in decks}       # (gagnant, perdant, écart) ; bilan = victoires, défaites, égalités
    for i, (f, _) in enumerate(decks):
        for g, _ in decks[i + 1:]:
            x, y = poids(f, g), poids(g, f)
            if x is None and y is None:
                continue
            ecart = (x or 0) - (y or 0)
            if ecart == 0:
                bilan[f][2] += 1
                bilan[g][2] += 1
                continue
            gagnant, perdant = (f, g) if ecart > 0 else (g, f)
            liens.append((gagnant, perdant, abs(ecart)))
            bilan[gagnant][0] += 1
            bilan[perdant][1] += 1
    n, cx, cy, r_cercle, r_noeud = len(decks), 450, 300, 200, 30
    pos = {}
    for i, (f, _) in enumerate(decks):
        angle = math.radians(-90 + 360 * i / n)
        pos[f] = (math.cos(angle), math.sin(angle))
    point = lambda f, rayon=r_cercle: (cx + rayon * pos[f][0], cy + rayon * pos[f][1])
    nom = {f: a["nom"] for f, a in decks}
    niveau = lambda d: "fort" if d >= 3 else "net" if d == 2 else "leger"
    fleches = ""
    for gagnant, perdant, d in sorted(liens, key=lambda t: t[2]):
        (x1, y1), (x2, y2) = point(gagnant), point(perdant)
        lg = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / lg, (y2 - y1) / lg
        a1, a2 = r_noeud + 4, r_noeud + 9
        fleches += (f'<line class="fleche {niveau(d)}" data-de="{e(gagnant)}" data-vers="{e(perdant)}" x1="{x1 + ux * a1:.1f}" y1="{y1 + uy * a1:.1f}" '
                    f'x2="{x2 - ux * a2:.1f}" y2="{y2 - uy * a2:.1f}" marker-end="url(#pointe)"><title>{e(nom[gagnant])} bat {e(nom[perdant])}</title></line>')
    noeuds = ""
    for f, a in decks:
        x, y = point(f)
        c1, c2 = (classe(t) for t in (a["encres"] + a["encres"])[:2])
        lx, ly = point(f, r_cercle + r_noeud + 14)
        ancre = "start" if pos[f][0] > 0.3 else "end" if pos[f][0] < -0.3 else "middle"
        if ancre == "middle":
            ly += 14 if pos[f][1] > 0 else -22
        v, dft, eg = bilan[f]
        noeuds += (f'<a class="noeud" href="{e(f)}" data-id="{e(f)}"><title>{e(nom[f])} : {v} favorable{"s" if v > 1 else ""}, {dft} défavorable{"s" if dft > 1 else ""}</title>'
                   f'<path class="{c1}" d="M{x:.1f},{y - r_noeud:.1f} A{r_noeud},{r_noeud} 0 0 0 {x:.1f},{y + r_noeud:.1f} Z"/>'
                   f'<path class="{c2}" d="M{x:.1f},{y - r_noeud:.1f} A{r_noeud},{r_noeud} 0 0 1 {x:.1f},{y + r_noeud:.1f} Z"/>'
                   f'<circle class="bord" cx="{x:.1f}" cy="{y:.1f}" r="{r_noeud}"/>'
                   f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{ancre}"><tspan class="nom-noeud">{e(court.get(nom[f], nom[f]))}</tspan>'
                   f'<tspan x="{lx:.1f}" dy="18" class="bilan-noeud">{v} ▲ · {dft} ▼</tspan></text></a>')
    # La même chose en texte, deck par deck (lecteurs d'écran, petits écrans)
    texte, choix = "", ""
    for f, a in sorted(decks, key=lambda t: (-(bilan[t[0]][0] - bilan[t[0]][1]), nom[t[0]])):
        pastille = lambda x, d: f'<span class="contre-qui{" fort" if d >= 3 else ""}">{e(court.get(nom[x], nom[x]))}{" (net)" if d >= 3 else ""}</span>'
        bat = [pastille(p, d) for g, p, d in sorted(liens, key=lambda t: -t[2]) if g == f]
        perd = [pastille(g, d) for g, p, d in sorted(liens, key=lambda t: -t[2]) if p == f]
        v, dft, _ = bilan[f]
        texte += (f'<li data-id="{e(f)}"><span><a href="{e(f)}"><strong>{e(nom[f])}</strong></a> <span class="solde">{v - dft:+d}</span></span>'.replace(">-", ">−").replace(">+0<", ">0<")
                  + f'<span class="ligne-bat"><span class="mot-bat">▲ Bat</span> {" ".join(bat) or "personne"}</span>'
                  f'<span class="ligne-perd"><span class="mot-perd">▼ Perd contre</span> {" ".join(perd) or "personne"}</span></li>')
        choix += f'<button type="button" data-id="{e(f)}" aria-pressed="false">{e(court.get(nom[f], nom[f]))}</button>'
    return f"""<h3 id="schema">Le schéma des matchups</h3>
<p class="texte-libre">Chaque flèche va du deck favori vers le deck qu'il bat. Pour chaque paire, on met en balance l'avis des deux guides. Une paire sans flèche est équilibrée. Sous chaque deck : ses matchups favorables (▲) et défavorables (▼). Choisis un deck pour ne voir que ses flèches : en vert ceux qu'il bat, en rouge ceux qui le battent.</p>
<div class="choix-schema" role="group" aria-label="Voir les matchups d'un deck"><button type="button" data-id="" aria-pressed="true">Tous</button>{choix}</div>
<p class="legende-schema" aria-hidden="true"><svg viewBox="0 0 60 12" width="60" height="12"><line x1="2" y1="6" x2="50" y2="6" class="fleche fort"/><path d="M48,1 L58,6 L48,11 z"/></svg> net avantage
<svg viewBox="0 0 60 12" width="60" height="12"><line x1="2" y1="6" x2="50" y2="6" class="fleche net"/><path d="M48,1 L58,6 L48,11 z"/></svg> avantage
<svg viewBox="0 0 60 12" width="60" height="12"><line x1="2" y1="6" x2="50" y2="6" class="fleche leger"/><path d="M48,1 L58,6 L48,11 z"/></svg> léger avantage</p>
<p class="etat-schema" role="status"></p>
<figure class="schema-meta"><svg viewBox="0 0 900 600" role="group" aria-labelledby="schema-titre"><title id="schema-titre">Qui bat qui entre les {n} decks qui ont un guide</title>
<defs><marker id="pointe" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>
<g class="fleches">{fleches}</g><g class="noeuds">{noeuds}</g></svg>
<figcaption class="info">D'après les tableaux de matchups des guides du site, tirés des parties récentes en ligne et à Tampa, ou d'avis de joueurs quand les chiffres manquent : des tendances.</figcaption></figure>
<details class="replie"><summary>Le classement, deck par deck</summary>
<p class="info">Le chiffre compte les matchups favorables moins les défavorables ; « net » marque un avantage sur lequel les deux guides sont d'accord.</p>
<ul class="schema-texte">{texte}</ul></details>
"""


def grille_matchups(m: dict, matchups: dict) -> str:
    """Qui bat qui entre les decks qui ont un guide : chaque ligne donne l'avis du guide de ce deck sur chaque adversaire."""
    decks, avis = avis_guides(m, matchups)
    court = {"Circle of Life et chansons": "Circle", "Émeraude/Acier évasif": "Ém./Acier", "Améthyste/Acier": "Am./Acier",
             "Ambre/Améthyste": "Ambre/Am.", "Rétro vert-violet": "Rétro", "Leviathan Retro": "Leviathan"}
    nom = {f: a["nom"] for f, a in decks}
    tete = "".join(f'<th scope="col"><abbr title="{e(a["nom"])}">{e(court.get(a["nom"], a["nom"]))}</abbr></th>' for _, a in decks)
    lignes = ""
    for f, a in decks:
        cases, total = "", 0
        for g, b in decks:
            if f == g:
                cases += '<td class="miroir">Miroir</td>'
                continue
            vs = list(dict.fromkeys(avis.get((f, g), [])))
            if not vs:
                cases += '<td class="vide"><span class="sr">pas d\'avis</span>–</td>'
                continue
            v = vs[0] if len(vs) == 1 else "Selon ta liste"
            total += POIDS.get(v, 0)
            inverse = list(dict.fromkeys(avis.get((g, f), [])))
            oppose = len(inverse) == 1 and len(vs) == 1 and POIDS.get(v, 0) * POIDS.get(inverse[0], 0) > 0
            signe, classe = VERDICTS[v]
            detail = " ou ".join(vs) + (" (selon la version adverse)" if len(vs) > 1 else "")
            bulle = f"{nom[f]} contre {nom[g]} : {detail}" + (f". Le guide de {nom[g]} se dit aussi {inverse[0].lower()}" if oppose else "")
            cases += (f'<td class="{classe}" title="{e(bulle)}"><b aria-hidden="true">{signe}</b><span class="sr">{e(detail)}</span>'
                      f'{"<sup>*</sup>" if oppose else ""}</td>')
        lignes += f'<tr><th scope="row"><a href="{e(f)}">{e(a["nom"])}</a> <span class="encres">{pastilles(a["encres"])}</span></th>{cases}<td class="nombre">{f"{total:+d}" if total else "0"}</td></tr>'.replace(">-", ">−")
    return f"""<h3 id="grille">La grille des guides</h3>
<p class="texte-libre">Chaque ligne donne l'avis du guide de ce deck sur chaque adversaire, de « ++ » (favorable) à « −− » (défavorable). La dernière colonne additionne ces avis. Une étoile marque un désaccord : les deux guides se disent favorisés, ou défavorisés, l'un contre l'autre.</p>
<div class="tableau"><table class="comparatif grille-matchups"><thead><tr><th scope="col">Avis du guide de…</th>{tete}<th scope="col">Somme</th></tr></thead><tbody>{lignes}</tbody></table></div>
"""


MOIS_COURTS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def semaine_fr(iso: str) -> str:
    """« 13-19 déc. » : la semaine de sept jours qui commence à cette date (un dimanche, chez Duels.ink)."""
    a = datetime.date.fromisoformat(iso)
    b = a + datetime.timedelta(6)
    return f"{a.day}{'' if a.month == b.month else ' ' + MOIS_COURTS[a.month - 1]}-{b.day} {MOIS_COURTS[b.month - 1]}"


def page_tendances(meta: dict) -> str:
    """Part et réussite de chaque deck, semaine par semaine (assets/tendances.json, relevé à la main sur Duels.ink)."""
    doc = json.loads((ASSETS / "tendances.json").read_text(encoding="utf-8"))
    dates, totaux = zip(*doc["semaines"])
    n = len(dates)
    if n < 6 or any(datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a) != datetime.timedelta(7) for a, b in zip(dates, dates[1:])):
        sys.exit("tendances.json : il faut au moins six semaines, sans trou")
    noms = [semaine_fr(d) for d in dates]
    decks = []
    for d in doc["decks"]:
        if len(d["semaines"]) != n:
            sys.exit(f"tendances.json : {d['id']} a {len(d['semaines'])} semaines au lieu de {n}")
        matchs = [sum(m for m, _ in x) for x in d["semaines"]]
        gagnes = [sum(m * v for m, v in x) / sum(m for m, _ in x) for x in d["semaines"]]
        periode = lambda a, b: (100 * sum(matchs[a:b]) / (2 * sum(totaux[a:b])), sum(m * v for m, v in zip(matchs[a:b], gagnes[a:b])) / sum(matchs[a:b]))
        (part, gagne), (avant, _) = periode(n - 3, n), periode(n - 6, n - 3)
        decks.append(d | {"matchs": matchs, "gagnes": gagnes, "parts": [100 * m / (2 * t) for m, t in zip(matchs, totaux)], "part": part, "gagne": gagne, "ecart": part - avant})
    if max(sum(d["parts"][i] for d in decks) for i in range(n)) > 100:
        sys.exit("tendances.json : les parts dépassent 100 %")
    decks.sort(key=lambda d: -d["part"])

    # Même échelle pour tous les decks : les courbes se comparent d'un coup d'œil
    large, gauche, droite, haut, milieu, bas = 340, 30, 8, 18, 118, 206
    plafond = 5 * math.ceil(max(max(d["parts"]) for d in decks) / 5)
    marge = 2 * math.ceil(max(abs(v - 50) for d in decks for v in d["gagnes"]) / 2)
    pas = (large - gauche - droite) / n
    x = lambda i: gauche + pas * (i + .5)
    y_part = lambda v: milieu - (milieu - haut) * v / plafond
    y_gagne = lambda v: (milieu + 24 + bas) / 2 - (bas - milieu - 24) / 2 * (v - 50) / marge
    debut = datetime.date.fromisoformat(dates[0])
    fond = "".join(f'<line class="tend-grille" x1="{gauche}" x2="{large - droite}" y1="{y_part(v):.1f}" y2="{y_part(v):.1f}"/><text x="{gauche - 5}" y="{y_part(v) + 4:.1f}" text-anchor="end">{v}</text>' for v in range(0, plafond + 1, 5))
    fond += "".join(f'<line class="tend-grille{" tend-moitie" if v == 50 else ""}" x1="{gauche}" x2="{large - droite}" y1="{y_gagne(v):.1f}" y2="{y_gagne(v):.1f}"/><text x="{gauche - 5}" y="{y_gagne(v) + 4:.1f}" text-anchor="end">{v}</text>' for v in (50 - marge, 50, 50 + marge))
    for jour, nom in doc["tournois"]:
        k = gauche + pas * ((datetime.date.fromisoformat(jour) - debut).days + .5) / 7
        if gauche < k < large - droite:
            fond += f'<line class="tend-tournoi" x1="{k:.1f}" x2="{k:.1f}" y1="{haut}" y2="{bas + 4}"/><text x="{min(k, large - droite - 16):.1f}" y="{bas + 15}" text-anchor="middle">{e(nom)}</text>'
    colonnes = "".join(f'<rect class="tend-colonne" data-i="{i}" x="{gauche + pas * i:.1f}" y="{haut}" width="{pas:.1f}" height="{bas - haut}"/>' for i in range(n))

    def courbe(valeurs, y):
        points = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(valeurs))
        return f'<polyline class="tend-trait" points="{points}"/>'

    def sens(ecart):
        return ("trend-up", "hausse", "en hausse") if ecart >= 1 else ("trend-down", "baisse", "en baisse") if ecart <= -1 else ("equals", "stable", "stable")

    def lecture(d, i):
        return f'<span><strong>{nombre(d["parts"][i])} %</strong> des decks</span> <span><strong>{nombre(d["gagnes"][i])} %</strong> gagnés</span>'

    cartes = donnees = ""
    for d in decks:
        signe, cle, mot = sens(d["ecart"])
        nom = f'<a href="{e(d["guide"])}">{e(d["nom"])}</a>' if d["guide"] else e(d["nom"])
        variation = "" if cle == "stable" else f" de {nombre(abs(d['ecart']))} point{'s' if abs(d['ecart']) >= 2 else ''}"
        points = f'<g class="tend-points"><circle r="4" cx="{x(n - 1):.1f}" cy="{y_part(d["parts"][-1]):.1f}"/><circle r="4" cx="{x(n - 1):.1f}" cy="{y_gagne(d["gagnes"][-1]):.1f}"/></g>'
        resume = f"{d['nom']} : de {nombre(d['parts'][0])} % à {nombre(d['parts'][-1])} % des decks joués, de {nombre(d['gagnes'][0])} % à {nombre(d['gagnes'][-1])} % de matchs gagnés"
        cartes += f"""<section class="tend-carte" id="{d["id"]}" data-parts="{json_attr([round(v, 1) for v in d["parts"]])}" data-gagnes="{json_attr([round(v, 1) for v in d["gagnes"]])}">
<h3>{nom}</h3><p class="encres">{pastilles(d["encres"])}</p>
<p class="tend-sens {cle}">{picto(signe)}Part {mot}{variation}</p>
<svg viewBox="0 0 {large} {bas + 20}" role="img" aria-label="{e(resume)}"><g class="tend-fond">{fond}<text class="tend-titre" x="{gauche}" y="{haut - 6}">Part des decks joués, en %</text><text class="tend-titre" x="{gauche}" y="{milieu + 17}">Matchs gagnés, en %</text></g>
<line class="tend-curseur" x1="{x(n - 1):.1f}" x2="{x(n - 1):.1f}" y1="{haut}" y2="{bas}"/>{courbe(d["parts"], y_part)}{courbe(d["gagnes"], y_gagne)}{points}{colonnes}</svg>
<p class="tend-lecture">{lecture(d, n - 1)}</p></section>
"""
        donnees += f'<tr><th scope="row">{e(d["nom"])}</th>' + "".join(f'<td>{nombre(p)} %<span>{nombre(g)} %</span></td>' for p, g in zip(d["parts"], d["gagnes"])) + "</tr>"

    def enumeration(liste, valeur, vide="Aucun deck"):
        return "".join(f'<li><a href="#{d["id"]}">{e(d["nom"])}</a><span>{valeur(d)}</span></li>' for d in liste) or f"<li>{vide}</li>"

    ecart = lambda d: ("+" if d["ecart"] > 0 else "−") + nombre(abs(d["ecart"])) + "\u202fpt"
    hausse = [d for d in sorted(decks, key=lambda d: -d["ecart"]) if d["ecart"] >= 1]
    baisse = [d for d in sorted(decks, key=lambda d: d["ecart"]) if d["ecart"] <= -1]
    forts = sorted(decks, key=lambda d: -d["gagne"])[:3]
    tampa = {a["id"]: a["part"] for a in meta["archetypes"] if a.get("part") is not None}
    compare = "".join(f'<tr><th scope="row">{e(d["nom"])}</th><td>{nombre(d["part"])} %</td><td>{nombre(tampa[d["id"]]) + " %" if d["id"] in tampa else "–"}</td><td>{nombre(d["gagne"])} %</td></tr>' for d in decks)
    src = f'<a href="{e(doc["source"][1])}" target="_blank" rel="noopener">{e(doc["source"][0])}</a>'
    parts = meta["parts"]
    return f"""<h1>Les decks qui montent</h1>
<p class="chapo">Le méta du chapitre {e(doc["chapitre"])}, semaine par semaine : qui est joué, et qui gagne.</p>
<div class="tend-bilan"><section><h2>{picto("trend-up")}En hausse</h2><ul>{enumeration(hausse, ecart)}</ul></section>
<section><h2>{picto("trend-down")}En baisse</h2><ul>{enumeration(baisse, ecart)}</ul></section>
<section><h2>{picto("trophy")}Gagnent le plus</h2><ul>{enumeration(forts, lambda d: nombre(d["gagne"]) + " %")}</ul></section></div>
<p class="note">Trois dernières semaines complètes ({noms[-3]} au {noms[-1]}) comparées aux trois d'avant, en points de part. Moins d'un point d'écart : le deck est noté stable. Relevé du {date_age(doc["releve"], 10)} sur {src}, {milliers(sum(totaux))} matchs en ligne en deux manches gagnantes.</p>
<h2>Chaque deck, semaine par semaine</h2>
<div class="tend-zone"><div class="tend-semaine" hidden><label for="semaine">Semaine du <output id="nom-semaine">{noms[-1]}</output></label><input type="range" id="semaine" min="0" max="{n - 1}" value="{n - 1}" data-noms="{json_attr(noms)}"></div>
<p class="note">Déplace la réglette, ou touche une courbe, pour changer de semaine sur tous les decks. Au-dessus de la ligne des 50 %, un deck gagne plus qu'il ne perd. Traits verticaux : les grands tournois.</p>
<div class="tend-grille-decks">
{cartes}</div></div>
<details class="tend-chiffres"><summary>Tous les chiffres en tableau</summary><p class="note">Part des decks joués, puis matchs gagnés.</p><div class="tableau"><table><thead><tr><th>Deck</th>{"".join(f"<th>{x}</th>" for x in noms)}</tr></thead><tbody>{donnees}</tbody></table></div></details>
<h2>En ligne et en tournoi</h2>
<p class="texte-libre">Les joueurs en ligne ne choisissent pas toujours les mêmes decks qu'en tournoi. Voici les trois dernières semaines en ligne, face au <a href="{e(parts["url"])}" target="_blank" rel="noopener">DLC de Tampa</a> ({milliers(parts["decks"])} decks, 18 décembre).</p>
<div class="tableau"><table class="comparatif"><thead><tr><th>Deck</th><th>Part en ligne</th><th>Part à Tampa</th><th>Gagnés en ligne</th></tr></thead><tbody>{compare}</tbody></table></div>
<p class="note">À Tampa, les versions proches sont comptées ensemble, par exemple les listes de chansons Ambre/Émeraude avec Circle of Life. Tiret : part non relevée.</p>
<h2>Lire ces chiffres sans se tromper</h2>
<ul class="texte"><li><strong>Un deck très joué attire ses contres.</strong> Une part qui monte peut donc aller avec moins de victoires, sans que le deck soit devenu mauvais.</li>
<li><strong>Un point d'écart ne veut pas dire grand-chose.</strong> Regarde la pente sur plusieurs semaines, pas une seule.</li>
<li><strong>Ces decks ne sont pas tout le méta.</strong> Ces dix decks font {round(sum(d["part"] for d in decks))} % des decks joués ces trois dernières semaines. Duels.ink regroupe les listes par ressemblance, et ce classement est encore en test.</li>
<li><strong>Pour choisir ton deck</strong>, croise avec les <a href="duels.html">fiches de duel</a> et <a href="quel-deck.html">« Quel deck jouer ? »</a>.</li></ul>"""


def page_meta(base: dict, m: dict, matchups: dict, decks: list) -> str:
    """Méta du chapitre en cours (assets/meta.json) : palmarès, archétypes, qui bat qui, leçons. Sources : vidéos publiques."""
    lien, citees = liens_cartes(base, "meta.json")

    def texte(t):
        return "".join(re.sub(r"^\{(.+)\}$", lien, x) if x.startswith("{") else e(x) for x in re.split(r"(\{[^}]+\})", t))

    def video(i):
        titre, chaine = m["videos"].get(i) or sys.exit(f"meta.json : vidéo inconnue : {i}")
        return f'<a href="https://www.youtube.com/watch?v={e(i)}" target="_blank" rel="noopener">{e(titre)}</a> ({e(chaine)})'

    lignes = ""
    for x in sorted(m["palmares"], key=lambda x: x["date"], reverse=True):       # le plus récent en premier
        deck = f'{e(x["deck"])} <span class="encres">{pastilles(x["encres"])}</span>' if x["deck"] else "–"
        plus = f' <a href="{e(x["lien"])}">Voir</a>' if x.get("lien") else (f" Source : {video(x['source'])}." if x.get("source") else "")
        lignes += (f'<tr><td>{date_fr(x["date"])}</td><th scope="row">{e(x["nom"])}</th><td class="nombre">{milliers(x["joueurs"])}</td>'
                   f'<td>{e(x["vainqueur"]) or "en cours"}</td><td>{deck}</td></tr><tr class="detail"><td></td><td colspan="4"><p>{e(x["note"])}{plus}</p></td></tr>')
    sommaire = "".join(f'<a href="#{x["id"]}">{pastilles(x["encres"])} {e(x["nom"])}</a>' for x in m["archetypes"])
    fiches = ""
    for x in m["archetypes"]:
        fiches_m = [f for f in matchups["matchups"] if f.get("archetype") == x["id"]]
        guide = ici = ""
        if x.get("lien"):
            guide = f'<p class="vers-guide"><a href="{e(x["lien"])}">Le deck détaillé sur ce site</a></p>'
        elif fiches_m:
            ici = '<h4>Contre lui avec Leviathan Retro</h4><ul class="vers-matchup">' + "".join(f'<li>{verdict(f["verdict"])} <a href="matchups.html#{f["id"]}">{e(f["nom"])}</a></li>' for f in fiches_m) + "</ul>"
        else:
            ici = '<h4>Contre lui avec Leviathan Retro</h4><p class="note">Pas encore de fiche de matchup.</p>'
        fiches += f"""<section class="archetype" id="{x["id"]}"><h3>{e(x["nom"])} <span class="encres">{pastilles(x["encres"])}</span></h3>
<p>{texte(x["idee"])}</p>{guide}
<details class="replie"><summary>Résultats, avis{"" if guide else ", matchup"} et sources</summary>
<div class="duo"><div><h4>Résultats</h4><ul>{"".join(f"<li>{texte(r)}</li>" for r in x["resultats"])}</ul></div>
<div><h4>Ce qu'en disent les joueurs</h4><p>{texte(x["avis"])}</p>{ici}</div></div>
<p class="note">Sources : {" ; ".join(video(i) for i in x["sources"])}.</p></details></section>
"""
    # Les cartes du moment : celles que le plus de listes récentes du site jouent (les listes de tournoi, pas les deux listes de référence de Leviathan)
    recentes = [d for d in decks if d["slug"] not in ("leviathan-standard", "leviathan-sky")]
    compte = collections.Counter(c["cle"] for d in recentes for _, c in d["liste"])
    copies = collections.Counter()
    for d in recentes:
        for q, c in d["liste"]:
            copies[c["cle"]] += q
    par_cle = {c["cle"]: c for c in base["cartes"]}
    staples = sorted(compte, key=lambda k: (-compte[k], -copies[k], par_cle[k]["nom"]))[:12]
    tuiles = []
    for k in staples:
        c = par_cle[k]
        if c not in citees:
            citees.append(c)
        tuiles.append(f'<li><button type="button" class="carte" data-i="{citees.index(c)}"><span class="visuel"><img src="{e(base["images"] + c["imp"][0]["mini"])}" '
                   f'alt="" loading="lazy" decoding="async" width="367" height="512"><span class="qte">{compte[k]}</span></span>'
                   f'<span class="nom">{e(c["nom"])}</span><span class="info">Dans {compte[k]} listes sur {len(recentes)}, {f"{copies[k] / compte[k]:.1f}".replace(".0", "").replace(".", ",")} exemplaires en moyenne</span></button></li>')
    r = m["recents"]                                            # un archétype de meta.json (identifiant), ou [nom, encres] s'il n'a pas de fiche
    par_id = {x["id"]: (f'<a href="#{x["id"]}">{e(x["nom"])}</a>', x["encres"]) for x in m["archetypes"]}
    pct = lambda v: f"{v:.1f} %".replace(".", ",")
    recents = "".join(f'<tr><th scope="row">{nom} <span class="encres">{pastilles(encres)}</span></th><td class="nombre">{n}</td><td class="nombre">{pct(gagnes)}</td><td class="nombre">{pct(top)}</td></tr>'
                      for a, n, gagnes, top in r["lignes"] for nom, encres in [par_id[a] if isinstance(a, str) else (e(a[0]), a[1])])
    duels = "".join(f'<li><strong>{e(a)}</strong> <span class="fleche" aria-label="contre">→</span> <strong>{e(b)}</strong> : {e(c)}</li>' for a, b, c in m["duels"])
    lecons = "".join(f"<li>{texte(x)}</li>" for x in m["lecons"])
    return f"""<h1>Le méta Disney Lorcana du chapitre {e(m["chapitre"])}</h1>
<p class="chapo">Ce qui gagne en Core depuis Hyperia City : les tournois, les decks et les avis des joueurs.</p>
<p class="texte-libre">{e(m["intro"])} Relevé du {date_age(m["releve"], 21)}.</p>
{jargon("Méta", "Core", "DLC", "Main Event", "Top cut", "Bilan")}
<p class="actions"><a href="tendances.html">Semaine par semaine : les decks qui montent</a></p>
<h2>Les grands tournois</h2>
<div class="tableau"><table class="comparatif gauche palmares"><thead><tr><th>Date</th><th>Tournoi</th><th>Joueurs</th><th>Vainqueur</th><th>Deck</th></tr></thead><tbody>{lignes}</tbody></table></div>
<h2 id="trente-jours">Les 30 derniers jours en tournoi</h2>
<p class="texte-libre">{milliers(r["decks"])} decks dans {r["tournois"]} tournois Core, du plus gagnant au moins gagnant. « Matchs gagnés » compte les rondes et le top cut ; « Passe au top cut » est la part des decks qui s'y qualifient.</p>
<div class="tableau"><table class="comparatif gauche"><thead><tr><th scope="col">Deck</th><th scope="col">Decks</th><th scope="col">Matchs gagnés</th><th scope="col">Passe au top cut</th></tr></thead><tbody>{recents}</tbody></table></div>
<p class="note">Source : <a href="{e(r["url"])}" target="_blank" rel="noopener">{e(r["source"])}</a>, relevé du {date_fr(r["releve"])}. Tampa pèse lourd dans ces chiffres, et un écart d'un ou deux points entre deux decks ne prouve rien. Le tableau ne montre que les dix archétypes les plus joués. Merida est comptée à part d'Ambre/Améthyste.</p>
<h2 id="cartes-du-moment">Les cartes du moment</h2>
<p class="texte-libre">Les douze cartes jouées par le plus de listes du site, sur les {len(recentes)} relevées aux tournois récents. Le chiffre sur la carte compte les listes ; touche une carte pour voir où elle est jouée. Les autres : <a href="cartes.html?jouee=1&amp;tri=jouees">toutes les cartes jouées dans les decks du site</a>.</p>
<ul class="grille">{"".join(tuiles[:6])}</ul>
<details class="replie"><summary>Voir les {len(tuiles) - 6} suivantes</summary><ul class="grille">{"".join(tuiles[6:])}</ul></details>
<h2>Les archétypes</h2>
<nav class="sommaire-meta" aria-label="Archétypes">{sommaire}</nav>
{fiches}
<h2 id="qui-bat-qui">Qui bat qui</h2>
{schema_matchups(m, matchups)}
{grille_matchups(m, matchups)}
<h3>Ce que disent les vidéos</h3>
<ul class="texte duels">{duels}</ul>
<p class="note">Tendances relevées dans les vidéos, pas des statistiques : pour les chiffres, voir la <a href="https://duels.ink/stats/core-bo3" target="_blank" rel="noopener">matrice de Duels.ink</a>. Pour Leviathan Retro, les fiches détaillées sont dans les <a href="matchups.html">matchups</a>.</p>
<h2>Ce que les joueurs répètent</h2>
<ul class="texte">{lecons}</ul>
{donnees_page(citees, base)}"""


def page_chroniques(base: dict, chro: dict) -> str:
    """L'histoire du royaume (assets/chroniques.json) et un chapitre par étape, illustré par ses Enchantées les plus recherchées."""
    citees = []
    rang = {"Enchantée": 0, "Iconique": 1, "Épique": 2, "Légendaire": 3}

    def vignettes(code):
        imps = sorted(((i, c) for c in base["cartes"] for i in c["imp"] if i["set"] == code and i["rarete"] in rang),
                      key=lambda x: (rang[x[0]["rarete"]], -(x[0]["prix"] or x[0]["foil"] or 0)))
        choisies = []
        for i, c in imps:
            if all(c is not d for _, d in choisies):
                choisies.append((i, c))
            if len(choisies) == 3:
                break
        boutons = ""
        for i, c in choisies:
            if c not in citees:
                citees.append(c)
            boutons += (f'<button type="button" class="vignette" data-i="{citees.index(c)}" aria-label="{e(c["nom"])}">'
                        f'<img src="{e(base["images"] + i["mini"])}" alt="" width="367" height="512" loading="lazy"></button>')
        return f'<div class="vignettes">{boutons}</div>' if boutons else ""

    # Le terme anglais n'est montré que s'il diffère du français (« Glimmer » se dit pareil)
    en = lambda x: "" if cle(x["en"]) in cle(x["terme"]) else f' <span lang="en">{e(x["en"])}</span>'
    lexique = "".join(f'<div><dt>{e(x["terme"])}{en(x)}</dt><dd>{e(x["texte"])}</dd></div>' for x in chro["lexique"])
    encres = "".join(f'<li class="{classe(x["encre"])}"><span class="encre {classe(x["encre"])}">{e(x["encre"])}</span> {e(x["texte"])}</li>' for x in chro["encres"])
    etapes = ""
    for c in base["chapitres"]:
        x = chro["chapitres"].get(c["code"]) or sys.exit(f"chroniques.json : chapitre {c['code']} ({c['nom']}) sans résumé")
        futur = c["sortie"] > base["fait_le"]
        quand = f'Chapitre {c["code"]} · {"sortie prévue le " if futur else ""}{date_fr(c["sortie"])}'
        liens = (f'<a href="chapitre-{c["code"]}.html">Voir ses cartes</a>' if not futur else "") + f'<a href="{e(x["url"])}" target="_blank" rel="noopener">Page officielle</a>'
        etapes += f"""<li class="etape{" a-venir" if futur else ""}"><span class="astre" aria-hidden="true"></span><div class="recit">
<p class="quand">{quand}</p><h3>{e(c["nom"])}</h3><p class="accroche">{e(x["titre"])}</p><p>{e(x["resume"])}</p>{vignettes(c["code"])}<p class="liens">{liens}</p></div></li>
"""
    for x in chro["a_venir"]:
        etapes += f"""<li class="etape a-venir"><span class="astre" aria-hidden="true"></span><div class="recit">
<p class="quand">Ensuite · {e(x["quand"])}</p><h3>{e(x["nom"])}</h3><p class="accroche">{e(x["titre"])}</p><p>{e(x["resume"])}</p><p class="liens"><a href="{e(x["url"])}" target="_blank" rel="noopener">Page officielle</a></p></div></li>
"""
    return f"""<h1>L'histoire de Lorcana</h1>
<p class="chapo">Le Grand Illuminarium, ses Illumineurs et les chapitres de l'histoire, chacun avec ses cartes les plus recherchées.</p>
<h2>Le royaume en quelques mots</h2>
<dl class="lexique">{lexique}</dl>
<h2>Les six encres</h2>
<ul class="six-encres">{encres}</ul>
<h2>Les chapitres</h2>
<p class="texte-libre">Chaque chapitre est une extension d'environ 200 cartes. Les images montrent ses Enchantées les plus chères chez Cardmarket : touche-les pour les voir en grand.</p>
<ol class="chronique">{etapes}</ol>
<p class="note">{e(chro["quetes"])} Résumés écrits pour ce site d'après les <a href="{e(chro["source"])}" target="_blank" rel="noopener">pages officielles</a> de chaque chapitre.</p>
{donnees_page(citees, base)}"""


def page_apprendre(base: dict) -> str:
    """Six étapes illustrées. Zones de la carte légendée : position du repère en % de la largeur et de la hauteur."""
    par_cle, montrees = {c["cle"]: c for c in base["cartes"]}, []

    def carte(en: str, legende: str) -> str:
        c = par_cle.get(cle(en)) or sys.exit(f"apprendre : carte inconnue : {en}")
        montrees.append(c)
        return (f'<figure class="exemple-carte"><button type="button" class="carte" data-i="{len(montrees) - 1}" aria-label="Voir {e(c["nom"])} en grand">'
                f'<img src="{e(base["images"] + c["imp"][0]["mini"])}" alt="" width="367" height="512" loading="lazy"></button><figcaption>{legende}</figcaption></figure>')

    fred = par_cle[cle("Fred - Big Stomper")]
    zones = [(23, 7.6, "Le coût", "5 encres pour jouer cette carte. L'anneau doré autour du chiffre veut dire que la carte peut aussi servir d'encre."),
             (40, 57.5, "Le nom et la version", "Fred, version « Grand piétineur ». Quatre exemplaires au plus de ce couple dans un deck."),
             (78, 50, "La force", "Les dommages qu'il inflige dans un défi : 5."),
             (90, 50, "La volonté", "Les dommages qu'il peut encaisser : à 4, il est banni."),
             (17, 65, "L'encre", "Le symbole et la couleur : ici, Émeraude. Un deck en mélange deux au plus."),
             (75, 65, "Les sous-types", "D'autres cartes s'en servent, par exemple « vos personnages Super »."),
             (50, 70.5, "La capacité", "Ce que la carte fait en plus. En cas de conflit avec les règles, c'est la carte qui a raison."),
             (92, 72, "Le Lore", "Un losange par Lore gagné quand il part à l'aventure : 2.")]
    reperes = "".join(f'<span class="repere" style="left:{x}%;top:{y}%" aria-hidden="true">{i}</span>' for i, (x, y, _, _) in enumerate(zones, 1))
    legende = "".join(f"<li><strong>{e(t)}</strong> {e(p)}</li>" for _, _, t, p in zones)
    return f"""<h1>Apprendre à jouer à Disney Lorcana</h1>
<p class="chapo">Le jeu en six étapes. Compte dix minutes de lecture, puis lance une partie : c'est là que tout s'éclaire.</p>
<ol class="etapes">
<li><h2>Le but : 20 éclats de Lore</h2>
<p>Tu es un Illumineur : tu fais apparaître des personnages Disney avec de l'encre magique. Tes personnages partent à l'aventure et rapportent du <strong>Lore</strong>. Le premier joueur à 20 gagne aussitôt.</p>
<p>Tu perds aussi si ta pioche est vide à la fin de ton tour, mais c'est rare.</p></li>
<li><h2>Lire une carte</h2>
<div class="anatomie"><div class="planche"><img src="{e(base["images"] + fred["imp"][0]["img"])}" alt="Carte {e(fred["nom"])}, avec huit repères numérotés" width="1468" height="2048">{reperes}</div>
<ol class="legende-carte">{legende}</ol></div>
<h3>Les quatre types de cartes</h3>
<div class="exemples">
{carte("Abuelita - Loving Grandmother", "<strong>Personnage.</strong> Il reste en jeu, part à l'aventure et défie.")}
{carte("Inner Strength", "<strong>Action.</strong> Tu appliques son effet, puis elle part à la défausse.")}
{carte("Plunger Crossbow", "<strong>Objet.</strong> Il reste en jeu et sert à plusieurs reprises.")}
{carte("Paradise Falls - Exotic Destination", "<strong>Lieu.</strong> Il rapporte du Lore au début de ton tour, s'il en affiche. <a href='lieux.html'>Tout sur les lieux</a>.")}
</div></li>
<li><h2>Préparer la partie</h2>
<ul class="texte"><li>Chacun a son deck : 60 cartes au moins, deux encres au plus.</li>
<li>Mélange, puis pioche 7 cartes.</li>
<li>Tu peux changer ta main <strong>une seule fois</strong> : place les cartes dont tu ne veux pas sous la pioche, repioches-en autant, puis mélange. Garde de quoi jouer pendant les trois premiers tours.</li>
<li>Tirez au sort qui commence.</li></ul></li>
<li><h2>Poser de l'encre et jouer une carte</h2>
<p>Une fois par tour, tu peux montrer une carte à <strong>anneau doré</strong>, puis la poser face cachée devant toi : c'est ta réserve d'encre. Elle y reste toute la partie. Chaque carte de la réserve paie 1 encre par tour : pour payer, tu la tournes sur le côté.</p>
<div class="exemples">
{carte("Fred - Big Stomper", "<strong>Avec anneau doré :</strong> elle peut devenir de l'encre, ou être jouée pour 5.")}
{carte("You Broke My Smolder", "<strong>Sans anneau :</strong> elle ne peut pas aller dans la réserve.")}
</div>
<p>Le conseil de base : pose une encre à chaque tour au début de la partie.</p></li>
<li><h2>Ton tour, dans l'ordre</h2>
<ol class="texte"><li><strong>Redresse</strong> toutes tes cartes.</li>
<li><strong>Vérifie</strong> le début de tour : tes lieux rapportent leur Lore.</li>
<li><strong>Pioche</strong> une carte, sauf si tu joues le tout premier tour.</li>
<li><strong>Agis</strong> autant que tu peux, dans l'ordre que tu veux : encrer, jouer des cartes, envoyer tes personnages à l'aventure, défier.</li></ol>
<p>Un personnage qui vient d'arriver doit attendre ton prochain tour pour partir à l'aventure, défier ou chanter : son encre sèche.</p></li>
<li><h2>Aventure, défi ou chanson</h2>
<p>Chaque personnage prêt peut faire <strong>une</strong> de ces actions : il s'épuise, tu le tournes sur le côté.</p>
<ul class="texte"><li><strong>Partir à l'aventure :</strong> tu gagnes autant de Lore que ses losanges. Mais il est épuisé, donc on peut le défier au tour suivant.</li>
<li><strong>Défier :</strong> il attaque un personnage adverse <strong>épuisé</strong>. Les deux s'infligent leur force en même temps, et les dommages restent d'un tour à l'autre.</li>
<li><strong>Chanter :</strong> il joue une chanson gratuitement, si son coût atteint celui que la chanson demande.</li></ul>
<div class="exemples defi">
{carte("Fred - Big Stomper", "<strong>Fred défie Abuelita.</strong> Il inflige 5 et reçoit 3. Avec 4 en volonté, il survit.")}
{carte("Abuelita - Loving Grandmother", "<strong>Abuelita reçoit 5.</strong> Elle a 3 en volonté : elle est bannie.")}
{carte("Strike a Good Match", "<strong>Une chanson.</strong> Paie 2 encres, ou fais-la chanter par un personnage qui coûte 2 ou plus.")}
</div>
<p>Tout l'art du jeu est là : avancer vers 20, ou freiner l'autre ?</p></li>
</ol>
<h2>Et maintenant ?</h2>
<p class="actions"><a class="bouton" href="compteur.html">Ouvrir le compteur de partie</a> <a href="regles.html">Voir toutes les règles et les mots-clés</a> <a href="deck-demarrage.html">Choisir ton premier deck</a> <a href="cartes.html?deck=1&amp;core=1">Construire un deck</a> <a href="chroniques.html">Découvrir l'histoire du royaume</a> <a href="quiz.html">Tester tes mots-clés</a> <a href="jeu.html">Jouer à la carte mystère</a></p>
{donnees_page(montrees, base)}"""


def page_tournois(agenda: dict, base: dict) -> str:
    sorties = []
    for c in base["chapitres"]:
        if c["sortie"] >= base["fait_le"]:
            sorties += [{"debut": c["avant"], "fin": c["sortie"], "nom": f"Avant-première : {c['nom']}", "type": "Chapitre", "lieu": "En boutique"}] if c["avant"] else []
            sorties.append({"debut": c["sortie"], "fin": c["sortie"], "nom": f"Sortie : {c['nom']}", "type": "Chapitre", "lieu": "Partout"})

    def dates(x):
        return date_fr(x["debut"]) if x["debut"] == x["fin"] else f'{date_fr(x["debut"])} au {date_fr(x["fin"])}'

    def liste(evenements):
        lignes = "".join(f'<li data-debut="{x["debut"]}" data-fin="{x["fin"]}"><span class="info">{dates(x)}</span><span><strong>{e(x["nom"])}</strong>'
                         f'<span class="info">{e(x["lieu"])}<span class="delai"></span></span></span></li>' for x in sorted(evenements, key=lambda x: x["debut"]))
        return f'<ul class="agenda">{lignes}</ul><p class="note" hidden>Aucune date à venir pour le moment.</p>'

    europe = [x for x in agenda["evenements"] if x.get("europe")]
    ailleurs = [x for x in agenda["evenements"] if not x.get("europe")]
    abonnements = "".join(f'''<div><h4>{nom}</h4><p>{detail}</p>
<p class="actions"><a class="bouton" href="webcal://{DOMAINE}/{f}">S'abonner</a><button type="button" class="copier second" data-texte="{ADRESSE}{f}" data-js>Copier l'adresse</button></p>
<noscript><p class="info">Adresse : <code>{ADRESSE}{f}</code></p></noscript></div>''' for (f, (nom, _)), detail in
                          zip(AGENDAS.items(), ("Les grands tournois du monde entier et les sorties de chapitres.", "Les grands tournois européens et les sorties de chapitres.")))
    return f"""<h1>Tournois Lorcana</h1>
<p class="chapo">Les grands rendez-vous, les sorties de chapitres et le chemin jusqu'aux Mondiaux.</p>
<h2 id="calendrier">Grands tournois et sorties</h2>
{liste(sorties + europe)}
<details><summary>Amérique du Nord</summary>{liste(ailleurs)}</details>
<p class="note">Dates relevées le {date_age(agenda["verifie"], 30)} sur la <a href="{e(agenda["source"])}" target="_blank" rel="noopener">page officielle</a>. Vérifie-les avant de réserver. Près de chez toi : <a href="boutiques.html">les tournois en boutique</a>.</p>
<h3 id="agenda">Dans ton agenda</h3>
<p class="texte-libre">Abonne-toi une fois : si une date change ici, elle change aussi dans ton agenda.</p>
<div class="duo">{abonnements}</div>
<details><summary>Comment faire sur mon appareil ?</summary><ul class="texte"><li><strong>iPhone, iPad, Mac</strong> : touche « S'abonner », puis confirme.</li>
<li><strong>Google Agenda</strong> : copie l'adresse, puis ouvre calendar.google.com sur un ordinateur. À côté de « Autres agendas », choisis « + », puis « À partir de l'URL ». Il apparaît ensuite sur ton téléphone.</li>
<li><strong>Outlook</strong> : copie l'adresse, puis choisis « Ajouter un calendrier » et « S'abonner à partir du web ».</li></ul>
<p class="note">Ton agenda relit les dates à son rythme : compte plusieurs heures, parfois plus d'un jour. Pour arrêter, supprime le calendrier de ton agenda. Le site ne sait pas qui est abonné.</p></details>

<h2 id="chemin">Le chemin jusqu'aux Mondiaux</h2>
<p class="texte-libre">La saison 2026-2027 s'appelle la Saison des Méchants. Presque tout passe par le Championnat régional, celui qui mène aux Mondiaux.</p>
<ol class="etapes-circuit">
<li><h3>Le championnat de set, en boutique</h3><p>Chaque chapitre a le sien, ouvert à tous. Dans une boutique au statut « légendaire », il est qualificatif : les deux finalistes vont au tournoi suivant. <a href="boutiques.html">Toutes les dates en boutique</a>.</p></li>
<li><h3>Le tournoi de qualification local</h3><p>Nouveau cette saison en Europe et en Amérique du Nord. Le gagner donne une place au Championnat. <a href="boutiques.html">Les boutiques rattachées</a>. Pour la Suisse romande, la chaîne <a href="https://youtu.be/J1wMfVq3bq8" target="_blank" rel="noopener">LylS</a> annonce Vienne, le 13 février 2027 ; nous n'avons pas trouvé de page officielle qui le confirme.</p></li>
<li><h3>Le CCQ, organisé par la communauté</h3><p>Un tournoi d'au moins 128 joueurs, en Core ou en Infinity. La première place donne une invitation au Championnat.</p></li>
<li><h3>Le Challenge, ou DLC</h3><p>Le grand week-end officiel, avec plusieurs centaines de joueurs ou plus. Pas besoin de se qualifier : il suffit d'un billet. D'après <a href="https://lorcanaplayer.com/disney-lorcana-26-27-season-of-villainy-announced/" target="_blank" rel="noopener">Lorcana Player</a>, le vainqueur est invité aux Mondiaux.</p></li>
<li><h3>Le Championnat, puis les Mondiaux</h3><p>Sur invitation. Les Mondiaux 2026 ont réuni 38 joueurs à Hawaï en décembre. Pour 2027, nous n'avons trouvé ni date ni format annoncés.</p></li></ol>
<p class="note">Vérifié le {date_age("2026-12-22", 60)} sur la <a href="{CIRCUIT_FR}" target="_blank" rel="noopener">page officielle du circuit</a> et la <a href="{CCQ_FR}" target="_blank" rel="noopener">fiche officielle des CCQ</a>. Les récompenses exactes peuvent encore changer.</p>
<p class="actions"><a href="meta.html">Les résultats des grands tournois</a><a href="se-preparer.html">Se préparer : le sac et le jour J</a><a href="ecole-tournoi.html">La leçon pour préparer un tournoi</a></p>

{jargon("Core", "DLC")}"""


SAC = json.loads((ASSETS / "sac.json").read_text(encoding="utf-8"))["groupes"]   # le sac de tournoi, lu aussi par pdf_sac.py
PDF_SAC = "19lore-checklist-tournoi.pdf"                      # fabriqué par pdf_sac.py, dans assets/checklist/


def version_pdf_sac() -> str:
    """Empreinte de la liste imprimée dans le PDF ; s'arrête si sac.json a changé depuis."""
    voulue = hashlib.sha256((ASSETS / "sac.json").read_bytes()).hexdigest()[:8]
    trace = ASSETS / "checklist/empreinte.txt"
    if not (ASSETS / "checklist" / PDF_SAC).exists() or not trace.exists() or trace.read_text(encoding="utf-8").strip() != voulue:
        raise SystemExit("La checklist en PDF ne correspond plus à assets/sac.json : lancer python3 pdf_sac.py")
    return voulue


def page_se_preparer() -> str:
    """« Se préparer » (assets/se-preparer.js) : du deck au sac à dos. Chiffres vérifiés à la source."""
    sac = "".join(f'<div><h3>{e(g["nom"])}</h3><ul class="cases-liste">' + "".join(
        f'<li><label><input type="checkbox" value="{e(x["id"])}" autocomplete="off"><span>{e(x["nom"])}{f"""<span class="info">{e(x["detail"])}</span>""" if x["detail"] else ""}</span></label></li>'
        for x in g["objets"]) + "</ul></div>" for g in SAC)
    # (base, minutes, heure par défaut, moment, texte ; « soir » est caché tant que la première ronde est avant midi) : se-preparer.js refait le même calcul avec les réglages du lecteur
    jour = [("debut", -150, "7 h 30", "matin", "<strong>Réveil.</strong> Un grand verre d'eau."),
            ("debut", -120, "8 h", "matin", "<strong>Petit déjeuner.</strong> Des protéines, un peu de gras, des féculents : œufs et pain complet, ou yaourt, flocons d'avoine et fruit. L'estomac noué ? Un yaourt et une banane suffisent."),
            ("debut", -120, "8 h", "soir", "<strong>Repas léger.</strong> Mange avant de partir : des féculents, une protéine, rien de lourd."),
            ("debut", -45, "9 h 15", "", "<strong>Arrivée.</strong> Inscription, bouteille remplie. <span data-cafe>Si tu prends un café, c'est le moment : il agit en 30 à 60 minutes.</span>"),
            ("debut", 0, "10 h", "", "<strong>Première ronde.</strong> La bouteille à portée de main, quelques gorgées à chaque ronde. Un en-cas toutes les deux rondes."),
            ("repas", 0, "13 h 30", "", "<strong>Repas.</strong> Entre deux rondes : modéré, facile à digérer. Pas le temps ? Une moitié maintenant, l'autre à la pause suivante."),
            ("coucher", -480, "16 h", "", "<strong>Dernière caféine.</strong> Après, elle se paie sur la nuit, surtout si tu rejoues le lendemain."),
            ("fin", 0, "18 h 10", "", "<strong>Fin des rondes.</strong> C'est l'heure de la pizza entre amis. Dîne si possible deux heures avant de te coucher.")]
    horaires = "".join(f'<li data-base="{b}" data-min="{m}"{f""" data-moment="{moment}\"""" if moment else ""}{" hidden" if moment == "soir" else ""}><span class="heure">{h}</span><p>{t}</p></li>' for b, m, h, moment, t in jour)
    options = "".join(f'<option{" selected" if n == 7 else ""}>{n}</option>' for n in range(3, 16))
    rondes = "".join(f"<option>{n}</option>" for n in range(3, 16))
    tops = "".join(f'<option value="{n}">{f"Top {n}" if n else "Aucun"}</option>' for n in (0, 4, 8, 16, 32, 64))
    doses = "".join(f"<tr><td>{b}</td><td>{d} mg</td></tr>" for b, d in (("Expresso (60 ml)", 80), ("Café filtre (200 ml)", 90), ("Thé noir (220 ml)", 50), ("Cola (355 ml)", 40), ("Boisson énergisante (250 ml)", 80)))

    def lien(adresse, texte):
        return f'<a href="{adresse}" target="_blank" rel="noopener">{texte}</a>'

    return f"""<h1>Se préparer à un tournoi</h1>
<p class="chapo">Ton deck est prêt. Et toi ? La semaine d'avant, la veille, le sac et le jour J, pour jouer la dernière ronde aussi bien que la première.</p>
<p class="actions"><a href="#semaine">La semaine d'avant</a><a href="#veille">La veille</a><a href="#sac">Le sac</a><a href="#jour">Le jour J</a><a href="#boire">Eau et caféine</a><a href="#rondes">Quel score viser ?</a></p>
<h2 id="semaine">La semaine d'avant</h2>
<ul class="texte"><li><strong>Fige ton deck.</strong> Tu hésites encore ? <a href="quel-deck.html">Quel deck jouer</a> compare les tiens au terrain que tu attends.</li>
<li><strong>Travaille les trois adversaires les plus joués</strong>, main de départ comprise. La <a href="ecole-tournoi.html">leçon sur le tournoi</a> donne la méthode.</li>
<li><strong>Imprime ton <a href="antiseche.html">antisèche</a></strong> et regarde <a href="#rondes">quel score viser</a>.</li>
<li><strong>Essaie ton petit déjeuner et tes en-cas</strong> un jour de parties à la maison. Tu sauras ce que tu digères bien, et tu n'auras rien à improviser le jour J.</li></ul>
<h2 id="veille">La veille</h2>
<ul class="texte"><li><strong>Compte ton deck</strong> et compare-le à ta liste. Change les protège-cartes abîmés : une carte repérable de dos est une carte marquée.</li>
<li><strong>Un dîner habituel</strong>, ni énorme ni tardif : des féculents, une protéine, des légumes.</li>
<li><strong>Prépare le sac maintenant.</strong> Demain matin, tu n'auras pas le temps.</li>
<li><strong>Dors.</strong> Une partie d'entraînement de plus à 2 h du matin coûte plus qu'elle ne rapporte.</li></ul>
<section id="sac" aria-labelledby="titre-sac"><h2 id="titre-sac">Le sac</h2>
<p id="bilan-sac" role="status" data-js></p>
<div class="sac">{sac}</div>
<p class="actions"><a class="bouton" href="{PDF_SAC}?v={version_pdf_sac()}" download="{PDF_SAC}">Télécharger en PDF</a><button type="button" id="imprimer-sac" class="second" data-js>Imprimer avec mes coches</button><button type="button" id="vider-sac" class="second" data-js>Tout décocher</button></p></section>
<p class="note">Tes cases restent sur cet appareil. Rien n'est envoyé.</p>
<h2 id="jour">Le jour J, heure par heure</h2>
<form id="reglages-jour" data-js>
<div class="champ"><label for="heure-debut">Première ronde</label><input type="time" id="heure-debut" value="10:00" autocomplete="off"></div>
<div class="champ"><label for="nombre-rondes">Rondes</label><select id="nombre-rondes" autocomplete="off">{options}</select></div>
<div class="champ"><label for="heure-coucher">Coucher</label><input type="time" id="heure-coucher" value="00:00" autocomplete="off"></div></form>
<noscript><p class="note">Exemple pour 7 rondes à partir de 10 h et un coucher à minuit. Décale les heures selon ton tournoi.</p></noscript>
<ol id="horaires" class="horaires">{horaires}</ol>
<p class="note">Heures estimées, avec 1 h 10 par ronde, attente comprise. L'horaire de l'organisateur passe avant : <a href="arbitre.html#retard">un retard se paie vite</a>.</p>
<h3>Entre deux rondes</h3>
<ul class="texte"><li><strong>Lève-toi et marche cinq minutes</strong>, sans t'éloigner des annonces.</li>
<li><strong>Mange loin des tables</strong>, un peu à la fois. Garde le très gras et le très sucré pour le soir.</li>
<li><strong>Après une défaite</strong>, l'envie de sucre et de café monte. Bois de l'eau, respire, puis passe à la suite.</li></ul>
<h2 id="boire">Eau et caféine</h2>
<ul class="texte"><li><strong>Bois avant d'avoir soif.</strong> Compte 1,5 à 2 litres de boisson sur la journée, davantage s'il fait chaud. L'agence européenne de sécurité des aliments (EFSA) retient 2 litres d'eau par jour pour une femme et 2,5 pour un homme, {lien("https://www.efsa.europa.eu/en/efsajournal/pub/1459", "aliments compris")}.</li>
<li><strong>Un manque léger suffit à gêner.</strong> Chez 26 hommes jeunes, une perte d'environ 1,6 % du poids en eau a augmenté les erreurs d'attention et ralenti la mémoire de travail. {lien("https://pubmed.ncbi.nlm.nih.gov/21736786/", "L'effet mesuré reste petit")}.</li>
<li><strong>La caféine : après avoir mangé, en petites doses.</strong> Pour un adulte en bonne santé, l'EFSA ne voit pas de risque {lien("https://www.efsa.europa.eu/en/topics/topic/caffeine", "jusqu'à 200 mg en une fois et 400 mg par jour")}.</li>
<li><strong>Arrête-la tôt.</strong> Dans une étude sur 12 personnes, 400 mg pris six heures avant le coucher ont retiré {lien("https://pmc.ncbi.nlm.nih.gov/articles/PMC3805807/", "plus d'une heure de sommeil")}, sans qu'elles s'en rendent compte. Huit heures laissent une marge.</li></ul>
<div class="tableau"><table class="comparatif gauche"><caption class="info">Caféine par boisson, en moyenne</caption><thead><tr><th>Boisson</th><th>Caféine</th></tr></thead><tbody>{doses}</tbody></table></div>
<p class="note">Valeurs de l'{lien("https://www.efsa.europa.eu/sites/default/files/corporate_publications/files/efsaexplainscaffeine150527.pdf", "EFSA")}. Une canette de 500 ml compte double : regarde l'étiquette, le sucre aussi.</p>
<p class="regle-or"><strong>Ces repères ne valent pas pour tout le monde.</strong> Moins de 18 ans : évite les boissons énergisantes. Grossesse, maladie, traitement, sensibilité à la caféine ou rapport difficile à l'alimentation : demande à un professionnel de santé.</p>
<h2 id="rondes">Quel score viser ?</h2>
<form id="suisse">
<div class="champ"><label for="joueurs">Joueurs</label><input type="number" id="joueurs" name="joueurs" min="8" max="5000" value="64" inputmode="numeric"></div>
<div class="champ"><label for="rondes-n">Rondes</label><select id="rondes-n" name="rondes">{rondes}</select></div>
<div class="champ"><label for="top">Top cut</label><select id="top" name="top">{tops}</select></div>
</form>
<p id="phrase" role="status"></p>
<div class="tableau"><table id="scores"><thead><tr><th>Score</th><th>Points</th><th>Joueurs (environ)</th><th>En top cut</th></tr></thead><tbody></tbody></table></div>
<noscript><p>Le calcul a besoin de JavaScript.</p></noscript>
<ul class="texte"><li>Les rondes et le top cut suivent le barème conseillé. Change-les si l'organisateur fait autrement.</li>
<li>C'est une moyenne, sans match nul. Les nuls et les abandons déplacent la limite.</li>
<li>Une victoire vaut 3 points, un nul 1 point, une défaite 0.</li></ul>
<p class="note">Pendant le tournoi, <a href="mon-tournoi.html">Mon tournoi</a> refait ce calcul avec tes vrais résultats.</p>
<h2 id="apres">Après le tournoi</h2>
<ul class="texte"><li><strong>Note tes matchs</strong> dans le <a href="carnet.html">carnet de parties</a>, tant que tu t'en souviens.</li>
<li><strong>Note aussi ton état</strong> aux deux dernières rondes : en forme, affamé, nerveux, vidé. Compare d'un tournoi à l'autre.</li>
<li><strong>Change une seule chose la prochaine fois</strong> : le petit déjeuner, l'eau ou l'heure du dernier café.</li></ul>
<p class="note">Études et chiffres vérifiés à la source le {date_fr("2026-12-30")}.</p>"""


def page_arbitre() -> str:
    """Arbitre de poche (assets/arbitre.json, assets/arbitre.js) : que faire quand la partie déraille, et des phrases en trois langues."""
    d = json.loads((ASSETS / "arbitre.json").read_text(encoding="utf-8"))

    def sanction(x):
        if not x["sanction"]:
            return ""
        occasionnel, competitif = x["sanction"]
        return (f'<p class="sanction"><strong>Sanction prévue :</strong> {e(competitif)}</p>' if occasionnel == competitif else
                f'<p class="sanction"><strong>Sanction prévue :</strong> {e(occasionnel)} en occasionnel, {e(competitif[0].lower() + competitif[1:])} en compétitif</p>')

    def cas(x):
        return (f'<details class="cas" id="{e(x["id"])}"><summary>{e(x["q"])}</summary><ol>{"".join(f"<li>{e(f)}</li>" for f in x["faire"])}</ol>'
                f'<p>{e(x["regle"])}</p>{sanction(x)}<p class="info">Source : {e(x["ref"])}</p></details>')

    themes = "".join(f'<section class="theme-cas"><h3 id="t-{e(t["id"])}">{e(t["nom"])}</h3>{"".join(map(cas, t["cas"]))}</section>' for t in d["themes"])
    phrases = "".join(f'<h3>{e(g["groupe"])}</h3><ul>' + "".join(
        f'<li><button type="button"><span class="fr">{e(fr)}</span><span lang="en">{e(en)}</span><span lang="de">{e(de)}</span><span lang="it">{e(it)}</span></button></li>'
        for fr, en, de, it in g["liste"]) + "</ul>" for g in d["phrases"])
    echelle = "".join(f"<dt>{e(n)}</dt><dd>{e(t)}</dd>" for n, t in d["echelle"])
    nombre = sum(len(t["cas"]) for t in d["themes"])
    connus = {x["id"] for t in d["themes"] for x in t["cas"]}
    if inconnus := [x[3] for x in d["droit"] if x[3] not in connus]:
        sys.exit(f"arbitre.json : situation inconnue dans « droit » : {inconnus}")
    return f"""<h1>Arbitre de poche</h1>
<p class="chapo">Quoi faire quand la partie déraille, d'après le règlement officiel. Et quoi dire quand l'adversaire ne parle pas français.</p>
<p class="regle-or"><strong>Un doute, une erreur, un désaccord ?</strong> Arrête-toi, ne touche plus aux cartes et appelle un <b>Guide de Lore</b>, le nom des arbitres de Lorcana. L'appeler n'est jamais une accusation.</p>
<p class="actions"><a href="#situations">{nombre} situations</a><a href="#echelle">Les sanctions</a><a href="#droit">Le jeu « As-tu le droit ? »</a><a href="#a-l-etranger">Phrases en anglais, allemand et italien</a></p>
<h2 id="situations">Que se passe-t-il ?</h2>
<div id="filtre-cas" class="champ" hidden><label for="cherche-cas">Chercher une situation</label><input type="search" id="cherche-cas" placeholder="retard, encrier, téléphone…"></div>
<p id="etat-cas" class="note" role="status"></p>
{themes}
<h2 id="echelle">L'échelle des sanctions</h2>
<dl class="echelle">{echelle}</dl>
<p class="texte-libre">Le Guide de Lore principal peut s'écarter de ce barème dans un cas exceptionnel. Le niveau du tournoi, occasionnel ou compétitif, est annoncé par l'organisateur.</p>
<h2 id="droit">As-tu le droit ?</h2>
<p class="texte-libre">{len(d["droit"])} gestes de tournoi. Certains piègent même les habitués.</p>
<div id="jeu-droit" class="jeu-droit" hidden><p id="droit-numero" class="note"></p><p id="droit-geste" class="geste"></p>
<p class="actions"><button type="button" id="droit-oui">Oui</button><button type="button" id="droit-non">Non</button><button type="button" id="droit-suite" hidden>Continuer</button></p>
<p id="droit-reponse" role="status"></p></div>
<noscript><ul class="texte">{"".join(f"<li><strong>{e(g)}</strong> : {'oui' if ok else 'non'}. {e(p)}</li>" for g, ok, p, _ in d["droit"])}</ul></noscript>
<script type="application/json" id="donnees-droit">{json_page(d["droit"])}</script>
<p class="texte-libre">Le texte de ta carte paraît faux ? Regarde les <a href="mal-imprimees.html">cartes françaises mal imprimées</a>.</p>
<h2 id="a-l-etranger">Jouer à l'étranger</h2>
<p class="texte-libre">Turin, Zurich, Utrecht, Düsseldorf : touche une phrase pour l'afficher en grand, puis tourne-la vers ton adversaire. À Utrecht, l'anglais suffit.</p>
<div id="langues" class="choix-antiseche" role="group" aria-label="Langue des phrases" hidden><button type="button" value="en">Anglais</button><button type="button" value="de">Allemand</button><button type="button" value="it">Italien</button></div>
<div id="phrases" class="phrases">{phrases}</div>
<dialog id="grande-phrase" aria-label="Phrase en grand"><div class="texte-phrase"><p class="grand"></p><p class="petit-fr" lang="fr"></p></div>
<p class="actions"><button type="button" id="tourner">Tourner vers l'adversaire</button><button type="button" class="second" id="dire" hidden>Écouter</button><button type="button" class="second" id="fermer-phrase">Fermer</button></p></dialog>
<p class="note">Vérifié le {date_age(d["verifie"], 120)}. Sources : <a href="{TOURNOI_FR}" target="_blank" rel="noopener">règlement de tournoi</a> (RT) du 14/07/2026 et <a href="{SANCTIONS_EN}" target="_blank" rel="noopener">Play Correction Guidelines</a> (PCG) du 21/05/2024, en anglais. Une version française des sanctions circule encore, mais elle date de 2023 et diffère.
Résumé non officiel : sur place, la parole du Guide de Lore l'emporte. Les phrases sont traduites par le site, avec les mots de jeu des règles allemandes et italiennes.</p>"""


def matrice_avis(m: dict, matchups: dict) -> list:
    """avis[i][j] pour les archétypes de meta.json : moyenne des verdicts connus (-2 à 2), vus des deux côtés, donc avis[i][j] = -avis[j][i].
    None quand aucun guide ne parle du matchup."""
    decks, avis = avis_guides(m, matchups)
    guide = {a["id"]: f for f, a in decks}
    vus = {}                                                    # (archétype, archétype adverse) -> [poids]
    for (f, g), verdicts in avis.items():
        a, b = (next(i for i, x in guide.items() if x == y) for y in (f, g))
        vus.setdefault((a, b), []).extend(POIDS[v] for v in verdicts if v in POIDS)
    # Adversaires sans guide, reconnus à leur nom dans les tableaux
    noms = {"amber-steel": "Ambre/Acier", "powerline": "Ligne à haute tension"}
    for a, f in guide.items():
        if f == "guide.html":
            lignes = [(x["nom"], x["verdict"], x.get("archetype")) for x in matchups["matchups"]]
        else:
            corps = (ASSETS / f"{f[:-5]}-corps.html").read_text(encoding="utf-8")
            table = corps[corps.index('id="matchups"'):]
            lignes = [(th, NUANCES.get(td, td), None) for th, td in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td>', table[:table.index("</table>")])]
        for th, v, arch in lignes:
            for b, nom in noms.items():
                if (arch == b or (arch is None and nom in th)) and v in POIDS:
                    vus.setdefault((a, b), []).append(POIDS[v])
    ids = [a["id"] for a in m["archetypes"]]

    def valeur(a, b):
        moyennes = [signe * sum(v) / len(v) for signe, v in ((1, vus.get((a, b))), (-1, vus.get((b, a)))) if v]
        return round(sum(moyennes) / len(moyennes), 3) if moyennes and a != b else None
    return [[valeur(a, b) for b in ids] for a in ids]


# Conseils de deux joueurs de Podcana (épisode 166, 29/12/2026) : ce que tu croises, qui sont ces adversaires, puis (deck conseillé, par qui)
SALLES = [
    ("Beaucoup de Detectives", ["detectives"], [("princesses", "les deux")]),
    ("Beaucoup d'Améthyste ou d'Acier au milieu de gamme", ["purple-steel", "yurple", "green-steel"], [("leviathan", "les deux")]),
    ("Beaucoup d'aggro Ambre", ["princesses", "amber-steel"], [("leviathan", "l'un"), ("purple-steel", "l'autre")]),
    ("Beaucoup de contrôle", ["circle", "leviathan", "retro"], [("amber-steel", "l'un"), ("retro", "l'autre, si tu connais bien le deck")]),
    ("Un peu de tout", None, [("detectives", "l'un"), ("yurple", "l'autre")]),
]


def table_salles(decks: list, avis: list) -> str:
    """« Selon ta salle » : le conseil des joueurs, et ce qu'en disent les avis de matchups du site (moyenne pondérée par la part de chaque adversaire)."""
    rang = {d["id"]: i for i, d in enumerate(decks)}
    lignes = ""
    for salle, adversaires, choix in SALLES:
        for n, (deck, qui) in enumerate(choix):
            i = rang[deck]
            notes = [(avis[i][rang[a]], decks[rang[a]]["part"]) for a in (adversaires or rang) if a != deck and avis[i][rang[a]] is not None]
            moyenne = sum(v * p for v, p in notes) / sum(p for _, p in notes)
            accord = "Favorables" if moyenne >= 0.5 else "Défavorables" if moyenne <= -0.5 else "Partagés"
            tete = f'<th scope="rowgroup" rowspan="{len(choix)}">{e(salle)}</th>' if n == 0 else ""
            lignes += f'<tr>{tete}<td><a href="{e(decks[i]["guide"])}">{e(decks[i]["nom"])}</a><br><span class="info">{e(qui)}</span></td><td>{accord}</td></tr>'
    return ('<div class="tableau"><table class="comparatif gauche"><thead><tr><th scope="col">Dans ta salle</th><th scope="col">Leur choix</th>'
            f'<th scope="col">Nos matchups</th></tr></thead><tbody>{lignes}</tbody></table></div>')


# Prise en main, d'après trois joueurs (The Lore College et Stygiian le 01/01/2027, KoBaC le 31/12/2026) : (niveau, decks, ce qu'ils en disent)
PRISE_EN_MAIN = [
    ("Sans entraînement", ["princesses", "amber-steel"], "L'aggro pose les questions et l'adversaire doit avoir les réponses. Ambre/Émeraude, avec Elinor, est le premier choix de The Lore College ; KoBaC le trouve aussi plus facile. Pour Stygiian, Ambre/Acier n'est pas difficile à prendre en main."),
    ("Si tu joues déjà régulièrement", ["detectives", "purple-steel", "green-steel", "yurple"], "Des plans clairs, mais l'ordre des actions compte : The Lore College voit beaucoup d'erreurs avec Detectives. KoBaC classe Émeraude/Acier parmi les plus faciles."),
    ("À travailler avant", ["circle", "leviathan", "retro"], "Très forts une fois maîtrisés. Il faut connaître leurs lignes de jeu : les trois joueurs le disent de Rétro, deux sur trois de Circle of Life."),
]


def liste_prise_en_main(decks: list) -> str:
    """En liste, pas en tableau : la colonne d'explications sortait de l'écran d'un téléphone."""
    par_id = {d["id"]: d for d in decks}
    return '<ul class="texte">' + "".join(f'<li><strong>{e(niveau)}</strong> : {", ".join(f'<a href="{e(par_id[i]["guide"])}">{e(par_id[i]["nom"])}</a>' for i in ids)}.<br>{e(avis)}</li>' for niveau, ids, avis in PRISE_EN_MAIN) + "</ul>"


# Seuils de X Tintin (vidéo du 31/12/2026), au départ d'Ambre/Améthyste : (adversaire, part de la salle où il change en %, nombre sur 15 adversaires, deck conseillé)
DEFAUT = "yurple"
SEUILS = [("leviathan", 15, 3, "detectives"), ("detectives", 30, 5, "princesses"), ("princesses", 45, 7, "purple-steel"), ("yurple", 45, 7, "leviathan"), (None, 60, 9, "detectives")]


def taux_mesures(source: str) -> dict:
    """(deck, adversaire) -> % de matchs gagnés (assets/duels.json), « ligne » (moyenne des semaines) ou « tournoi » ; à défaut, l'autre source."""
    taux = {}
    for x in json.loads((ASSETS / "duels.json").read_text(encoding="utf-8"))["duels"]:
        joues = sum(n for _, n in x.get("semaines", []))
        ligne = sum(p * n for p, n in x["semaines"]) / joues if joues else None
        tournoi = 100 * x["tampa"][0] / sum(x["tampa"]) if x.get("tampa") else None
        v = (ligne if ligne is not None else tournoi) if source == "ligne" else (tournoi if tournoi is not None else ligne)
        taux[x["a"], x["b"]], taux[x["b"], x["a"]] = v, 100 - v
    return taux


def seuil_mesure(taux: dict, parts: dict, adversaire: str, deck: str) -> float | None:
    """Part de la salle (en %) où `deck` passe devant DEFAUT quand `adversaire` y prend de la place, le reste gardant ses proportions ; None si jamais."""
    def contre(d, a):
        return 50 if d == a else taux.get((d, a))

    def reste(d):
        v = [(contre(d, a), p) for a, p in parts.items() if a != adversaire and contre(d, a) is not None]
        return sum(t * p for t, p in v) / sum(p for _, p in v)
    avance = reste(DEFAUT) - reste(deck)
    gain = contre(deck, adversaire) - contre(DEFAUT, adversaire)
    if gain <= 0 or avance + gain <= 0:
        return None
    return max(0, 100 * avance / (avance + gain))


def table_seuils(decks: list) -> str:
    """Les seuils de X Tintin, à côté de ceux que donnent les matchs mesurés (en ligne, puis au dernier grand tournoi)."""
    par_id = {d["id"]: d for d in decks}
    parts = {d["id"]: d["part"] for d in decks if d["id"] != "autres"}
    sources = [taux_mesures(s) for s in ("ligne", "tournoi")]
    lignes = ""

    def nom(d):                                                 # coupure permise après « / » : tient sur un téléphone
        return e(par_id[d]["nom"]).replace("/", "/<wbr>")
    for adversaire, part, nombre, deck in SEUILS:
        mesures = [seuil_mesure(t, parts, adversaire, deck) for t in sources] if adversaire else []
        if None in mesures:                                     # les matchs mesurés ont changé : le dire, sans bloquer le site
            nous = "Ne vont pas dans ce sens"
        else:
            bornes = sorted({round(x) for x in mesures})
            nous = " à ".join(map(str, bornes)) + " %" if bornes else "Pas mesuré"
        lignes += (f'<tr><th scope="row">{nom(adversaire) if adversaire else "Decks maison, hors méta"}</th><td>{part} %<br><span class="info">{nombre} sur 15</span></td>'
                   f'<td><a href="{e(par_id[deck]["guide"])}">{nom(deck)}</a></td><td>{nous}</td></tr>')
    return ('<div class="tableau"><table class="comparatif gauche"><thead><tr><th scope="col">Dans ta salle</th><th scope="col">Son seuil</th>'
            f'<th scope="col">Pour jouer</th><th scope="col">Nos mesures</th></tr></thead><tbody>{lignes}</tbody></table></div>')


def page_proteger(base: dict) -> str:
    """Protège-cartes, cartes marquées et boîte : ce que dit le règlement (texte dans assets/proteger-corps.html, à relire quand le règlement change)."""
    return rendre(base, "proteger-corps.html")[0]


def page_scelle(base: dict) -> str:
    """Scellé et Pack Rush : règles, conseils chiffrés (prive/outils-controle/simuler-scelle.py) et tirage d'entraînement (assets/scelle.js)."""
    corps, citees = rendre(base, "scelle-corps.html")
    raretes = {"Commune", "Inhabituelle", "Rare", "Très Rare", "Légendaire"}
    complets = [s for s in base["sets"] if s.isdigit() and raretes <= {i["rarete"] for c in base["cartes"] for i in c["imp"] if i["set"] == s}]
    choix = "".join(f'<option value="{s}">{e(base["sets"][s])}</option>' for s in sorted(complets, key=int, reverse=True))
    return corps.replace("<!--chapitres-->", choix).replace("<!--tournoi-->", TOURNOI_FR) + donnees_page(citees, base)


def page_coconut(base: dict) -> str:
    """Format Coconut, la bêta à plusieurs (assets/coconut.json et coconut-corps.html)."""
    d = json.loads((ASSETS / "coconut.json").read_text(encoding="utf-8"))
    par_nom = {c["en"]: c for c in base["cartes"]}
    corps, citees = rendre(base, "coconut-corps.html")
    if inconnues := [x["en"] for x in d["cartes"] + d["interdites"] if x["en"] not in par_nom or "encre" in x and x["encre"].split("/") != par_nom[x["en"]]["encres"]]:
        raise SystemExit(f"coconut.json : carte inconnue ou encre différente : {', '.join(inconnues)}")
    blocs = ""
    for encre in [*ENCRES, "/"]:                               # « / » : les cartes à deux encres, ensemble à la fin
        lis = ""
        for x in (x for x in d["cartes"] if x["encre"] == encre or encre == "/" in x["encre"]):
            c = par_nom[x["en"]]
            deux = f'<p class="encres">{pastilles(c["encres"])}</p>' if encre == "/" else ""
            if c not in citees:
                citees.append(c)
            i = citees.index(c)
            lis += (f'<li><button type="button" class="carte" data-i="{i}" tabindex="-1" aria-hidden="true"><img src="{e(base["images"] + c["imp"][0]["mini"])}" alt="" width="367" height="512" loading="lazy" decoding="async"></button>'
                    f'<div><h4><button type="button" class="lien" data-i="{i}">{e(c["nom"])}</button></h4>{deux}<p>{e(x["effet"])}</p></div></li>')
        titre = "<h3>Deux encres</h3>" if encre == "/" else f'<h3 class="encres">{pastilles([encre])}</h3>'
        blocs += f'{titre}\n<ul class="cartes-cles coconut" style="--n:3">{lis}</ul>\n' if lis else ""
    return corps.replace("<!--coconut-->", blocs).replace("<!--bans-->", BANS_FR).replace("<!--verifie-->", date_fr(d["verifie"])) + donnees_page(citees, base)


def page_quel_deck(m: dict, matchups: dict) -> str:
    """« Quel deck jouer ? » (assets/quel-deck.js) : le terrain attendu croisé avec les avis des guides, puis des tournois simulés."""
    parts = parts_decks(m)
    decks = [{"id": a["id"], "nom": a["nom"], "part": parts[a["id"]], "encres": a["encres"],
              "guide": "guide.html" if a["id"] == "leviathan" else a["lien"] if (a.get("lien") or "").startswith("guide-") else ""} for a in m["archetypes"]]
    avis = matrice_avis(m, matchups)
    decks.append({"id": "autres", "nom": "Autres decks", "part": round(100 - sum(d["part"] for d in decks), 1), "encres": [], "guide": ""})
    avis = [ligne + [None] for ligne in avis] + [[None] * len(decks)]
    ordre = sorted(range(len(decks)), key=lambda i: (decks[i]["id"] == "autres", -decks[i]["part"]))
    decks, avis = [decks[i] for i in ordre], [[avis[i][j] for j in ordre] for i in ordre]
    reglettes = "".join(f'<li><label for="part-{d["id"]}">{e(d["nom"])} <span class="encres">{pastilles(d["encres"])}</span></label>'
                        f'<input type="range" id="part-{d["id"]}" name="part-{d["id"]}" min="0" max="60" step="1" value="{round(d["part"])}"><output for="part-{d["id"]}">{str(d["part"]).replace(".", ",")} %</output></li>' for d in decks)
    donnees = [{k: v for k, v in d.items() if k != "encres"} for d in decks]
    return f"""<h1>Quel deck jouer ?</h1>
<p class="chapo">Dis ce que tu penses croiser : la page classe les decks du site contre ce terrain, puis joue le tournoi des centaines de fois.</p>
<p class="texte-libre">Tu découvres ces decks ? <a href="{VIDEO_DECKS}" target="_blank" rel="noopener">Les huit principaux, présentés en six minutes sur YouTube</a>.</p>
<div class="duo terrain"><section><h2 id="terrain-attendu">Le terrain attendu</h2>
<div id="modeles" class="choix-antiseche" role="group" aria-label="Partir d'un terrain type"><button type="button" value="tampa" class="second petit">Comme à Tampa</button><button type="button" value="detectives" class="second petit">Beaucoup de Detectives</button><button type="button" value="circle" class="second petit">Beaucoup de Circle</button><button type="button" value="egal" class="second petit">Un peu de tout</button></div>
<form id="terrain"><ul class="reglettes">{reglettes}</ul>
<div class="champ"><label for="poids">Un matchup favorable se gagne</label><select id="poids" name="poids"><option value="55">55 fois sur 100</option><option value="60" selected>60 fois sur 100</option><option value="65">65 fois sur 100</option></select></div></form></section>
<section><h2 id="resultat">Les decks les mieux placés</h2>
<p id="resume-terrain" class="texte-libre" role="status"></p>
<ol id="classement-decks" class="classement-decks"></ol>
<p class="note">Le pourcentage est la part des matchs gagnés à niveau égal. Un deck que tu connais par cœur vaut souvent plus que deux ou trois points ici.</p></section></div>
<h2 id="salle">Tu connais ta salle ? L'avis de deux joueurs</h2>
<p class="texte-libre">En boutique, on recroise souvent les mêmes decks. Voici ce que choisiraient les deux joueurs de <a href="https://youtu.be/j0o6h-tWiXw" target="_blank" rel="noopener">How to ATTACK Your Local Meta</a> (Podcana 166, 29/12/2026), à côté de ce que disent nos propres matchups.</p>
{table_salles(decks, avis)}
<p class="note">Ce sont des avis, pas des mesures, et l'un des deux est un spécialiste de Leviathan Retro. Quand la dernière colonne dit « Défavorables », nos matchups les contredisent : essaie quelques parties avant de choisir.</p>
<h3 id="seuils">Un deck par défaut, et quand en changer</h3>
<p class="texte-libre">X Tintin part d'<a href="guide-ambre-amethyste.html">Ambre/Améthyste</a>, puis compte les decks inscrits. Il n'en change que si un adversaire prend trop de place, par exemple 3 joueurs sur 15 (<a href="https://youtu.be/CjGDYnTdJwk" target="_blank" rel="noopener">sa vidéo du 31/12/2026</a>).</p>
{table_seuils(decks)}
<p class="note">« Nos mesures » : la part à partir de laquelle l'autre deck passe devant, selon les matchs en ligne ou ceux de Tampa. Un écart large veut dire que les deux sources ne sont pas d'accord. Ces calculs supposent que tu joues aussi bien les deux decks : si tu connais mal l'autre, garde le tien.</p>
<h2 id="prise-en-main">Ton tournoi est dans quelques jours ?</h2>
<p class="texte-libre">Quels decks se prennent en main vite, et lesquels demandent des parties d'avance ? L'avis de <a href="https://youtu.be/Ej3QmYuEE60" target="_blank" rel="noopener">The Lore College</a>, complété par <a href="https://youtu.be/HbRMJlhnJW0" target="_blank" rel="noopener">KoBaC</a> et <a href="https://youtu.be/n4HwfSsrfN4" target="_blank" rel="noopener">Stygiian</a>.</p>
{liste_prise_en_main(decks)}
<p class="note">Ce sont des avis, pas des mesures : facile à jouer ne veut pas dire meilleur (<a href="meta.html#trente-jours">les résultats des 30 derniers jours</a>). Si tu connais déjà bien un deck, garde-le.</p>
<h2 id="preparation">Avec mon deck, que travailler d'abord ?</h2>
<div class="champ choix-deck"><label for="mon-choix">Mon deck</label><select id="mon-choix">{"".join(f'<option value="{e(d["id"])}">{e(d["nom"])}</option>' for d in decks if d["guide"])}</select></div>
<p id="phrase-preparation" class="texte-libre" role="status"></p>
<ol id="a-travailler" class="classement-decks a-travailler"></ol>
<p class="note">Sur 7 rondes. En tête : les adversaires que tu croiseras souvent et contre qui tu pars derrière. C'est là qu'une heure d'entraînement rapporte le plus.</p>
<h2 id="simulation">Et si le tournoi avait lieu ?</h2>
<p class="texte-libre">128 joueurs, 7 rondes, un top 8. Un deck à « × 1,50 » place une fois et demie plus de joueurs dans le top 8 que sa part du terrain.</p>
<div class="tableau"><table id="top8"><thead><tr><th>Deck</th><th>Terrain</th><th>Top 8</th><th>Rendement</th></tr></thead><tbody></tbody></table></div>
<p id="etat-top8" class="note" role="status"></p>
<p class="actions"><button type="button" id="avancer" disabled>Voir la semaine d'après</button></p>
<p class="texte-libre">Ce bouton suppose qu'un tiers des joueurs passe aux decks qui viennent de réussir. Appuie plusieurs fois : le méta tourne, et le bon choix aussi.</p>
<h2 id="methode">D'où viennent ces chiffres</h2>
<ul class="texte"><li><strong>Le terrain de départ</strong> : la part de chaque deck dans le classement par archétype de <a href="{e(m["parts"]["url"])}" target="_blank" rel="noopener">{e(m["parts"]["source"])}</a> ({milliers(m["parts"]["decks"])} decks, relevé du {date_fr(m["parts"]["releve"])}). Les versions d'Ambre/Améthyste comptent ensemble, Merida comprise.</li>
<li><strong>Les matchups</strong> : les avis des <a href="meta.html">guides du site</a>, traduits en chances de gagner. Ils suivent les parties en ligne des dernières semaines et les matchs de Tampa quand il y en a assez, sinon l'avis de joueurs. « Plutôt favorable » compte pour moitié.</li>
<li><strong>Sans avis</strong>, un matchup compte 50/50. Quand deux guides se contredisent, la page prend le milieu.</li></ul>
<script type="application/json" id="donnees-terrain">{json_page({"decks": donnees, "avis": avis})}</script>
<noscript><p>Le calcul a besoin de JavaScript.</p></noscript>"""


def page_mon_tournoi(m: dict) -> str:
    """« Mon tournoi » (assets/mon-tournoi.js) : résultats notés ronde par ronde, chances d'atteindre l'objectif, historique dans le navigateur."""
    options = "".join(f'<option value="{e(a["id"])}">{e(a["nom"])}</option>' for a in m["archetypes"]) + '<option value="autre">Autre deck</option>'
    rondes = "".join(f"<option>{n}</option>" for n in range(3, 16))
    objectifs = "".join(f'<option value="{n}">Top {n}</option>' for n in (4, 8, 16, 32, 64, 128)) + '<option value="points">Un nombre de points</option>'
    scores = "".join(f'<button type="submit" value="{v}" class="{c}">{e(n)}</button>' for v, n, c in (
        ("2-0", "Gagné 2-0", "gagne"), ("2-1", "Gagné 2-1", "gagne"), ("1-2", "Perdu 1-2", "perte"), ("0-2", "Perdu 0-2", "perte"), ("1-1", "Nul", "nul"), ("nul", "Nul convenu", "nul"), ("bye", "Sans adversaire", "gagne")))
    return f"""<h1>Mon tournoi</h1>
<p class="chapo">Note tes résultats entre deux rondes. La page te dit ce que vaut une victoire, un nul ou une défaite pour la suite.</p>
<section class="tableau-bord" aria-labelledby="ou-j-en-suis"><div class="etat-tournoi"><h2 id="ou-j-en-suis">Avant la ronde 1</h2><p><strong id="mon-bilan">0-0-0</strong> <span id="mes-points">0 point</span></p></div>
<ul id="issues" class="issues"></ul><p id="conseil" role="status"></p></section>
<div class="duo"><section><h2 id="titre-ajout">Résultat de la ronde 1</h2>
<form id="ajout-ronde"><div class="champ"><label for="adversaire">Deck adverse</label><select id="adversaire" name="adversaire"><option value="">Je ne sais pas</option>{options}</select></div>
<div class="champ"><label for="note-ronde">Note (facultatif)</label><input id="note-ronde" name="note" maxlength="200" autocomplete="off" placeholder="Ce qui a fait la différence"></div>
<div id="scores" class="scores" role="group" aria-label="Résultat">{scores}</div></form>
<p id="message-tournoi" class="note" role="status"></p>
<ol id="liste-rondes" class="liste-rondes"></ol>
<p class="actions" id="fin-tournoi" hidden><button type="button" id="copier-tournoi" class="second">Copier le résumé</button><button type="button" id="ranger-tournoi" class="second">Terminer et ranger</button></p></section>
<section><h2 id="ce-tournoi">Le tournoi</h2>
<form id="reglages-tournoi"><div class="champ large"><label for="nom-tournoi">Nom</label><input id="nom-tournoi" name="nom" maxlength="80" autocomplete="off" placeholder="Championnat de set"></div>
<div class="champ"><label for="nb-joueurs">Joueurs (8 à 3 000)</label><input type="number" id="nb-joueurs" name="joueurs" min="8" max="3000" inputmode="numeric" aria-describedby="erreur-joueurs"></div>
<div class="champ"><label for="nb-rondes">Rondes suisses</label><select id="nb-rondes" name="rondes">{rondes}</select></div>
<p id="erreur-joueurs" class="note large" role="alert" hidden>Indique un nombre entre 8 et 3 000.</p>
<div class="champ"><label for="objectif">Mon objectif</label><select id="objectif" name="objectif">{objectifs}</select></div>
<div class="champ" id="champ-seuil" hidden><label for="seuil">Points à atteindre</label><input type="number" id="seuil" name="seuil" min="1" max="60" inputmode="numeric"></div>
<div class="champ"><label for="mon-deck">Mon deck</label><select id="mon-deck" name="deck"><option value="">Non précisé</option>{options}</select></div>
<div class="champ large"><label for="niveau">Mes chances de gagner une ronde : <output id="valeur-niveau" for="niveau">50 %</output></label><input type="range" id="niveau" name="niveau" min="30" max="75" step="5"></div></form></section></div>
<section id="historique-tournois" hidden><h2>Mes tournois</h2><ul id="liste-tournois" class="liste-rondes"></ul>
<div id="table-contre-qui"><h3>Contre qui je gagne</h3><div class="tableau"><table><thead><tr><th>Adversaire</th><th>Rondes</th><th>Bilan</th></tr></thead><tbody id="contre-qui"></tbody></table></div></div></section>
<h2 id="calcul">Comment c'est calculé</h2>
<ul class="texte"><li>Le navigateur rejoue le tournoi entier des centaines de fois : tes rondes passées gardent leur résultat, les autres joueurs ont une chance sur deux, avec quelques nuls.</li>
<li>À égalité de points, la page compare la force des adversaires rencontrés. C'est une estimation : le règlement ne détaille pas le départage, et les abandons ne sont pas comptés. Le classement de Play Hub fait foi.</li>
<li>Le nombre de rondes suit le <a href="se-preparer.html#rondes">barème conseillé</a>. Change-le si l'organisateur fait autrement.</li>
<li>Tout reste dans ton navigateur. Rien n'est envoyé.</li></ul>
<p class="note">Entre deux rondes seulement : pendant un match, consulter des notes est de l'<a href="arbitre.html#notes">aide extérieure</a>.</p>
<noscript><p>Le suivi a besoin de JavaScript.</p></noscript>"""


def page_carnet(m: dict) -> str:
    """« Carnet de parties » (assets/carnet.js) : matchs notés à la main ou repris du compteur, bilan par adversaire et selon qui commence."""
    tries = sorted(m["archetypes"], key=lambda a: -a.get("part", 0))
    options = "".join(f'<option value="{e(a["id"])}">{e(a["nom"])}</option>' for a in tries) + '<option value="autre">Autre deck</option>'
    duels = {a["id"]: {} for a in tries}
    for f in lire_fiches():
        lien = f'duel-{f["a"]}-{f["b"]}.html'
        for x, y in ((f["a"], f["b"]), (f["b"], f["a"])):
            if x in duels:
                duels[x][y] = lien
    donnees = json.dumps([{"id": a["id"], "nom": a["nom"], "encres": [classe(x) for x in a["encres"]], "duels": duels[a["id"]]} for a in tries], ensure_ascii=False).replace("<", "\\u003c")

    def choix(nom, legende, *valeurs):
        return f'<div class="bascule" role="radiogroup" aria-label="{legende}">' + "".join(f'<label class="{c}"><input type="radio" name="{nom}" value="{v}"><span>{t}</span></label>' for v, t, c in valeurs) + "</div>"
    parties = "".join(f'<fieldset class="partie-carnet large" id="partie{k}"{"" if k == 1 else " hidden"}><legend>Partie {k}</legend>{choix(f"g{k}", f"Résultat de la partie {k}", (1, "Gagnée", "gagne"), (0, "Perdue", "perte"))}'
                      f'{choix(f"c{k}", f"Qui commence la partie {k}", (1, "Je commence", ""), (0, "Je suis second", ""))}</fieldset>' for k in (1, 2, 3))
    lieux = '<option value="tournoi">Tournoi</option><option value="entrainement">Entraînement</option><option value="ligne">En ligne</option>'
    return f"""<h1>Carnet de parties</h1>
<p class="chapo">Note tes matchs en quelques secondes. Le carnet te montre contre quels decks tu gagnes, et si commencer change tes résultats.</p>
<div class="duo carnet"><section><h2 id="titre-saisie">Noter un match</h2>
<section id="du-compteur" class="du-compteur" aria-labelledby="titre-du-compteur" hidden><h3 id="titre-du-compteur">Rondes de ton compteur</h3><ul id="rondes-compteur" class="liste-rondes"></ul></section>
<form id="ajout-match"><div class="champ"><label for="mon-deck-carnet">Mon deck</label><select id="mon-deck-carnet" name="deck"><option value="">Non précisé</option>{options}</select></div>
<div class="champ"><label for="contre">Deck adverse</label><select id="contre" name="contre"><option value="">Je ne sais pas</option>{options}</select></div>
{parties}
<div class="champ"><label for="date-match">Date</label><input type="date" id="date-match" name="date"></div>
<div class="champ"><label for="lieu">Où</label><select id="lieu" name="lieu">{lieux}</select></div>
<div class="champ large"><label for="note-match">Note (facultatif)</label><input id="note-match" name="note" maxlength="300" autocomplete="off" placeholder="Ce qui a fait la différence"></div>
<p class="actions large"><button id="noter">Noter le match</button><button type="button" id="annuler-saisie" class="second" hidden>Annuler</button><span id="score-saisi" class="info" role="status"></span></p></form>
<p id="message-carnet" class="note" role="status"></p></section>
<section aria-labelledby="titre-bilan"><h2 id="titre-bilan">Mon bilan</h2>
<p id="carnet-vide">Ton bilan apparaîtra ici dès le premier match noté.</p>
<div id="stats" hidden><form id="filtres-carnet"><div class="champ"><label for="avec">Avec</label><select id="avec" name="avec"><option value="">Tous mes decks</option>{options}</select></div>
<div class="champ"><label for="ou">Où</label><select id="ou" name="ou"><option value="">Partout</option>{lieux}</select></div>
<div class="champ"><label for="periode">Période</label><select id="periode" name="periode"><option value="0">Depuis le début</option><option value="30">30 derniers jours</option><option value="90">90 derniers jours</option></select></div></form>
<p id="resume-carnet" role="status"></p>
<dl id="chiffres-carnet" class="chiffres ligne"></dl>
<p id="prudence" class="note" hidden>Moins de 30 matchs : la chance pèse encore beaucoup dans ces chiffres.</p>
<p id="a-travailler" class="note" hidden></p>
<div id="tableau-carnet" class="tableau"><table class="comparatif"><thead><tr><th scope="col">Contre</th><th scope="col">Bilan</th><th scope="col">Victoires</th><th scope="col">En 1<sup>er</sup></th><th scope="col">En 2<sup>d</sup></th></tr></thead><tbody id="corps-carnet"></tbody></table></div></div></section></div>
<section aria-labelledby="titre-matchs"><h2 id="titre-matchs">Mes matchs</h2>
<ul id="liste-carnet" class="liste-rondes liste-carnet"></ul>
<p class="actions"><button type="button" id="plus-carnet" class="second" hidden>Voir plus</button></p>
<p class="actions"><button type="button" id="exporter-carnet" class="second">Exporter</button><label class="bouton second" for="importer-carnet">Importer</label><input type="file" id="importer-carnet" class="invisible" accept=".csv,text/csv"></p>
<p class="info">Le carnet reste dans ce navigateur : rien n'est envoyé. Pour le garder ou le passer sur un autre appareil, exporte-le, puis importe le fichier là-bas.</p></section>
<h2 id="lire-carnet">Comment lire les chiffres</h2>
<ul class="texte"><li>« Victoires » compte les matchs. « En 1<sup>er</sup> » et « En 2<sup>d</sup> » comptent les parties, quand tu as précisé qui commençait.</li>
<li>Sous 10 matchs contre un deck, le carnet écrit « trop peu » : un pourcentage tromperait plus qu'il n'aiderait.</li>
<li>Une ronde rangée dans le <a href="compteur.html">compteur de partie</a> est proposée ici, avec son score. Il reste à vérifier les decks.</li></ul>
<script type="application/json" id="donnees-carnet">{donnees}</script>
<noscript><p>Le carnet a besoin de JavaScript.</p></noscript>"""


def page_mini_tournoi(m: dict) -> str:
    """« Mini-tournoi » (assets/mini-tournoi.js, moteur assets/suisse.js) : un organisateur, un appareil, rondes suisses et tableau final."""
    options = '<option value="">Deck</option>' + "".join(f'<option value="{e(a["id"])}">{e(a["nom"])}</option>' for a in m["archetypes"]) + '<option value="autre">Autre deck</option>'
    rondes = '<option value="0">Conseillé</option>' + "".join(f'<option value="{n}">{n}</option>' for n in range(1, 10))
    return f"""<h1>Mini-tournoi</h1>
<p class="chapo">Organise un tournoi entre amis, de 3 à 64 joueurs, sur un seul téléphone. La page fait les tables, le classement et le tableau final.</p>
<div class="entete-mini"><h2 id="nom-mini">Mon mini-tournoi</h2><button type="button" id="effacer-mini" class="second petit" hidden>Effacer</button></div>
<p id="mode-suivi" class="note" hidden>Tu suis ce tournoi en lecture seule, tel qu'il était à l'envoi du lien. <a href="mini-tournoi.html">Organiser le mien</a></p>
<p id="message-mini" class="note" role="status"></p>
<div id="inscriptions" class="duo"><section aria-labelledby="titre-inscrits"><h3 id="titre-inscrits">Les joueurs</h3>
<form id="ajout-joueur"><div class="champ"><label for="noms-mini">Un pseudo, ou une liste collée (un par ligne)</label><textarea id="noms-mini" rows="2" autocomplete="off" spellcheck="false"></textarea></div><button>Ajouter</button></form>
<p id="inscrits" class="info" role="status"></p><ol id="liste-inscrits" class="liste-rondes liste-inscrits"></ol></section>
<section aria-labelledby="titre-format"><h3 id="titre-format">Le format</h3>
<form id="reglages-mini"><div class="champ large"><label for="nom-du-mini">Nom du tournoi</label><input id="nom-du-mini" name="nom" maxlength="60" autocomplete="off" placeholder="Soirée du vendredi"></div>
<div class="champ"><label for="format-mini">Match</label><select id="format-mini" name="format"><option value="3">Deux parties gagnantes</option><option value="1">Une seule partie</option></select></div>
<div class="champ"><label for="minutes-mini">Durée d'une ronde</label><select id="minutes-mini" name="minutes">{"".join(f'<option value="{n}">{n} minutes</option>' for n in (20, 25, 30, 40, 50, 60))}</select></div>
<div class="champ"><label for="rondes-mini">Rondes suisses</label><select id="rondes-mini" name="rondes">{rondes}</select></div>
<div class="champ"><label for="top-mini">Tableau final</label><select id="top-mini" name="top"><option value="-1">Conseillé</option><option value="0">Sans</option><option value="2">Finale seule</option><option value="4">Top 4</option><option value="8">Top 8</option></select></div></form>
<p class="actions"><button type="button" id="lancer" disabled>Lancer la ronde 1</button></p><p id="lancer-aide" class="info"></p></section></div>
<section id="partie-ronde" hidden>
<div id="podium" class="tableau-bord podium" hidden><h3>Vainqueur</h3><p><strong id="vainqueur"></strong> <span id="vainqueur-detail"></span></p><p class="actions"><button type="button" id="rouvrir" class="second petit">Corriger un score</button></p></div>
<div id="ronde-en-cours"><div class="entete-ronde"><h3 id="titre-ronde"></h3><p class="chrono-mini"><strong id="chrono-mini" role="timer"></strong> <button type="button" id="demarrer-chrono" class="second petit">Démarrer</button></p></div>
<ol id="tables" class="tables"></ol>
<p class="actions"><button type="button" id="suite" disabled></button><button type="button" id="defaire" class="second">Revenir en arrière</button><span id="reste" class="info" role="status"></span></p></div></section>
<p class="actions" id="partie-partage" hidden><button type="button" id="copier-mini" class="second">Copier pour Discord</button><button type="button" id="lien-mini" class="second">Copier le lien de suivi</button></p>
<section id="partie-classement" hidden><h3>Classement</h3>
<div class="tableau"><table class="comparatif classement-mini"><thead><tr><th scope="col">Rang</th><th scope="col">Joueur</th><th scope="col">Points</th><th scope="col">Bilan</th><th scope="col">Adversaires</th><th scope="col">Parties</th><th scope="col" id="colonne-actions"><span class="invisible">Abandon</span></th></tr></thead><tbody id="corps-classement"></tbody></table></div>
<div id="bloc-passees"><h3>Rondes passées</h3><div id="rondes-passees"></div></div></section>
<h2 id="regles-mini">Comment ça marche</h2>
<ul class="texte"><li><strong>Rondes suisses :</strong> chacun affronte un joueur au même nombre de points, sans rejouer deux fois le même adversaire tant que c'est possible. Personne n'est éliminé avant le tableau final.</li>
<li><strong>Points :</strong> 3 pour une victoire, 1 pour un nul. Si les joueurs sont en nombre impair, le moins bien classé gagne la ronde sans jouer, une seule fois si possible.</li>
<li><strong>À égalité :</strong> la page compare la force des adversaires rencontrés (« Adversaires »), puis la part de parties gagnées (« Parties »). C'est notre choix pour un tournoi amical, pas le règlement officiel.</li>
<li><strong>Données :</strong> tout reste sur l'appareil de l'organisateur. Le lien de suivi contient les pseudos et les scores : évite les vrais noms, et ne l'envoie qu'aux joueurs.</li></ul>
<p class="note">Pour un tournoi officiel, passe par une boutique et Play Hub. En cas de doute sur une règle, ouvre <a href="arbitre.html">l'arbitre de poche</a>.</p>
<template id="decks-mini">{options}</template>
<dialog id="demande" class="confirmer" aria-labelledby="titre-demande"><form method="dialog"><h2 id="titre-demande"></h2><p id="texte-demande"></p><p class="actions"><button value="oui">Oui</button><button value="non" class="second" autofocus>Non</button></p></form></dialog>
<noscript><p>Le mini-tournoi a besoin de JavaScript.</p></noscript>"""


def page_lieux(base: dict, decks: list) -> str:
    """Les règles des lieux (assets/lieux.html), relues avec les règles complètes (4.6.8, 4.7 et 5.6), puis les lieux joués dans les decks du site."""
    corps, citees = rendre(base, "lieux.html")
    legaux = [c for c in base["cartes"] if c["type"] == "Lieu" and c["core"]]
    joues = collections.defaultdict(list)
    for d in decks:
        for q, c in d["liste"]:
            if c["type"] == "Lieu":
                joues[c["cle"]].append((q, d))
    figures = ""
    for c in sorted((c for c in legaux if c["cle"] in joues), key=lambda c: (-len(joues[c["cle"]]), c["nom"])):
        if c not in citees:
            citees.append(c)
        ou = " ; ".join(f'<a href="{d["slug"]}.html">{e(d["titre"])}</a> ({q})' for q, d in joues[c["cle"]])
        figures += (f'<li><button type="button" class="lien" data-i="{citees.index(c)}">{e(c["nom"])}</button> : coût {c["cout"]}, déplacement {c["depl"]}, volonté {c["volonte"]}, Lore {c["lore"]}. Joué par {ou}.</li>')
    return f"""{corps}
<h2 id="joues">Les lieux joués en tournoi</h2>
<p class="texte-libre">Sur {len(legaux)} lieux légaux en Core, voici ceux des listes de tournoi du site, avec le nombre d'exemplaires. <a href="cartes.html?type=Lieu&amp;core=1">Voir tous les lieux</a>.</p>
<ul class="texte">{figures}</ul>
<p class="actions"><a href="regles.html">Toutes les règles</a><a href="apprendre.html">Apprendre à jouer</a><a href="mot-insaisissable.html">Insaisissable</a></p>
<p class="note">Texte comparé aux <a href="{REGLES_FR}" target="_blank" rel="noopener">règles complètes</a> version 2.3.0 le {date_fr("2026-12-26")}. En tournoi, c'est l'arbitre qui tranche.</p>
{donnees_page(citees, base)}"""


def marquer(avant: str, apres: str) -> tuple:
    """Les deux textes en HTML, avec <mark> sur les mots qui diffèrent."""
    a, b = avant.split(" "), apres.split(" ")
    ha, hb = [], []
    for op, i, j, k, l in difflib.SequenceMatcher(None, [x.lower().strip(".,") for x in a], [x.lower().strip(".,") for x in b], autojunk=False).get_opcodes():
        for sortie, mots in ((ha, a[i:j]), (hb, b[k:l])):
            if mots:
                sortie.append(e(" ".join(mots)) if op == "equal" else f'<mark>{e(" ".join(mots))}</mark>')
    return " ".join(ha), " ".join(hb)


STATUTS = {"errata": "Errata officiel", "visuel": "Visuel officiel corrigé, sans annonce trouvée",
           "reedition": "Texte corrigé à la réédition", "aucun": "Aucune correction officielle trouvée"}


def page_mal_imprimees(base: dict) -> str:
    """Les cartes françaises dont le texte en carton change le jeu (assets/mal-imprimees.json, posé sur les cartes par donnees.py)."""
    d = json.loads((ASSETS / "mal-imprimees.json").read_text(encoding="utf-8"))
    fautes = [(c, x) for c in base["cartes"] for x in c.get("imprime", [])]
    attendu = len(d["cartes"]) + len(d["rempart"]["cartes"])
    if len(fautes) != attendu:
        raise SystemExit(f"mal-imprimees.json : {attendu} cartes, {len(fautes)} dans cartes.json. Relance donnees.py.")
    citees = []

    def touchees(c, x):
        return [i for i in c["imp"] if i["id"] in x["ids"]]

    def rang(cx):
        i = touchees(*cx)[0]
        return int(i["set"]), i["num"]

    def bouton(c):
        citees.append(c)
        return f'<button type="button" class="lien" data-i="{len(citees) - 1}">{e(c["nom"])}</button>'

    def ou(c, x):
        return " et ".join(f'n° {i["num"]}' for i in touchees(c, x)) + f', {e(base["sets"][touchees(c, x)[0]["set"]])}'

    def signalee(x):
        return " · texte imprimé signalé par la communauté" if x.get("preuve") == "signalement" else ""

    def fiche(c, x):
        avant, apres = marquer(x["imprime"], x["lire"])
        i = touchees(c, x)[0]
        return (f'<li><img loading="lazy" width="367" height="512" alt="" src="{e(base["images"] + i["mini"])}"><div><h3>{bouton(c)}</h3><p class="info">{ou(c, x)}</p>'
                f'<p class="change">{e(x["effet"])}</p><dl><dt>Imprimé</dt><dd>{avant}</dd><dt>À lire</dt><dd>{apres}</dd></dl>'
                f'<p class="info">{STATUTS[x["statut"]]}{signalee(x)}</p></div></li>')

    seules = sorted((cx for cx in fautes if "groupe" not in cx[1]), key=rang)
    rempart = sorted((cx for cx in fautes if "groupe" in cx[1]), key=rang)
    core, autres = [cx for cx in seules if cx[0]["core"]], [cx for cx in seules if not cx[0]["core"]]
    r = d["rempart"]
    avant, apres = marquer(r["imprime"], r["lire"])
    liste = "".join(f'<li>{bouton(c)} <span class="info">{ou(c, x)}{", jouable en Core" if c["core"] else ""}{signalee(x)}</span></li>' for c, x in rempart)
    return f"""<h1>Ta carte française dit autre chose</h1>
<p class="chapo">{len(fautes)} cartes françaises portent une erreur qui change le jeu. Voici ce qui est imprimé, et comment les jouer.</p>
<p class="actions"><a href="#core">En Core ({len(core)})</a><a href="#rempart">Rempart ({len(rempart)})</a><a href="#autres">Les autres ({len(autres)})</a><a href="#en-tournoi">En tournoi</a></p>
<h2 id="core">Jouables en Core</h2>
<ul class="mal-imprimees">{"".join(fiche(*cx) for cx in core)}</ul>
<h2 id="rempart">Rempart : la même erreur sur {len(rempart)} cartes</h2>
<p class="texte-libre">{e(r["effet"])}</p>
<dl class="texte-carte"><dt>Imprimé</dt><dd>{avant}</dd><dt>À lire</dt><dd>{apres}</dd></dl>
<ul class="texte">{liste}</ul>
<p class="actions"><a href="mot-rempart.html">Rempart en détail</a></p>
<h2 id="autres">Les autres cartes</h2>
<p class="texte-libre">Elles ne sont plus jouables en Core, mais elles servent en Infinity et entre amis.</p>
<ul class="mal-imprimees">{"".join(fiche(*cx) for cx in autres)}</ul>
<h2 id="en-tournoi">En tournoi</h2>
<ul class="texte"><li><strong>Errata officiel</strong> : la carte se joue avec le nouveau texte, même si la tienne porte l'ancien.</li>
<li><strong>Sans annonce officielle</strong> : c'est une erreur de traduction signalée, pas un errata. Montre la carte anglaise ou l'application officielle, et demande à l'arbitre avant la ronde : c'est lui qui tranche.</li>
<li><strong>Le visuel de nos fiches</strong> vient de Ravensburger. Il est souvent déjà corrigé, donc différent de ta carte.</li></ul>
<p class="note">Vérifié le {date_age(d["verifie"], 120)}, avec les <a href="{REGLES_FR}" target="_blank" rel="noopener">règles complètes</a> {d["regles"]} et les textes de <a href="https://lorcanajson.org/" target="_blank" rel="noopener">LorcanaJSON</a>. Point de départ : le relevé communautaire <a href="{d["source"]}" target="_blank" rel="noopener">lorcana-errata</a>, qui liste aussi les erreurs sans effet sur le jeu.</p>
{donnees_page(citees, base)}"""


def page_budget(base: dict, decks: list) -> str:
    """« Combien coûte un deck ? » : les listes de tournoi du site, chiffrées avec les prix de cartes.json (version la moins chère)."""
    citees, tries = [], sorted(decks, key=lambda d: d["prix"])

    def bouton(c):
        if c not in citees:
            citees.append(c)
        return f'<button type="button" class="lien" data-i="{citees.index(c)}">{e(c["nom"])}</button>'

    lignes = ""
    for d in tries:
        q, chere = max(((q, c) for q, c in d["liste"]), key=lambda x: x[0] * (x[1]["prix"] or 0))
        lignes += (f'<tr><th scope="row"><a href="{d["slug"]}.html">{e(d["titre"])}</a><span class="info bloc">{" / ".join(d["encres"])}</span></th><td>{euros(d["prix"])}</td>'
                   f'<td>{q} × {bouton(chere)}, {euros(q * (chere["prix"] or 0))}</td></tr>')
    partage = collections.defaultdict(set)
    for d in decks:
        for q, c in d["liste"]:
            if (c["prix"] or 0) >= 1:
                partage[c["cle"]].add(next(nom for nom, pages in DOSSIERS.items() if f'{d["slug"]}.html' in {f for f, _, _ in pages}))
    par_cle = {c["cle"]: c for c in base["cartes"]}
    utiles = sorted(((par_cle[k], v) for k, v in partage.items() if len(v) > 1), key=lambda x: (-len(x[1]), -x[0]["prix"]))[:12]
    communes = "".join(f'<li>{bouton(c)}, {euros(c["prix"])} pièce : {e(", ".join(sorted(v)))}.</li>' for c, v in utiles)
    moins, plus = tries[0], tries[-1]
    milieu = tries[len(tries) // 2]["prix"]
    sans = sum(d["sans_prix"] for d in decks)
    return f"""<h1>Combien coûte un deck Disney Lorcana ?</h1>
<p class="chapo">De {round(moins["prix"])} à {round(plus["prix"])} € pour les {len(decks)} listes de tournoi du site, carte par carte, au prix de Cardmarket du {date_fr(base["prix_du"])}.</p>
<h2 id="reponse">La réponse courte</h2>
<ul class="texte"><li>La moitié de ces listes coûte <strong>{euros(milieu)}</strong> ou moins.</li>
<li>La moins chère est <a href="{moins["slug"]}.html">{e(moins["titre"])}</a>, à {euros(moins["prix"])}. La plus chère, <a href="{plus["slug"]}.html">{e(plus["titre"])}</a>, monte à {euros(plus["prix"])}.</li>
<li>Le prix ne suit pas les résultats : compare avec la <a href="tier-list.html">tier list</a> avant d'acheter.</li></ul>
<h2 id="prix">Le prix de chaque deck</h2>
<div class="tableau"><table class="comparatif budget"><thead><tr><th scope="col">Deck</th><th scope="col">Prix</th><th scope="col">Ce qui pèse le plus</th></tr></thead><tbody>{lignes}</tbody></table></div>
<p class="note">Chaque carte est comptée dans sa version la moins chère, sans les frais de port, qui s'ajoutent pour chaque vendeur.{f" Cartes sans prix connu, comptées à 0 € : {sans}." if sans else ""} Les prix bougent chaque jour.</p>
<h2 id="acheter">Par quoi commencer</h2>
<p class="texte-libre">Ces cartes à 1 € ou plus servent dans plusieurs decks du site. Les acheter en premier te laisse changer de deck sans tout racheter.</p>
<ul class="texte">{communes}</ul>
<h2 id="economiser">Dépenser moins</h2>
<ul class="texte"><li><strong>Essaie avant d'acheter.</strong> Imprime des proxys pour tes parties entre amis, ou emprunte. En tournoi officiel, il faut les vraies cartes.</li>
<li><strong>Achète à l'unité.</strong> Un booster donne des cartes au hasard ; pour un deck précis, l'unité revient presque toujours moins cher.</li>
<li><strong>Groupe tes achats.</strong> Quelques vendeurs seulement : avec des cartes à 10 centimes, le port peut coûter plus que les cartes.</li>
<li><strong>Prends la version simple.</strong> Brillante ou illustrée autrement, la carte se joue pareil.</li>
<li><strong>Regarde ce que tu as déjà.</strong> <a href="collection.html">Ma collection</a> et le <a href="testeur.html">testeur de deck</a> t'aident à chiffrer ce qu'il te manque.</li></ul>
<p class="actions"><a href="deck-demarrage.html">Débuter avec un deck de démarrage</a><a href="decks.html">Toutes les listes</a><a href="tresors.html">Les cartes les plus chères</a><a href="quel-deck.html">Quel deck jouer ?</a></p>
{donnees_page(citees, base)}"""


def page_demarrage(base: dict) -> str:
    """Decks de démarrage : texte dans assets/demarrage-corps.html, listes, échanges et prix en boutique dans assets/demarrage.json.
    Quantités, légalité et prix des cartes sont calculés ici : une liste fausse arrête la génération."""
    doc = json.loads((ASSETS / "demarrage.json").read_text(encoding="utf-8"))
    par_cle = {c["cle"]: c for c in base["cartes"]}
    noms = {c["code"]: c["nom"] for c in base["chapitres"]}
    lire = lambda x, ou: par_cle.get(cle(x["en"])) or sys.exit(f"demarrage.json, {ou} : carte inconnue : {x['en']}")
    lien = lambda c: f'{{{c["en"]}}}'
    texte = (ASSETS / "demarrage-corps.html").read_text(encoding="utf-8")
    valeur = 0
    for d in doc["decks"]:
        ou = d["titre"]
        liste = [(x["qte"], lire(x, ou)) for x in d["cartes"]]
        plus, moins = ([(x["qte"], lire(x, ou), x.get("pourquoi", "")) for x in d[k]] for k in ("ajouter", "retirer"))
        apres = collections.Counter({c["cle"]: q for q, c in liste})
        for q, c, _ in plus:
            apres[c["cle"]] += q
        for q, c, _ in moins:
            apres[c["cle"]] -= q
        if (sum(q for q, _ in liste), sum(q for q, _, _ in plus), sum(q for q, _, _ in moins), sum(apres.values())) != (60, 10, 10, 60):
            sys.exit(f"demarrage.json, {ou} : il faut 60 cartes, 10 ajouts et 10 retraits")
        for k, q in apres.items():
            c = par_cle[k]
            if not 0 <= q <= c["max"] or not c["core"] or not set(c["encres"]) <= set(d["encres"]):
                sys.exit(f"demarrage.json, {ou} : {c['nom']} : {q} exemplaires, Core {c['core']}, encres {c['encres']}")
        prix = sum(q * (c["prix"] or 0) for q, c in liste)
        valeur += prix
        chiffres = (f'<p>{pastilles(d["encres"])} <span class="etiquette">Core</span></p>\n<div class="resume"><dl class="chiffres"><div><dt>Cartes</dt><dd>60</dd></div>'
                    f'<div><dt>Encrables</dt><dd>{sum(q for q, c in liste if c["encrable"])}</dd></div><div><dt>À l\'unité</dt><dd>{euros(prix)}</dd></div></dl>\n{courbe({"liste": liste})}</div>')
        blocs = ""
        ordre = sorted(liste, key=lambda x: (x[1]["cout"], x[1]["nom"]))
        for nom, pluriel in [("Personnage", "Personnages"), ("Action", "Actions"), ("Chanson", "Chansons"), ("Objet", "Objets"), ("Lieu", "Lieux")]:
            membres = [x for x in ordre if famille(x[1]) == nom]
            if membres:
                lignes = "".join(f'<li><span>{q}</span> {lien(c)} <span class="info">{c["cout"]}{", brillante" if c["en"] in d["brillantes"] else ""}</span></li>' for q, c in membres)
                blocs += f'<h4>{pluriel if sum(q for q, _ in membres) > 1 else nom} <span class="compte">{sum(q for q, _ in membres)}</span></h4>\n<ul class="decompte">{lignes}</ul>\n'
        copie = lambda l, paires: e("\n".join(f"{q} {c[l]}" for q, c in paires))
        modifie = [(q, par_cle[k]) for k, q in apres.items() if q]
        bouton = lambda libelle, contenu, second="": f'<button type="button" class="copier{second}" data-texte="{contenu}" hidden>{libelle}</button>'
        bloc_liste = (f'<h3 id="liste-{d["id"]}">La liste complète de {e(d["titre"])}</h3>\n<p class="note">Le chiffre après chaque nom est son coût en encre. Touche un nom pour voir la carte.</p>\n{blocs}'
                      f'<p class="actions">{bouton("Copier la liste (français)", copie("nom", ordre))}{bouton("Copier la liste (anglais)", copie("en", ordre), " second")}</p>')
        achat = sum(q * (c["prix"] or 0) for q, c, _ in plus)
        rangs = "".join(f'<tr><th scope="row"><span class="qte-carte"><span>{q} ×</span> {lien(c)}</span></th><td>{euros(q * (c["prix"] or 0))}</td><td>{e(p)}</td></tr>' for q, c, p in plus)
        echange = (f'<h3 id="dix-{d["id"]}">Les dix cartes à ajouter</h3>\n<p class="texte-libre">Environ <strong>{euros(achat)}</strong> les dix, sans le port, qui coûtera sans doute plus que les cartes : regarde d\'abord les classeurs de ta boutique.</p>\n'
                   f'<div class="tableau"><table class="comparatif gauche echange"><thead><tr><th scope="col">Ajoute</th><th scope="col">Prix</th><th scope="col">Pourquoi</th></tr></thead><tbody>{rangs}</tbody></table></div>\n'
                   f'<h4>À retirer</h4>\n<p class="texte-libre">Les cartes les plus lentes, et celles qui ont besoin d\'une autre pour servir.</p>\n<ul class="decompte">{"".join(f"<li><span>{q}</span> {lien(c)}</li>" for q, c, _ in moins)}</ul>\n'
                   f'<p class="actions">{bouton("Copier le deck modifié (français)", copie("nom", modifie))}{bouton("Copier le deck modifié (anglais)", copie("en", modifie), " second")}</p>')
        for nom, bloc in (("chiffres", chiffres), ("liste", bloc_liste), ("echange", echange)):
            texte = texte.replace(f'<!--{nom}:{d["id"]}-->', bloc)
    bas, haut = doc["boutique"]
    texte = texte.replace("<!--releve-->", f'<p class="note maj">Page relue le <strong>{date_age(doc["releve"], 60)}</strong>. Prix des cartes : Cardmarket, {date_age(base["prix_du"], 10)}.</p>')
    texte = texte.replace("<!--prix-->", f'<p class="texte-libre"><strong>Le prix :</strong> de {euros(bas)} à {euros(haut)} dans deux boutiques françaises en ligne, le {date_fr(doc["releve"])}. Les 120 cartes achetées à l\'unité, dans leur version la moins chère, '
                          f'reviendraient à {euros(valeur)} environ, sans les frais de port. Tu paies donc surtout le confort : tout est là, prêt à jouer.</p>')
    rangs = ""
    for x in doc["anciens"]:
        hors = [d["hors_core"] for d in x["decks"]]
        etat = "Autorisés" if not any(hors) else "Interdits"
        detail = "" if not any(hors) else " : aucune carte autorisée" if min(hors) == 60 else f" : {min(hors)} à {max(hors)} cartes interdites sur 60"
        decks = "<br>".join(f'{e(d["titre"])} <span class="info">{e("/".join(i for i in ENCRES if i in d["encres"]))}</span>' for d in x["decks"])
        rangs += f'<tr><th scope="row">Chapitre {x["chapitre"]}<span class="info bloc">{e(noms[x["chapitre"]])}</span></th><td>{decks}</td><td><strong>{etat}</strong>{detail}</td></tr>'
    texte = texte.replace("<!--anciens-->", f'<div class="tableau"><table class="comparatif gauche anciens"><thead><tr><th scope="col">Chapitre</th><th scope="col">Decks</th><th scope="col">En tournoi Core</th></tr></thead><tbody>{rangs}</tbody></table></div>\n'
                          f'<p class="note">Légalité relevée le {date_fr(doc["releve"])}. Les chapitres 11 et 13 n\'ont pas de deck de démarrage dans notre source de cartes.</p>')
    if reste := re.search(r"<!--(?!proposer)[a-z]+(:[a-z]+)?-->", texte):
        sys.exit(f"demarrage-corps.html : repère inconnu : {reste[0]}")
    corps, citees = rendre(base, "demarrage-corps.html", texte)
    return f"{corps}\n<!--proposer:Une erreur sur cette page, ou une question de débutant ?-->\n{donnees_page(citees, base)}"


def page_deplacee(vers: str, titre: str) -> str:
    """Ancienne adresse d'une page fondue dans une autre : GitHub Pages ne sait pas rediriger, la page s'en charge."""
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title><meta name="robots" content="noindex"><link rel="canonical" href="{ADRESSE}{vers.partition("#")[0]}">
<meta http-equiv="refresh" content="0; url={vers}"></head>
<body><p>Cette page a changé d'adresse : <a href="{vers}">{e(titre)}</a>.</p></body></html>
"""


def page_quiz(mots: list) -> str:
    """Quiz des mots-clés (assets/quiz.js) : une définition, quatre noms, dix questions."""
    donnees = [{"nom": m["nom"], "en": m["en"], "definition": m["definition"], "detail": m.get("detail", ""), "ancre": cle(m["nom"])} for m in mots]
    return f"""<h1>Le défi des Illumineurs</h1>
<p class="chapo">Dix définitions, quatre réponses à chaque fois : reconnais-tu les mots-clés de Disney Lorcana ?</p>
<div class="quiz" id="quiz">
<p class="progression"><span id="numero">Question 1 sur 10</span> · <span id="score">0 bonne réponse</span></p>
<blockquote id="definition" class="definition"></blockquote>
<div id="choix" class="choix" role="group" aria-label="Réponses possibles"></div>
<p id="retour" class="message" role="status" aria-live="polite"></p>
<p id="detail" class="note"></p>
<p class="actions"><button type="button" id="suivante" hidden>Question suivante</button></p>
</div>
<h2 id="reviser">Pourquoi apprendre les mots-clés</h2>
<p class="texte-libre">Un mot-clé résume une règle entière en un mot, comme Insaisissable ou Hors d'atteinte. En partie, tout le monde ne relit pas le texte complet : reconnaître le mot tout de suite évite une aventure ou un défi impossible.</p>
<p class="texte-libre">Le quiz tire dix définitions au hasard parmi les {len(mots)} mots-clés du jeu. Après chaque réponse, il affiche la bonne et son détail. Si un mot te résiste, lis sa fiche dans les <a href="regles.html">règles et mots-clés</a>, puis vois-le à l'œuvre dans les <a href="puzzles.html">puzzles</a>.</p>
<p class="note">Toutes les définitions sont sur la page <a href="regles.html">des règles</a>. Ton meilleur score reste dans ce navigateur.</p>
<script type="application/json" id="mots">{json_page(donnees)}</script>
<noscript><p>Le quiz a besoin de JavaScript.</p></noscript>"""


def page_tresors(base: dict) -> str:
    """Les cartes les plus chères chez Cardmarket : pour les collectionneurs (meilleure version) et pour les joueurs (version la moins chère)."""
    citees = []
    connu = lambda x: x if x else None   # un prix à 0 veut dire « inconnu »

    def nom_version(i):
        return f'Promo {i["num"]}/{i["promo"]}{" (image de la version normale)" if i.get("sansVisuel") else ""}' if i.get("promo") else f'{base["sets"].get(i["set"], i["set"])}, {i["rarete"]}'

    def cote(i):
        """Les deux chiffres derrière le prix d'une brillante : offre la moins chère et moyenne des ventes sur 30 jours."""
        offre, vendue = i.get("cote") or (None, None)
        morceaux = [f"dès {euros(offre)}" if offre else "", f"vendue environ {euros(vendue)}" if vendue else ""]
        return f'<span class="info">{", ".join(m for m in morceaux if m)}</span>' if any(morceaux) else ""

    def grille(lignes, legende):
        html = ""
        for rang, (c, i, prix) in enumerate(lignes, 1):
            citees.append(c)
            n, v = len(citees) - 1, c["imp"].index(i)
            html += (f'<li><button type="button" class="vignette" data-i="{n}" data-v="{v}" aria-label="{e(c["nom"])}, {e(nom_version(i))}">'
                     f'<img src="{e(base["images"] + i["mini"])}" alt="" width="367" height="512" loading="lazy"></button>'
                     f'<span class="rang">{rang}</span><strong>{e(c["nom"])}</strong><span class="info">{e(nom_version(i))}</span>'
                     f'<span class="prix">{euros(prix)}{legende(i)}</span>{cote(i)}</li>')
        return f'<ol class="tresors">{html}</ol>'

    # 1. Collection : la version la plus chère de chaque carte (brillante ou non)
    collec = []
    for c in base["cartes"]:
        vals = [(max(connu(i["prix"]) or 0, connu(i.get("foil")) or 0), i) for i in c["imp"] if i.get("mini")]
        vals = [x for x in vals if x[0]]
        if vals:
            prix, i = max(vals, key=lambda x: x[0])
            collec.append((c, i, prix))
    collec.sort(key=lambda x: -x[2])
    brillant = lambda i: " en brillant" if connu(i.get("foil")) and (connu(i["prix"]) or 0) < i["foil"] else ""

    # 2. Jeu : cartes légales en Core, au prix de leur version la moins chère
    jeu = []
    for c in base["cartes"]:
        if not c["core"] or (c.get("ban") or {}).get("Core"):
            continue
        vals = [(connu(i["prix"]), i) for i in c["imp"] if connu(i["prix"]) and i.get("mini")]
        if vals:
            prix, i = min(vals, key=lambda x: x[0])
            jeu.append((c, i, prix))
    jeu.sort(key=lambda x: -x[2])

    return f"""<h1>Les trésors du royaume</h1>
<p class="chapo">Les cartes les plus recherchées, au prix de Cardmarket. De quoi rêver… ou prévoir son budget.</p>
<p class="info">Prix du {date_age(base["prix_du"], 10)}, chez Cardmarket, toutes langues et tous états confondus. Touche une carte pour voir toutes ses versions.</p>
<h2>Pour les collectionneurs</h2>
<p class="texte-libre">La version la plus chère de chaque carte, souvent une Enchantée ou une Iconique. Pour une brillante, le prix est le plus bas entre l'offre la moins chère (« dès ») et la moyenne des ventes sur 30 jours (« vendue environ »).</p>
{grille(collec[:24], brillant)}
<h2>Pour les joueurs : le prix d'entrée en Core</h2>
<p class="texte-libre">Les cartes légales en Core les plus chères, même dans leur version la moins chère : celles qui pèsent sur <a href="budget.html">le prix d'un deck</a>.</p>
{grille(jeu[:16], lambda i: "")}
<p class="note">Un prix inconnu chez Cardmarket est ignoré, comme une brillante proposée à la vente mais jamais vendue. Les promos d'événement se vendent rarement : leur prix repose sur peu de ventes. Les prix bougent vite à la sortie d'un chapitre.</p>
{donnees_page(citees, base)}"""


def page_jeu(version: str) -> str:
    """La carte mystère : retrouver une carte dont on ne voit d'abord qu'un peu d'illustration (assets/jeu.js)."""
    return f"""<h1>La carte mystère</h1>
<p class="chapo">Une carte s'est perdue dans l'encre. Chaque indice éclaircit l'image : trouve son nom avec le moins d'indices possible.</p>
<div class="jeu" id="jeu" data-source="cartes.json?v={version}">
<div class="mystere"><div class="cadre" id="cadre"><img id="image" alt="Illustration de la carte mystère, encore floue" width="367" height="512"></div></div>
<div class="partie">
<p class="mode" role="group" aria-label="Partie"><button type="button" id="du-jour" class="second" aria-pressed="true">Carte du jour</button><button type="button" id="libre" class="second" aria-pressed="false">Partie libre</button></p>
<label class="case"><input type="checkbox" id="toutes"> Toutes les cartes (sinon : personnages légaux en Core)</label>
<form id="deviner" autocomplete="off"><label for="reponse">Ta réponse</label>
<div><input id="reponse" list="noms" placeholder="Nom de la carte, en français" required><button>Valider</button></div></form>
<datalist id="noms"></datalist>
<p class="actions"><button type="button" id="indice" class="second">Un indice</button><button type="button" id="abandon" class="second">Révéler</button><button type="button" id="encore" hidden>Nouvelle carte</button><button type="button" id="partager" class="second" hidden>Partager mon résultat</button></p>
<p id="message" class="message" role="status" aria-live="polite">Chargement des cartes…</p>
<ol id="indices" class="indices"></ol>
<p id="bilan" class="note"></p>
</div></div>
<h2 id="comment-jouer">Comment jouer</h2>
<p class="texte-libre">La carte du jour est la même pour tout le monde et change chaque jour. Tu as six indices au plus : chacun rend l'illustration plus nette et ajoute une information. Moins tu en demandes, plus ton score est haut, et ta série grandit chaque jour où tu trouves.</p>
<p class="texte-libre">En partie libre, tu joues autant de cartes que tu veux. Par défaut, le jeu choisit un personnage légal en Core ; coche « Toutes les cartes » pour un défi plus dur. Tu veux revoir les cartes avant de jouer ? Passe par la <a href="cartes.html">recherche de cartes</a>.</p>
<noscript><p>Le jeu a besoin de JavaScript.</p></noscript>"""


def page_perdue() -> str:
    """404.html : GitHub Pages la sert pour toute adresse inconnue."""
    return """<h1>Emportée par l'encre</h1>
<p class="chapo">Cette page a disparu dans l'inondation, comme les éclats de Lore du deuxième chapitre.</p>
<div class="perdue"><p class="texte-libre">L'adresse est peut-être mal tapée, ou la page a changé de nom. Les Illumineurs ont retrouvé ces chemins :</p>
<ul class="liens texte"><li><a href="index.html">L'accueil</a></li><li><a href="cartes.html">Chercher une carte</a></li>
<li><a href="decks.html">Les decks</a></li><li><a href="chroniques.html">L'histoire de Lorcana</a></li><li><a href="jeu.html">La carte mystère</a></li></ul></div>"""


def page_compteur() -> str:
    etoile = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0c1 8 4 11 12 12-8 1-11 4-12 12-1-8-4-11-12-12 8-1 11-4 12-12Z"/></svg>'

    def joueur(i, nom):
        return f"""<section class="joueur" id="joueur{i}" aria-label="{nom}"><div class="niveau"></div><h2>{nom}</h2>
<button type="button" data-pas="-1" aria-label="Retirer 1 Lore, {nom}"><span>−</span></button><output aria-label="Lore, {nom}">0</output><button type="button" data-pas="1" aria-label="Ajouter 1 Lore, {nom}"><span>+</span></button>
<span class="ecart" aria-hidden="true"></span><p class="parties" role="img">{etoile * 2}</p><button type="button" class="compter" hidden>Compter la victoire</button></section>"""

    def encres(i, nom):
        choix = "".join(f'<label class="{classe(x)}"><input type="checkbox" name="encre{i}" value="{classe(x)}"><span>{x}</span></label>' for x in ENCRES)
        return (f'<div class="reglage-joueur" data-joueur="{i}"><div class="champ"><label for="nom{i}">{nom}</label><input id="nom{i}" maxlength="14" autocomplete="off" placeholder="Nom"></div>'
                f'<fieldset class="nuancier"><legend>Encres (2 au plus, 3 à plusieurs)</legend>{choix}</fieldset></div>')
    return f"""<h1>Compteur de partie</h1>
<div id="table">
{joueur(1, "Adversaire")}
<div class="minuteur"><span id="temps" role="timer">50:00</span><button type="button" id="marche">Démarrer</button><button type="button" id="tour" hidden>Tour suivant</button><button type="button" id="annuler"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/></svg><span>Annuler <small></small></span></button><button type="button" id="voir-feuille"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1L3.5 8.3"/><path d="M3.5 3.8v4.5H8"/><path d="M12 7.5V12l3 2"/></svg>Historique</button><button type="button" id="plein">Plein écran</button><p id="consigne" role="status"></p></div>
{joueur(0, "Toi")}
{joueur(2, "Joueur 3")}
{joueur(3, "Joueur 4")}
</div>
<noscript><p>Le compteur a besoin de JavaScript.</p></noscript>
<section id="feuille" aria-labelledby="titre-feuille"><h2 id="titre-feuille">Feuille de score</h2>
<p class="info">Comme sur papier : chaque ligne est ce qui a été ajouté ou retiré, puis le nouveau total. Les touches d'un même joueur à moins de 4 secondes d'écart comptent ensemble.</p>
<p id="feuille-vide">Rien pour l'instant : la feuille se remplit à chaque « + » ou « − ».</p>
<div id="feuille-partie"></div><div id="feuille-finies"></div></section>
<div id="reglages">
<p class="actions"><button type="button" id="sort">Tirer le premier joueur au sort</button><button type="button" class="second" id="partie">Remettre le Lore à 0</button><button type="button" class="second" id="ronde">Nouvelle ronde</button></p>
<div class="champ"><label for="joueurs">Nombre de joueurs</label><select id="joueurs"><option>2</option><option>3</option><option>4</option></select></div>
{"".join(encres(i, n) for i, n in enumerate(("Toi", "Adversaire", "Joueur 3", "Joueur 4")))}
<div class="champ"><label for="minutes">Durée de la ronde</label><select id="minutes">{"".join(f'<option value="{n}">{n} minutes</option>' for n in (30, 40, 50, 60, 70))}</select></div>
<div class="champ"><label for="but">Lore pour gagner</label><select id="but"><option>20</option><option>25</option></select></div>
<p class="info champ">Jouer en <a href="coconut.html">format Coconut</a> : 3 ou 4 joueurs, 25 Lore.</p>
<div class="champ cases"><label><input type="checkbox" id="retour"> Retourner les joueurs d'en face</label></div>
</div>
<dialog id="confirmer" class="confirmer" aria-labelledby="titre-confirmer"><form method="dialog">
<h2 id="titre-confirmer">Commencer une nouvelle ronde ?</h2>
<p>Les scores, les parties gagnées, la feuille et le minuteur repartent de zéro. La ronde finie est gardée dans « Dernières rondes ». Les noms, les encres et les réglages restent.</p>
<p class="actions"><button value="oui">Nouvelle ronde</button><button value="non" class="second" autofocus>Garder la ronde en cours</button></p></form></dialog>
<section id="rondes" aria-labelledby="titre-rondes"><h2 id="titre-rondes">Dernières rondes</h2>
<p class="info">Les 10 dernières, avec la feuille de chaque partie. Une ronde s'ajoute ici quand tu touches « Nouvelle ronde ». Ton <a href="carnet.html">carnet de parties</a> peut ensuite la reprendre.</p>
<p id="rondes-vide">Aucune ronde gardée pour l'instant.</p>
<ul class="rondes" id="rondes-liste"></ul>
<p class="actions"><button type="button" class="second" id="rondes-effacer" hidden>Effacer l'historique</button></p></section>
<dialog id="confirmer-effacer" class="confirmer" aria-labelledby="titre-effacer"><form method="dialog">
<h2 id="titre-effacer">Effacer les dernières rondes ?</h2>
<p>Elles seront supprimées de ce navigateur, sans retour possible. La ronde en cours ne change pas.</p>
<p class="actions"><button value="oui">Effacer</button><button value="non" class="second" autofocus>Garder</button></p></form></dialog>
<dialog id="feuille-jeu" class="confirmer" aria-labelledby="titre-feuille-jeu"><form method="dialog"><h2 id="titre-feuille-jeu">Historique des scores</h2><button autofocus>Fermer</button></form>
<div id="feuille-jeu-corps"></div></dialog>
<p class="note">Touche le côté « + » d'un camp pour ajouter un Lore, le côté « − » pour en retirer. Les scores restent dans ton navigateur, même si tu fermes la page. Le minuteur ne sonne pas.</p>"""


def page_testeur(decks: list, version: str) -> str:
    exemples = "".join(f'<option value="{e(chr(10).join(f"{q} " + c["nom"] for q, c in d["liste"]))}">{e(d["titre"])}</option>' for d in decks)
    return f"""<h1>Testeur de deck Disney Lorcana</h1>
<p class="chapo">Colle une liste, en français ou en anglais. Le résultat se met à jour tout seul.</p>
<div class="atelier"><form id="testeur" data-source="cartes.json?v={version}">
<label for="liste">Ta liste, une carte par ligne</label>
<p class="info">Ou <a href="cartes.html?deck=1&amp;core=1">ajoute tes cartes depuis la recherche</a>, une par une.</p>
<textarea id="liste" rows="16" spellcheck="false" autocomplete="off" placeholder="4 Olaf - Snowman of Action&#10;4 Tod - Clever Fox"></textarea>
<div class="champ"><label for="exemple">Ou essaie un deck du site</label><select id="exemple" autocomplete="off"><option value="">Choisir un deck…</option>{exemples}</select></div>
<p class="actions"><button type="button" class="second" id="vider">Vider</button></p></form>
<div id="bilan"><p id="etat" role="status">Chargement des cartes…</p></div></div>
<div id="suite" hidden></div>
<noscript><p>Le testeur a besoin de JavaScript.</p></noscript>
<h2 id="regles-deck">Ce qu'un deck Disney Lorcana doit respecter</h2>
<ul class="texte"><li><strong>60 cartes au moins.</strong> Il n'y a pas de maximum, mais chaque carte en plus rend les meilleures plus rares.</li>
<li><strong>Une ou deux encres.</strong> Une carte à deux encres compte pour les deux.</li>
<li><strong>Quatre exemplaires au plus</strong> d'une carte de même nom complet, sauf si son texte dit autre chose.</li>
<li><strong>Des cartes légales</strong> dans le format joué : en tournoi, c'est le plus souvent le Core.</li></ul>
<p class="texte-libre">Le testeur vérifie ces points, puis montre la courbe d'encre, le prix et les chances de pioche. Pour choisir les cartes, lis la leçon <a href="ecole-construire.html">sur la construction</a> ou pars d'une <a href="decks.html">liste de tournoi</a>.</p>
<p class="note">Ta liste reste dans ton navigateur. Les prix prennent la version la moins chère de chaque carte, hors frais de port.</p>"""


def page_collection(base: dict, version: str) -> str:
    options = "".join(f'<option value="{e(k)}">{e(k)}. {e(n)}</option>' for k, n in ordre_sets(base))
    presents = {i["promo"] for c in base["cartes"] for i in c["imp"] if "promo" in i}
    if presents != set(PROMOS):
        raise SystemExit(f"séries promo à nommer dans PROMOS : {presents ^ set(PROMOS)}")
    promos = "".join(f'<option value="{k}">{k}. {e(n)}</option>' for k, n in PROMOS.items())
    options = f'<optgroup label="Chapitres">{options}</optgroup><optgroup label="Promos">{promos}</optgroup><option value="">Tout ensemble</option>'
    total = f'{sum(len(c["imp"]) for c in base["cartes"]):,}'.replace(",", "\u202f")  # écrit d'avance : rempli par le script, le résumé poussait le formulaire
    return f"""<h1>Ma collection</h1>
<p class="chapo">Compte tes cartes, marque celles que tu cherches, et vois ce que vaut ton classeur.</p>
<dl id="resume" class="chiffres ligne"><div><dt>Exemplaires</dt><dd>0</dd></div><div><dt>Versions différentes</dt><dd>0 sur {total}</dd></div><div><dt>Valeur Cardmarket</dt><dd>0,00 €</dd></div></dl>
<div class="vues" role="group" aria-label="Présentation"><button type="button" data-vue="grille" aria-pressed="true">Grille</button><button type="button" data-vue="classeur" aria-pressed="false">Classeur</button></div>
<form id="classeur" data-source="cartes.json?v={version}">
<div class="champ"><label for="set">Chapitre</label><select id="set">{options}</select></div>
<div class="champ" data-grille><label for="voir">Afficher</label><select id="voir"><option value="">Toutes</option><option value="oui">Celles que j'ai</option><option value="non">Celles qui me manquent</option><option value="cherche">Celles que je cherche</option></select></div>
<div class="champ" data-grille><label for="tri">Trier par</label><select id="tri"><option value="numero">Numéro (chapitre puis n°)</option><option value="nom">Nom</option><option value="prix">Prix, du plus cher</option><option value="quantite">Quantité possédée</option></select></div>
<div class="champ"><label for="q">Nom ou numéro</label><input type="search" id="q" autocomplete="off"></div>
</form>
<p class="bilan"><span id="compte" role="status">Chargement des cartes…</span></p>
<ul class="grille" id="cartes"></ul>
<p class="centre"><button type="button" id="plus" hidden>Afficher plus de cartes</button></p>
<section id="livre" aria-label="Classeur" hidden>
<div class="tourner"><button type="button" class="second" id="avant" aria-label="Pages précédentes">←</button><label><span id="ou">Page</span> <select id="choix-page"></select></label><button type="button" class="second" id="apres" aria-label="Pages suivantes">→</button><button type="button" id="trou">Prochain trou</button></div>
<div class="pages" id="pages"></div>
</section>
<h2>Avancement par chapitre</h2>
<div id="chapitres"></div>
<h2 id="echange">Échanger mes cartes</h2>
<p class="texte-libre">Tes doubles et les cartes marquées d'un cœur, prêts à coller dans Discord.</p>
<form id="troc">
<div class="champ"><label for="garder">Je garde de chaque version</label><select id="garder"><option value="4">4 exemplaires, pour jouer</option><option value="3">3 exemplaires</option><option value="2">2 exemplaires</option><option value="1">1 exemplaire, pour collectionner</option></select></div>
<div class="champ"><label for="mini">Mes doubles à partir de</label><select id="mini"><option value="0">Tous les prix</option><option value="0.5">0,50 €</option><option value="1">1 €</option><option value="5">5 €</option></select></div>
<div class="champ cases"><label><input type="checkbox" id="prix" checked> Écrire les prix</label></div>
</form>
<p id="bilan-troc" role="status"></p>
<div id="messages"></div>
<h2>Sauvegarder ou importer</h2>
<p class="texte-libre">Ta collection est enregistrée dans ce navigateur, sur cet appareil. Si tu effaces ses données, elle disparaît : télécharge une copie de temps en temps.</p>
<p class="actions"><button type="button" class="second" id="copier" hidden>Copier ma liste de souhaits</button><button type="button" id="exporter">Télécharger ma collection</button><label class="fichier"><input type="file" id="importer" accept=".csv,text/csv"><span>Importer un fichier CSV</span></label></p>
<p id="retour-import" role="status"></p>
<p class="note">Le fichier a besoin de trois colonnes : le chapitre (« set »), le numéro (« number » ou « card number ») et la quantité (« quantity », ou « normal » et « foil »). Les brillantes sont additionnées aux normales.</p>
<noscript><p>La collection a besoin de JavaScript.</p></noscript>"""


def ordre_sets(base: dict) -> list:
    return sorted(base["sets"].items(), key=lambda x: (x[0].startswith("Q"), -int(x[0].lstrip("Q"))))


def page_chapitre(base: dict, chapitre: dict, chro: dict, decks: list) -> tuple:
    """Toutes les cartes d'un chapitre, écrites dans la page (lisible par un moteur de recherche et sans JavaScript). Renvoie (HTML, description)."""
    code, nom = chapitre["code"], chapitre["nom"]
    cartes = []
    for c in base["cartes"]:
        siennes = [i for i in c["imp"] if i["set"] == code and i["rarete"] not in ("Enchantée", "Iconique", "Épique", "Spécial") and i["num"]]
        if siennes:
            cartes.append((min(siennes, key=lambda i: i["num"]), c))
    cartes.sort(key=lambda x: x[0]["num"])
    rares = sorted(((i, c) for c in base["cartes"] for i in c["imp"] if i["set"] == code and (i["prix"] or i["foil"])), key=lambda x: -(x[0]["prix"] or x[0]["foil"]))
    citees, compte_ = [], {}
    def bouton(c, texte=None):
        if c not in citees:
            citees.append(c)
        return f'<button type="button" class="lien" data-i="{citees.index(c)}">{e(texte or c["nom"])}</button>'
    for d in decks:
        for q, c in d["liste"]:
            compte_.setdefault(c["cle"], set()).add(d["slug"])
    jouees_ = sorted((x for x in cartes if x[1]["cle"] in compte_), key=lambda x: -len(compte_[x[1]["cle"]]))[:8]
    groupes, menu = "", ""
    for x in ENCRES + ["Deux encres"]:
        siens = [(i, c) for i, c in cartes if (len(c["encres"]) > 1 if x == "Deux encres" else c["encres"] == [x])]
        if not siens:
            continue
        ancre = classe(x) if x in ENCRES else "deux-encres"
        menu += f'<a href="#{ancre}">{e(x)}</a>'
        lignes = "".join(f'<tr><td>{i["num"]}</td><th scope="row">{bouton(c)}{"<br>" + pastilles(c["encres"]) if x == "Deux encres" else ""}</th><td>{c["cout"]}</td><td>{e(c["type"] if "Chanson" not in c["sous"] else "Chanson")}</td>'
                         f'<td>{e(i["rarete"])}</td><td>{euros(i["prix"] or i["foil"]) if i["prix"] or i["foil"] else "–"}</td></tr>' for i, c in siens)
        groupes += (f'<h2 id="{ancre}">{pastilles([x]) + f" <span class=info>{len(siens)} cartes</span>" if x in ENCRES else f"{x} <span class=info>{len(siens)} cartes</span>"}</h2>\n<div class="tableau"><table class="comparatif gauche liste-chapitre">'
                    f'<thead><tr><th scope="col">N°</th><th scope="col">Carte</th><th scope="col">Coût</th><th scope="col">Type</th><th scope="col">Rareté</th><th scope="col">Prix</th></tr></thead><tbody>{lignes}</tbody></table></div>\n')
    x = chro["chapitres"][code]
    legal = "Ses cartes sont légales en Core." if sum(c["core"] for _, c in cartes) > len(cartes) / 2 else "Ce chapitre est sorti du format Core : ses cartes se jouent en Infinity, sauf celles rééditées depuis."
    haut = "".join(f"<li>{bouton(c)} : dans {len(compte_[c['cle']])} liste{'s' * (len(compte_[c['cle']]) > 1)}</li>" for _, c in jouees_)
    cheres = "".join(f"<li>{bouton(c)}, {e(i['rarete'].lower().replace('spécial', 'promo'))} : {euros(i['prix'] or i['foil'])}</li>" for i, c in rares[:8])
    autour = "".join(f'<a href="chapitre-{y["code"]}.html"{" aria-current=page" if y is chapitre else ""}>{y["code"]}. {e(y["nom"])}</a>' for y in base["chapitres"] if y["sortie"] <= base["fait_le"])
    corps = f"""<h1>{e(nom)} : toutes les cartes du chapitre {code}</h1>
<p class="chapo">{len(cartes)} cartes, sorties le {date_fr(chapitre["sortie"])}. {legal}</p>
<p class="texte-libre">{e(x["resume"])} <a href="chroniques.html">Toute l'histoire du royaume</a>.</p>
<p class="actions">{menu}<a href="cartes.html?set={code}">Voir les images</a></p>
<div class="duo">{f'<section><h2>Les plus jouées</h2><p>Dans les {len(decks)} listes de tournoi du site.</p><ol class="texte">{haut}</ol></section>' if haut else ""}{f'<section><h2>Les plus chères</h2><p>Toutes versions comprises, chez Cardmarket le {date_fr(base["prix_du"])}.</p><ol class="texte">{cheres}</ol></section>' if cheres else ""}</div>
{groupes}<h2>Les autres chapitres</h2>
<nav class="autres-chapitres" aria-label="Chapitres">{autour}</nav>
{donnees_page(citees, base)}"""
    return corps, f"Les {len(cartes)} cartes du chapitre {code} de Disney Lorcana, {nom}, en français : coût, encre, rareté et prix, avec les plus jouées et les plus chères."


def page_cartes(base: dict, version: str, mots: list) -> str:
    cles = "".join(f'<option>{e(m["nom"])}</option>' for m in mots)
    encres = "".join(f'<label class="puce"><input type="checkbox" name="encre" value="{x}"><span class="encre {classe(x)}">{x}</span></label>' for x in ENCRES)
    sets = "".join(f'<option value="{e(k)}">{e(k)}. {e(n)}</option>' for k, n in ordre_sets(base))
    types = "".join(f"<option>{t}</option>" for t in ["Personnage", "Action", "Chanson", "Objet", "Lieu"])
    couts = "".join(f"<option>{n}</option>" for n in range(0, 11))
    noms = ["Commune", "Inhabituelle", "Rare", "Très Rare", "Légendaire", "Épique", "Enchantée", "Iconique", "Spécial"]
    if inconnues := {i["rarete"] for c in base["cartes"] for i in c["imp"]} - set(noms):
        raise SystemExit(f"rareté à ajouter ici et dans RANGS (assets/cartes.js) : {inconnues}")
    raretes = "".join(f'<option value="{n}">{"Promo" if n == "Spécial" else n}</option>' for n in noms)
    # Les premières cartes déjà dans la page : l'écran se remplit avant l'arrivée de cartes.json, puis cartes.js les remplace par les mêmes
    premieres = "".join(f'<li><button type="button" class="carte"><span class="visuel"><img{" fetchpriority=high" if n < 2 else ""} width="367" height="512" alt="" src="{e(base["images"] + c["imp"][0]["mini"])}"></span>'
                        f'<span class="nom">{e(c["nom"])}</span><span class="info">Coût {c["cout"]}, {euros(c["prix"])}</span></button></li>' for n, c in enumerate(base["cartes"][:6]))
    return f"""<h1>Cartes Disney Lorcana en français</h1>
<form id="filtres" role="search" data-source="cartes.json?v={version}">
<div class="champ large"><label for="q">Nom, texte, univers, sous-type ou numéro</label><input type="search" id="q" name="q" data-cartes autocomplete="off" placeholder="Olaf, piochez, 82/204…" aria-keyshortcuts="/"></div>
<fieldset class="champ large"><legend>Encres (cartes jouables dans ces couleurs)</legend>{encres}</fieldset>
<details class="large plus-filtres" id="plus-filtres"><summary>Plus de filtres<span id="nb-filtres"></span></summary><div class="sous-filtres">
<div class="champ"><label for="type">Type</label><select id="type" name="type"><option value="">Tous</option>{types}</select></div>
<div class="champ"><label for="mot">Mot-clé</label><select id="mot" name="mot"><option value="">Tous</option>{cles}</select></div>
<div class="champ"><label for="min">Coût min.</label><select id="min" name="min"><option value="">–</option>{couts}</select></div>
<div class="champ"><label for="max">Coût max.</label><select id="max" name="max"><option value="">–</option>{couts}</select></div>
<div class="champ"><label for="set">Chapitre</label><select id="set" name="set"><option value="">Tous</option>{sets}</select></div>
<div class="champ"><label for="rarete">Rareté</label><select id="rarete" name="rarete"><option value="">Toutes</option>{raretes}</select></div>
<div class="champ"><label for="tri">Trier par</label><select id="tri" name="tri"><option value="">Coût</option><option value="numero">Numéro</option><option value="nom">Nom</option><option value="cher">Prix décroissant</option><option value="prix">Prix croissant</option><option value="rare">Plus rares d'abord</option><option value="commune">Plus communes d'abord</option><option value="jouees">Plus jouées dans les decks du site</option></select></div>
<div class="champ large cases"><label><input type="checkbox" name="core" value="1"> Légales en Core</label><label><input type="checkbox" name="encrable" value="1"> Encrables</label><label><input type="checkbox" name="jouee" value="1"> Jouées dans les decks du site</label><label><input type="checkbox" name="possede" value="1"> Dans ma collection</label><label><input type="checkbox" name="deck" value="1"> Construire un deck</label></div>
</div></details>
</form>
<p class="bilan"><span id="compte" role="status">Chargement des cartes…</span> <button type="button" id="effacer" class="second" hidden>Effacer les filtres</button></p>
<ul class="grille" id="resultats">{premieres}</ul><script>if (location.search) document.getElementById("resultats").replaceChildren();</script>
<p class="centre"><button type="button" id="plus" hidden>Afficher plus de cartes</button></p>
<div id="mondeck" role="status" hidden><strong></strong><span></span><a href="testeur.html">Voir le deck</a></div>
<noscript><p>La recherche a besoin de JavaScript. Les listes par chapitre, juste en dessous, marchent sans.</p></noscript>
<h2 id="chapitres">Toutes les cartes, chapitre par chapitre</h2>
<nav class="autres-chapitres" aria-label="Chapitres">{"".join(f'<a href="chapitre-{y["code"]}.html">{y["code"]}. {e(y["nom"])}</a>' for y in base["chapitres"] if y["sortie"] <= base["fait_le"])}</nav>"""


INSECABLE = re.compile(r"(<(?:script|style|textarea|pre|template)\b.*?</(?:script|style|textarea|pre|template)>|<[^>]+>)", re.S)


def ponctuation(corps: str) -> str:
    """Espace insécable avant « : ; ! ? » et dans les guillemets, le texte seulement : jamais un « : » seul en début de ligne sur téléphone."""
    return "".join(x if i % 2 else re.sub(r"(?<=«) | (?=[:;!?»€%](?:\s|[).,»]|$))", "\u00a0", x) for i, x in enumerate(INSECABLE.split(corps)))


def nuancable(fichier: str) -> bool:
    """Les pages de conseils, où un joueur peut voir les choses autrement : guides, duels, leçons, mots-clés."""
    return fichier.startswith(("guide", "duel-", "ecole-", "mot-")) or fichier in ("lieux.html", "tier-list.html", "matchups.html")


def bloc_nuance(corps: str) -> str:
    """« Suggérer une nuance » en fin de page, avant les données des cartes. nuance.js remplace le lien par un bouton."""
    bloc = f'<p class="note" id="nuance">Tu joues un passage autrement ? Écris à <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>\n'
    i = corps.rfind('<script type="application/json"')
    return corps + "\n" + bloc if i < 0 else corps[:i] + bloc + corps[i:]


def page(titre: str, fichier: str, corps: str, description: str, base: dict, versions: dict, prive: bool,
         titre_google: str | None = None, modifie: str | None = None) -> str:
    groupe, onglets = next((o for o in ONGLETS if fichier in {f for f, _ in o[1]}), ("", []))
    entree = "duels.html" if fichier.startswith("duel-") else "regles.html" if fichier == "lieux.html" else "decks.html" if fichier == "budget.html" else "cartes.html" if fichier.startswith("chapitre-") else "ecole.html" if fichier.startswith("ecole-") else "regles.html" if fichier.startswith("mot-") else onglets[0][0] if onglets else fichier      # l'entrée du sous-menu qui mène à cette page
    parent, dossier, freres = next((s for s in SOUS_MENUS if entree in {f for f, _, _ in s[2]}), (None, "", []))
    proposer = bool(FORMULAIRE) or prive
    corps = re.sub(r"<!--proposer:(.*?)-->", lambda x: f'<p class="note">{e(x[1])} <a href="proposer.html">Propose-le ici</a>.</p>' if proposer else "", corps)
    if nuancable(fichier):
        corps = bloc_nuance(corps)
    ici = {parent: " aria-current=true", fichier: " aria-current=page"}
    menu = "".join(f'<a href="{f}"{ici.get(f, "")}>{e(n)}</a>' for f, n in MENU if prive or f != "journal.html")
    sous = "".join(f'<a href="{f}"{" aria-current=page" if f == fichier else " aria-current=true" if f == entree else ""}>{e(n)}</a>' for f, n, _ in freres)
    sous = f'<nav class="sous" aria-label="{e(dossier)}">{sous}</nav>' if dossier else ""
    onglets = "".join(f'<a href="{f}"{" aria-current=page" if f == fichier else ""}>{e(n)}</a>' for f, n in onglets)
    onglets = f'<nav class="onglets" aria-label="{e(groupe)}">{onglets}</nav>\n' if onglets else ""
    nom_script = fichier.replace(".html", ".js")
    scripts = ["site.js", "magie.js", "sons.js", "suggestions.js", "recherche.js"] + SCRIPTS_EN_PLUS.get(fichier, []) + [s for s in STATIQUES if s == nom_script] + (["nuance.js"] if nuancable(fichier) else [])
    corps = ponctuation(corps)
    # Le titre et la phrase d'intro montent dans le bandeau coloré
    intro, corps = re.fullmatch(r'(<h1>.*?</h1>\s*(?:<p class="chapo">.*?</p>\s*)?)(.*)', corps, re.S).groups()
    encre, vedettes = RUBRIQUES.get(fichier) or RUBRIQUES[parent or fichier]   # une page peut avoir son propre bandeau (dossier Detectives)
    decks_page = DUOS.get(fichier, [])                                # une page de deck porte ses deux encres, un duel celles des deux camps
    bandes = "".join(f'<i class="{classe(x)}"></i>' for d in decks_page for x in d)
    bandes = f'<div class="bandes" aria-hidden="true">{bandes}</div>' if bandes else ""
    paresseux = ' loading="lazy" decoding="async"'                 # masquées sur téléphone : lazy évite de les télécharger pour rien
    eventail = "" if fichier in SANS_CARTES else "".join(f'<img src="{e(visuel(base, n))}" alt="" width="367" height="512"{paresseux}>' for n in vedettes)
    eventail = f'<div class="cartes" aria-hidden="true">{eventail}</div>' if eventail else ""
    titre_onglet = titre_google or f"{titre} – {'Disney ' if len(titre) < 44 else ''}Lorcana"
    adresse = ADRESSE + ("" if fichier == "index.html" else fichier)
    indexer = not prive and fichier != "404.html"
    donnees_structurees = json_ld(titre, fichier, description, adresse, parent, modifie) if indexer else ""
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<script>try {{ document.documentElement.dataset.magie = localStorage.getItem("lorcana-magie") || (matchMedia("(prefers-reduced-motion: reduce)").matches ? "off" : "on"); }} catch {{ document.documentElement.dataset.magie = "off"; }}</script>
<title>{e(titre_onglet)}</title>
<meta name="description" content="{e(description)}">
{f'<link rel="canonical" href="{adresse}">' + chr(10) + '<meta name="robots" content="max-image-preview:large">' if indexer else '<meta name="robots" content="noindex">'}
<meta name="jouees" content="jouees.json?v={versions["jouees.json"]}">
<meta name="cartes" content="cartes.json?v={versions["cartes.json"]}">
<meta property="og:site_name" content="{e(NOM_SITE)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titre_onglet)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{adresse}">
<meta property="og:image" content="{ADRESSE}{image_partage(fichier)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(NOM_SITE if image_partage(fichier) == PARTAGE else titre)}, {e(SOUS_TITRE)}">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="192x192" href="{ICONES[0]}">
<link rel="manifest" href="manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="Les nouveautés" href="nouveautes.xml">
<link rel="apple-touch-icon" href="{ICONES[0]}">
<meta name="theme-color" content="{COULEUR_APPLI}">
<link rel="preload" href="{POLICES[0]}" as="font" type="font/woff2" crossorigin>
{f'<link rel="preconnect" href="https://api.lorcana.ravensburger.com">' + chr(10) + f'<link rel="preload" href="cartes.json?v={versions["cartes.json"]}" as="fetch" crossorigin>' + chr(10) if fichier == "cartes.html" else ""}{'<link rel="preload" href="paysage.svg" as="image" fetchpriority="high">' + chr(10) if fichier == "index.html" else ""}<link rel="stylesheet" href="style.css?v={versions["style.css"]}">{donnees_structurees}
{"".join(f'<script src="{s}?v={versions[s]}" defer></script>' for s in scripts)}
</head><body class="{encre}{" bicolore" if bandes else ""}"><a class="evitement" href="#contenu">Aller au contenu</a>
<div class="tete{"" if eventail else " court"}">
<header><a class="marque" href="index.html"><svg viewBox="0 0 32 32" width="30" height="30" aria-hidden="true">{STRIPS.LOGO}</svg><span class="enseigne">{e(NOM_SITE)}<small>{e(SOUS_TITRE)}</small></span></a><nav aria-label="Principal">{menu}</nav><button type="button" id="chercher" class="chercher" aria-label="Chercher dans le site" aria-keyshortcuts="/" hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button><button type="button" id="magie" class="magie" aria-pressed="false" hidden><svg viewBox="0 0 32 32" width="20" height="20" aria-hidden="true"><path d="M16 3c1.2 8.2 3.8 10.8 12 12-8.2 1.2-10.8 3.8-12 14-1.2-10.2-3.8-12.8-12-14 8.2-1.2 10.8-3.8 12-12Z" fill="currentColor"/></svg><span>Magie</span></button></header>
<div class="bandeau">{bandes}<div class="intro">
{intro.strip()}
{sous}</div>{eventail}</div>
{onglets}</div>
<main id="contenu" tabindex="-1">
{corps}
</main>
<footer><p>Cartes : <a href="https://lorcanajson.org/">LorcanaJSON</a>, version du {date_age(base["cartes_du"])}. Prix : Cardmarket, {date_age(base["prix_du"], 10)}.</p>
<p>Site de fan gratuit et non officiel, ni publié ni approuvé par Disney ou Ravensburger. Disney Lorcana et ses visuels appartiennent à Disney et Ravensburger.</p><p>{'<a href="proposer.html">Proposer du contenu</a> · ' if proposer else ""}<a href="{CHAINE}" target="_blank" rel="noopener">Notre chaîne YouTube</a> · <a href="a-propos.html">Qui fait ce site</a> · <a href="sources.html">Nos sources</a> · <a href="mentions.html">Mentions légales et vie privée</a></p>
<p><button type="button" class="second sons" id="sons" aria-pressed="false" hidden>{picto("speaker-slash")}{picto("speaker-high")}<span>Activer les sons</span></button></p></footer>
</body></html>
"""


def generer(base: dict, brut: bytes, decks: list, matchups: dict, mots: list, ressources: list, agenda: dict, actus: dict, journal: list | None) -> dict:
    """Toutes les pages d'une version du site. journal=None : version publique, sans aucune trace du journal."""
    prive = journal is not None
    chroniques = json.loads((ASSETS / "chroniques.json").read_text(encoding="utf-8"))
    meta = json.loads((ASSETS / "meta.json").read_text(encoding="utf-8"))
    sorties = {f: (ASSETS / f).read_text(encoding="utf-8") for f in STATIQUES}
    sorties["style.css"] = alleger_css(sorties["style.css"])
    ouvre = '<svg xmlns="http://www.w3.org/2000/svg" '
    for q, v in STRIPS.GARDIENS.items():                            # l'emblème de chaque deck (partout) et le personnage de l'Atelier, gardés en cache par le navigateur
        sorties[f"embleme-{v[1]}.svg"] = STRIPS.embleme(v[1]).replace("<svg ", ouvre, 1)
        sorties[f"gardien-{q}.svg"] = STRIPS.portrait_esprit(q).replace("<svg ", ouvre, 1)
    for a in STRIPS.SANS_GARDIEN:                                   # un deck sans personnage dans l'Atelier a quand même son emblème
        sorties[f"embleme-{a}.svg"] = STRIPS.embleme(a).replace("<svg ", ouvre, 1)
    sorties["paysage.svg"] = f'{ouvre}viewBox="0 0 1600 620" preserveAspectRatio="xMidYMax slice">{STRIPS.gardiens.nuit("p", 1600, 620, 520, (1010, 1.55), .3)}</svg>'
    # Dans quelles listes du site chaque carte est jouée : la fiche d'une carte le montre (site.js, chargé à la demande)
    jouees = {}
    for d in decks:
        for q, c in d["liste"]:
            jouees.setdefault(c["cle"], []).append([d["slug"], d["titre"], q])
    sorties["jouees.json"] = json.dumps(jouees, ensure_ascii=False, separators=(",", ":"))
    # Suffixe ?v=… : le navigateur recharge un fichier dès que son contenu change.
    versions = {f: hashlib.sha256(t.encode()).hexdigest()[:8] for f, t in sorties.items()}
    versions["cartes.json"] = hashlib.sha256(brut).hexdigest()[:8]

    n = meta["chapitre"]
    # Titres pour Google (onglet et résultats de recherche) : le sujet et « Disney Lorcana », 65 caractères au plus
    google = {
        "index.html": "19 Lore : decks, méta et guides Disney Lorcana en français",
        "regles.html": "Règles et mots-clés de Disney Lorcana expliqués en français",
        "apprendre.html": "Apprendre à jouer à Disney Lorcana : la règle en six étapes",
        "encyclopedie.html": "Lexique Disney Lorcana et TCG : le vocabulaire expliqué",
        "meta.html": f"Méta Disney Lorcana, chapitre {n} : tournois et archétypes",
        "sources.html": "Sources et données de 19 Lore, site Disney Lorcana français",
        "tendances.html": f"Tendances du méta Disney Lorcana, chapitre {n}, par semaine",
        "tier-list.html": f"Tier list Disney Lorcana, chapitre {n} : les meilleurs decks",
        "ecole.html": "École de stratégie Disney Lorcana : apprendre à mieux jouer",
        "decks.html": f"Decks Disney Lorcana du chapitre {n} : listes et guides",
        "cartes.html": "Cartes Disney Lorcana en français : texte, légalité et prix",
        "matchups.html": "Leviathan Retro (Rubis/Émeraude) : tous les matchups – Lorcana",
        "guide.html": f"Guide Leviathan Retro (Rubis/Émeraude), chapitre {n} – Lorcana",
        "mulligan.html": "Entraîneur de mulligan Disney Lorcana : garder ou renvoyer ?",
        "antiseche.html": "Antisèche de tournoi Disney Lorcana : mulligan et matchups",
        "puzzles.html": "Puzzles Disney Lorcana : trouve la ligne qui gagne le tour",
        "compteur.html": "Compteur de Lore Disney Lorcana avec minuteur de ronde",
        "tournois.html": "Tournois Disney Lorcana : calendrier et circuit 2027",
        "se-preparer.html": "Préparer un tournoi Disney Lorcana : sac, repas, horaires",
        "quel-deck.html": "Quel deck Disney Lorcana jouer en tournoi ? Simulateur",
        "mon-tournoi.html": "Suivi de tournoi Disney Lorcana : ai-je encore ma chance ?",
        "mal-imprimees.html": "Cartes Disney Lorcana mal imprimées en français : la liste",
        "lieux.html": "Les lieux à Disney Lorcana : règles, déplacement et défis",
        "deck-demarrage.html": "Deck de démarrage Lorcana : listes et cartes à ajouter",
        "budget.html": "Prix d'un deck Disney Lorcana : le budget liste par liste",
        "carnet.html": "Carnet de parties Disney Lorcana : tes victoires par deck",
        "mini-tournoi.html": "Organiser un tournoi Disney Lorcana entre amis, gratuit",
        "arbitre.html": "Règles de tournoi Disney Lorcana : erreurs et sanctions",
        "scelle.html": "Lorcana en scellé : règles, deck de 40 cartes, simulateur",
        "coconut.html": "Format Coconut Lorcana : règles et cartes en français",
        "a-venir.html": "Lorcana 2027 : boosters collector, Encresombre, jeu numérique",
        "proteger-son-deck.html": "Protège-cartes (sleeves) Lorcana : les règles en tournoi",
        "pioche.html": "Probabilités de pioche Disney Lorcana, mulligan compris",
        "quiz.html": "Quiz des mots-clés de Disney Lorcana",
        "boutiques.html": "Tournois Disney Lorcana en boutique : France et Suisse",
        "forme-dlc.html": "Joueurs Disney Lorcana en forme : les résultats en DLC",
        "teams.html": "Teams Disney Lorcana : les équipes françaises et francophones",
        "strips.html": "Les règles de Disney Lorcana en vidéos de 30 secondes",
        "duels.html": "Matchups Disney Lorcana : 36 duels, main de départ et plan",
        "a-revoir.html": "Les plus beaux coups de Disney Lorcana en tournoi, en vidéo",
        "nouvelles.html": "Nouvelles vidéos Disney Lorcana : tournois, decks, podcasts",
        "illumineurs.html": "Chaînes YouTube Disney Lorcana en français à suivre",
        "podcast.html": "L'Encre du lundi : le podcast Disney Lorcana en français",
        "chroniques.html": "L'histoire de Disney Lorcana : Illuminarium et chapitres",
        "ressources.html": "Ressources Disney Lorcana : les sites et outils utiles",
        "testeur.html": "Testeur de deck Disney Lorcana : légalité, courbe et prix",
        "replays.html": "Replays Disney Lorcana : finales et matchs par deck",
        "jeu.html": "La carte mystère : le jeu du jour Disney Lorcana",
        "collection.html": "Ma collection Disney Lorcana : compter et échanger ses cartes",
        "comparer.html": "Comparer deux listes de deck Disney Lorcana, carte par carte",
        "tresors.html": "Les cartes Disney Lorcana les plus chères sur Cardmarket",
        "actus.html": "Actualités Disney Lorcana de la semaine, en français",
        "fuites.html": "Spoilers Lorcana chapitre 15 : cartes montrées et fuites",
    }

    def ajouter(fichier, titre, corps, description):
        titre_google = google.get(fichier)
        if not titre_google and fichier.startswith("ecole-"):
            titre_google = f"{titre} – Lorcana"
        if not titre_google and fichier.startswith("duel-"):
            titre_google = f"{titre} : le matchup Disney Lorcana"
            if len(titre_google) > 65:
                titre_google = f"{titre} : matchup Lorcana"
        if not titre_google and fichier.startswith("guide-"):
            titre_google = f"Guide {titre.removeprefix('Jouer ')}, chapitre {n} – Disney Lorcana"
        if not titre_google and fichier.startswith("mot-"):
            titre_google = next(m["google"] for m in MOTS if fichier == f"mot-{m['id']}.html")
        modifie = date_page(fichier)
        sorties[fichier] = page(titre, fichier, corps, description, base, versions, prive, titre_google, modifie)

    par_id = {a["id"]: a["encres"] for a in meta["archetypes"]}
    for d in decks:                                                 # même ordre partout : celui du méta (« Rubis/Émeraude »)
        d["encres"] = next((x for x in par_id.values() if set(x) == set(d["encres"])), d["encres"])
    DUOS.update({f"{d['slug']}.html": [d["encres"]] for d in decks})
    DUOS.update({f: [a["encres"]] for f, a in avis_guides(meta, matchups)[0]})
    DUOS["matchups.html"] = [par_id["leviathan"]]
    DUOS.update({f'duel-{f["a"]}-{f["b"]}.html': [par_id[f["a"]], par_id[f["b"]]] for f in lire_fiches()})
    ajouter("index.html", "Accueil", page_accueil(base, actus, meta, matchups, prive), "Tier list, guides de deck, matchups, règles et recherche de cartes Disney Lorcana en français. Site de fan gratuit, mis à jour après chaque grand tournoi.")
    ajouter("regles.html", "Règles", page_regles(mots, base), "Les règles de Disney Lorcana en français : chaque mot-clé expliqué avec une carte en exemple, les formats, les cartes bannies et les errata.")
    ajouter("meta.html", f"Le méta du chapitre {meta['chapitre']}", page_meta(base, meta, matchups, decks), "Le méta Disney Lorcana du chapitre 14 : les decks les plus joués, les résultats des grands tournois et l'avis des joueurs, sources à l'appui.")
    ajouter("tendances.html", "Tendances du méta", page_tendances(meta), "Quels decks Disney Lorcana montent ou baissent : part des parties et matchs gagnés, semaine par semaine.")
    ajouter("duels.html", "Les fiches de duel", page_duels(meta), f"Les {len(lire_fiches())} duels du méta Disney Lorcana vus des deux côtés : pourcentages, main de départ, plan et menaces.")
    ajouter("illumineurs.html", "Les Illumineurs à suivre", page_illumineurs(), "Les chaînes YouTube qui parlent de Disney Lorcana en français, avec leur dernière vidéo : tournois, guides de decks et découverte du jeu.")
    ajouter("nouvelles.html", "Nouvelles vidéos", page_nouvelles(), "Les dernières vidéos de tournoi, guides de decks et podcasts Disney Lorcana, en français et en anglais.")
    for f in lire_fiches():
        titre, corps = page_duel(f, base, meta)
        # Bandeau : l'encre du premier deck, deux de ses cartes et une de l'autre, prises dans les bandeaux des guides
        encre_a, cartes_a = BANDEAU_DECK[f["a"]]
        RUBRIQUES[f'duel-{f["a"]}-{f["b"]}.html'] = (encre_a, cartes_a[:2] + BANDEAU_DECK[f["b"]][1][:1])
        ajouter(f'duel-{f["a"]}-{f["b"]}.html', titre, corps, f"{titre} à Disney Lorcana : qui gagne, quelle main garder et le plan de chaque camp.")
    ajouter("fuites.html", "Spoilers et fuites", page_fuites(base), "Les spoilers Disney Lorcana du chapitre 15, Entrez en Encresombre : les cartes montrées par Ravensburger en images, puis les fuites et rumeurs avec leur source.")
    ajouter("chroniques.html", "L'histoire de Lorcana", page_chroniques(base, chroniques), "L'histoire de Disney Lorcana en français : le Grand Illuminarium, les Glimmers, les six encres et ce que raconte chaque chapitre.")
    ajouter("apprendre.html", "Apprendre à jouer", page_apprendre(base), "Comment jouer à Disney Lorcana ? La règle en six étapes, avec des cartes légendées : encre, personnages, aventure, défis et course aux 20 Lore.")
    ajouter("ressources.html", "Ressources", page_ressources(ressources), "Les meilleurs sites et outils Disney Lorcana pour construire un deck, jouer en ligne, suivre le méta et trouver un tournoi, triés par usage.")
    if FORMULAIRE or prive:
        if FORMULAIRE and not re.fullmatch(r"https://tally\.so/r/[A-Za-z0-9]+", FORMULAIRE):
            raise SystemExit(f"FORMULAIRE : lien public Tally attendu (https://tally.so/r/…), pas {FORMULAIRE}")
        ajouter("proposer.html", "Proposer du contenu", page_proposer(), "Proposer un replay, une liste, une correction ou un puzzle Disney Lorcana. Chaque proposition est relue avant publication.")
    ajouter("a-propos.html", "Qui fait 19 Lore, et comment", page_a_propos(), "Qui écrit 19 Lore, d'où viennent les règles, les cartes et les chiffres, et comment les guides Disney Lorcana sont faits.")
    ajouter("mentions.html", "Mentions légales et vie privée", page_mentions(), "Éditeur, hébergeur, contact, données personnelles et droits des visiteurs de 19 Lore, site de fan français et gratuit sur Disney Lorcana.")
    ajouter("replays.html", "Replays de parties", page_replays(meta), "Des parties filmées de Disney Lorcana : finales de tournoi, matchs commentés et tests, classés par deck.")
    ajouter("a-revoir.html", "À revoir", page_a_revoir(base), "Les plus beaux coups des grands tournois Disney Lorcana, expliqués en français, avec le lien vidéo à la seconde exacte.")
    ajouter("antiseche.html", "Antisèche de tournoi", page_antiseche(base, meta, matchups), "Le guide de chaque deck en une page : main de départ et plan contre chaque adversaire, à relire entre deux rondes.")
    ajouter("ecole.html", "École de stratégie", page_ecole(), "Huit leçons de stratégie Disney Lorcana en français : l'encre, la course au Lore, les défis, le tempo, le mulligan, la construction et le tournoi.")
    for i, l in enumerate(ECOLE):
        ajouter(f"ecole-{l['id']}.html", l["titre"], page_lecon(base, i), f"École de stratégie Disney Lorcana, leçon {i + 1} : {l['resume']}")
    ajouter("tier-list.html", f"Tier list du chapitre {meta['chapitre']}", page_tierlist(base, meta, matchups),
            f"Les decks Disney Lorcana du chapitre {meta['chapitre']} classés par force, avec la raison de chaque rang, la part de méta et les matchups.")
    ajouter("puzzles.html", "Puzzles", page_puzzles(base), "Des puzzles Disney Lorcana : une situation de jeu, trouve la ligne qui gagne le tour. Réponses expliquées.")
    ajouter("mulligan.html", "Entraîneur de mulligan", page_mulligan(base, meta, matchups, decks), "S'entraîner à garder ou renvoyer une main de départ Disney Lorcana, avec les conseils des guides de chaque deck.")
    ajouter("boutiques.html", "Tournois en boutique", page_boutiques(), "Les championnats de set Disney Lorcana à venir dans les boutiques de France et de Suisse romande : dates, places restantes, carte et boutiques des Local Qualifiers.")
    ajouter("teams.html", "Les teams francophones", page_teams(), "Les équipes Disney Lorcana de France, de Belgique, de Suisse et du Québec, région par région : un résumé, leur taille et leurs réseaux.")
    ajouter("forme-dlc.html", "Joueurs en forme en DLC", page_forme_dlc(), "Les joueurs les plus réguliers des grands tournois Disney Lorcana, en trois paliers, les derniers vainqueurs et les joueurs des teams francophones.")
    ajouter("strips.html", "L'Atelier d'encre", page_strips(), "Hors d'atteinte, Insaisissable, chanter, la course à 20 : les règles de Disney Lorcana jouées par huit gardiens d'encre, en moins de trente secondes.")
    ajouter("podcast.html", "Le podcast", page_podcast(), "Le podcast Disney Lorcana en français : les dernières vidéos de tournoi, de méta et de conseils résumées en quelques minutes, avec le texte.")
    sorties["podcast.xml"] = flux_podcast()
    sorties["nouveautes.xml"] = flux_nouveautes()
    sorties |= {f: flux_agenda(agenda, base, f) for f in AGENDAS}
    ajouter("actus.html", "Actualités", page_actus(actus), "L'actualité Disney Lorcana de la semaine en français : tournois, annonces, cartes, vidéos à voir et guides gratuits, avec leurs sources.")
    ajouter("decks.html", "Decks", page_decks(decks, base), "Les decks Disney Lorcana du format Core : listes de tournoi, guide de jeu, matchups et prix de chaque liste.")
    ajouter("tournois.html", "Tournois", page_tournois(agenda, base), "Calendrier des grands tournois Disney Lorcana, sorties de chapitres, abonnement dans ton agenda et chemin jusqu'aux Mondiaux.")
    ajouter("se-preparer.html", "Se préparer", page_se_preparer(), "Préparer un tournoi Disney Lorcana : le deck, la veille, le sac à cocher, les repas, l'eau et la caféine, avec tes horaires du jour J.")
    ajouter("quel-deck.html", "Quel deck jouer ?", page_quel_deck(meta, matchups), "Quel deck Disney Lorcana jouer à ton prochain tournoi ? Indique les decks attendus : le simulateur calcule lequel s'en sort le mieux.")
    ajouter("mon-tournoi.html", "Mon tournoi", page_mon_tournoi(meta), "Suivre son tournoi Disney Lorcana ronde par ronde et savoir si une victoire, un nul ou une défaite suffit pour le top cut.")
    ajouter("carnet.html", "Carnet de parties", page_carnet(meta), "Note tes matchs Disney Lorcana et vois contre quels decks tu gagnes, en commençant ou en second. Gratuit, sans inscription, rien n'est envoyé.")
    ajouter("mini-tournoi.html", "Mini-tournoi", page_mini_tournoi(meta), "Rondes suisses, classement et tableau final pour un tournoi Disney Lorcana de 3 à 64 joueurs, sur un seul téléphone. Gratuit, sans inscription.")
    ajouter("arbitre.html", "Arbitre de poche", page_arbitre(), "Que faire en cas d'erreur, de retard ou de désaccord en tournoi Disney Lorcana, avec les sanctions et des phrases en anglais, allemand et italien.")
    ajouter("scelle.html", "Jouer en scellé et en Pack Rush", page_scelle(base), "Avant-première Disney Lorcana : règles du scellé et du Pack Rush, conseils pour construire un deck de 40 cartes, et six boosters à ouvrir pour t'entraîner.")
    ajouter("coconut.html", "Format Coconut", page_coconut(base), "Le format multijoueur Disney Lorcana en français : construire un deck de 60 cartes, jouer à 3 ou 4 en 25 Lore, et l'effet des cartes Coconut.")
    ajouter("a-venir.html", "Ce qui arrive en 2027", rendre(base, "a-venir-corps.html")[0], "Entrez en Encresombre, boosters collector, cartes Illustres numérotées et jeu numérique officiel : ce qui est annoncé pour Disney Lorcana en 2027.")
    ajouter("proteger-son-deck.html", "Protéger son deck", page_proteger(base), "Protège-cartes autorisés en tournoi Disney Lorcana, cartes marquées ou gondolées, double protection : le règlement expliqué en français.")
    ajouter("compteur.html", "Compteur de partie", page_compteur(), "Compteur de Lore gratuit pour deux à quatre joueurs de Disney Lorcana, avec historique du score et minuteur de ronde. Sans inscription.")
    v_cartes = hashlib.sha256(brut).hexdigest()[:8]
    ajouter("testeur.html", "Testeur de deck", page_testeur(decks, v_cartes), "Colle ta liste Disney Lorcana : le testeur vérifie sa légalité et calcule sa courbe d'encre, son prix et tes probabilités de pioche.")
    ajouter("404.html", "Page introuvable", page_perdue(), "Cette page n'existe pas ou plus.")
    ajouter("encyclopedie.html", "Encyclopédie", page_encyclopedie(base, mots), "Le vocabulaire de Disney Lorcana et des jeux de cartes : règles, construction de deck, tournois et collection, en français et en anglais.")
    for i, m in enumerate(MOTS):
        ajouter(f"mot-{m['id']}.html", m["mot"], page_mot(base, mots, decks, i), m["description"])
    ajouter("lieux.html", "Les lieux", page_lieux(base, decks), "Les lieux à Disney Lorcana : quand ils rapportent du Lore, comment y déplacer un personnage, comment les défier, et ceux que jouent les decks de tournoi.")
    ajouter("deck-demarrage.html", "Decks de démarrage", page_demarrage(base), "Deck de démarrage Disney Lorcana, chapitre 14 : la liste complète des deux decks du coffret, lequel choisir, et les dix cartes à ajouter ensuite.")
    ajouter("mal-imprimees.html", "Cartes mal imprimées", page_mal_imprimees(base), "Les cartes Disney Lorcana françaises dont le texte imprimé change le jeu : ce que dit la carte, comment la jouer, et ce qui est officiel.")
    ajouter("budget.html", "Le prix des decks", page_budget(base, decks), f"Combien coûte un deck Disney Lorcana ? {len(decks)} listes de tournoi chiffrées aux prix de Cardmarket, et les cartes à acheter en premier.")
    ajouter("quiz.html", "Quiz des mots-clés", page_quiz(mots), "Connais-tu tous les mots-clés de Disney Lorcana ? Un quiz gratuit en français : une définition, quatre réponses, et la bonne expliquée.")
    ajouter("tresors.html", "Les trésors du royaume", page_tresors(base), "Les cartes Disney Lorcana les plus chères chez Cardmarket, pour les collectionneurs et pour les joueurs en Core.")
    ajouter("jeu.html", "La carte mystère", page_jeu(v_cartes), "Le jeu du jour pour les fans de Disney Lorcana : retrouve la carte mystère à partir de son illustration et d'indices. Gratuit, en français.")
    ajouter("collection.html", "Ma collection", page_collection(base, v_cartes), "Compte tes cartes Disney Lorcana chapitre par chapitre et prépare tes échanges. Gratuit, sans inscription : tout reste dans ton navigateur.")
    ajouter("guide.html", "Jouer Leviathan Retro", page_guide(base, archetype="leviathan"), "Leviathan Retro (Rubis/Émeraude) : le combo, la main de départ, le rythme de la partie, les lignes de jeu et les matchups.")
    ajouter("guide-detectives.html", "Jouer Detectives", page_guide(base, "guide-detectives-corps.html", "detectives"),
            "Detectives (Ambre/Saphir) : le moteur de pioche, la main de départ, les cibles à bannir et les matchups.")
    ajouter("guide-circle.html", "Jouer Circle of Life", page_guide(base, "guide-circle-corps.html", "circle"),
            "Circle of Life (Ambre/Émeraude) : les chanteurs, le balayage de Prince Philippe, l'ordre du tour et les matchups.")
    ajouter("guide-evasif.html", "Jouer Émeraude/Acier évasif", page_guide(base, "guide-evasif-corps.html", "green-steel"),
            "Émeraude/Acier évasif : la courbe 1-2-3-4, Elinor, le retrait avec Plus ardent que le feu des volcans et les matchups.")
    ajouter("guide-amethyste-acier.html", "Jouer Améthyste/Acier", page_guide(base, "guide-amethyste-acier-corps.html", "purple-steel"),
            "Améthyste/Acier : les défis avec Offensif, Shere Khan, Démona, la main de départ et les matchups.")
    ajouter("guide-ambre-amethyste.html", "Jouer Ambre/Améthyste", page_guide(base, "guide-ambre-amethyste-corps.html", "yurple"),
            "Ambre/Améthyste : la rampe jusqu'à Démona, les réponses, la main de départ et les matchups.")
    ajouter("guide-retro.html", "Jouer Rétro vert-violet", page_guide(base, "guide-retro-corps.html", "retro"),
            "Rétro vert-violet (Émeraude/Améthyste) : la chaîne du Rétro-fusil, Milo, Prince Philippe, le balayage et les matchups.")
    ajouter("guide-princesses.html", "Jouer Princesses aggro", page_guide(base, "guide-princesses-corps.html", "princesses"),
            "Princesses aggro (Ambre/Émeraude) : le départ, Elinor, Tac, le tour de Pocahontas, la main de départ et les matchups.")
    ajouter("guide-ambre-acier.html", "Jouer Ambre/Acier aggro", page_guide(base, "guide-ambre-acier-corps.html", "amber-steel"),
            "Ambre/Acier aggro : le départ avec Lilo et Stitch, Toulouse contre les actions, la main de départ et les matchups.")
    for d in decks:
        ajouter(f"{d['slug']}.html", d["titre"], page_deck(d, base), d.get("description", d["resume"]))
    ajouter("comparer.html", "Comparer les listes", page_comparer(decks, base),
            "Deux listes côte à côte, carte par carte : Leviathan Retro standard ou de SKY, et toutes les listes de Tampa.")
    depart = [cle("Olaf - Snowman of Action"), cle("Retro Evolution Device")]
    ajouter("pioche.html", "Probabilités de pioche", page_pioche(decks, depart), "Calcule tes chances de piocher une carte à chaque tour à Disney Lorcana, mulligan compris, pour n'importe quel nombre d'exemplaires.")
    ajouter("matchups.html", "Matchups", page_matchups(matchups, base, journal or [], meta), "Leviathan Retro (Rubis/Émeraude) contre chaque deck du format Core de Disney Lorcana : le plan de jeu, les cartes clés et les pièges.")
    if prive:
        ajouter("journal.html", "Journal de parties", page_journal(journal, matchups, decks), "Mes résultats avec Leviathan Retro.")
    ajouter("cartes.html", "Cartes", page_cartes(base, v_cartes, mots), "Toutes les cartes Disney Lorcana en français : cherche par nom, texte, encre, coût ou mot-clé, avec la légalité en Core et le prix.")
    for c in base["chapitres"]:
        if c["sortie"] <= base["fait_le"]:
            corps_, desc = page_chapitre(base, c, chroniques, decks)
            f = f'chapitre-{c["code"]}.html'
            RUBRIQUES[f] = RUBRIQUES["cartes.html"]
            google[f] = f'{c["nom"]} : liste des cartes Lorcana du chapitre {c["code"]}'
            if len(google[f]) > 65:             # Google coupe au-delà
                google[f] = f'{c["nom"]} : cartes Lorcana du chapitre {c["code"]}'
            ajouter(f, f'Chapitre {c["code"]}, {c["nom"]}', corps_, desc)
    ajouter("sources.html", "Les sources", page_sources(sorties), "D'où viennent les cartes, les prix, les règles et les statistiques Disney Lorcana de 19 Lore, avec tous les liens cités, page par page.")
    for f, (vers, titre) in DEPLACEES.items():
        sorties[f] = page_deplacee(vers, titre)
    sorties["recherche.json"] = index_recherche(sorties, mots)
    if not prive:
        sorties["sitemap.xml"] = plan_du_site(sorties)
    sorties["manifest.webmanifest"] = json.dumps(manifeste(), ensure_ascii=False, indent=1)
    sorties["sw.js"] = service_worker(sorties, versions, v_cartes)
    for x in lire_strips():                                         # chaque strip renvoie à une page qui existe
        if x["lecon"].split("#")[0] not in sorties:
            raise SystemExit(f"strips.json : la page {x['lecon']} n'existe pas")
    for x in lire_nouveautes():                                     # chaque nouveauté mène à une page qui existe
        if x["lien"].split("#")[0].split("?")[0] not in sorties:
            raise SystemExit(f"nouveautes.json : la page {x['lien']} n'existe pas")
    return sorties


OUTILS = {"testeur.html": "UtilitiesApplication", "compteur.html": "UtilitiesApplication", "pioche.html": "UtilitiesApplication", "collection.html": "UtilitiesApplication",
          "comparer.html": "UtilitiesApplication", "carnet.html": "UtilitiesApplication", "mon-tournoi.html": "UtilitiesApplication", "mini-tournoi.html": "UtilitiesApplication",
          "quel-deck.html": "UtilitiesApplication", "mulligan.html": "GameApplication", "quiz.html": "GameApplication", "jeu.html": "GameApplication",
          "puzzles.html": "GameApplication"}          # pages qui sont des outils : décrites à Google comme des applications gratuites


def json_ld(titre: str, fichier: str, description: str, adresse: str, parent: str | None, modifie: str | None) -> str:
    """Données structurées (schema.org) lues par Google : le site sur l'accueil, un article pour les guides,
    et le fil d'Ariane (Accueil › rubrique › page) partout ailleurs."""
    blocs = []
    if fichier == "index.html":
        blocs.append({"@context": "https://schema.org", "@type": "WebSite", "name": NOM_SITE, "alternateName": ["19Lore", DOMAINE],
                      "url": ADRESSE, "inLanguage": "fr", "description": description,
                      "publisher": {"@type": "Organization", "name": NOM_SITE, "url": ADRESSE, "logo": ADRESSE + ICONES[1], "sameAs": [CHAINE]}})
    else:
        chemin = [("Accueil", ADRESSE)]
        rubrique = dict(MENU).get(parent) if parent and parent != fichier else None
        if rubrique:
            chemin.append((rubrique, ADRESSE + parent))
        chemin.append((titre, adresse))
        blocs.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(chemin, 1)]})
    if fichier.startswith(("guide", "mot-")) or fichier in ("tier-list.html", "meta.html", "lieux.html", "deck-demarrage.html", "proteger-son-deck.html", "scelle.html", "coconut.html", "a-venir.html"):
        article = {"@context": "https://schema.org", "@type": "Article", "headline": titre, "description": description,
                   "inLanguage": "fr", "url": adresse, "image": ADRESSE + image_partage(fichier), "author": {"@type": "Organization", "name": NOM_SITE, "url": ADRESSE + "a-propos.html"},
                   "about": {"@type": "Game", "name": "Disney Lorcana"}}
        if fichier in PUBLICATIONS:
            article["datePublished"] = PUBLICATIONS[fichier]
        if modifie:
            article["dateModified"] = max(modifie, PUBLICATIONS.get(fichier, ""))   # jamais avant la mise en ligne
        blocs.append(article)
    if fichier in OUTILS:
        blocs.append({"@context": "https://schema.org", "@type": "WebApplication", "name": titre, "description": description, "url": adresse,
                      "applicationCategory": OUTILS[fichier], "operatingSystem": "Tout navigateur", "inLanguage": "fr", "isAccessibleForFree": True,
                      "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}})
    if fichier == "podcast.html":
        blocs.append({"@context": "https://schema.org", "@type": "PodcastSeries", "name": "L'Encre du lundi", "description": description, "url": adresse,
                      "webFeed": ADRESSE + "podcast.xml", "image": ADRESSE + ICONES[1], "inLanguage": "fr", "author": {"@type": "Organization", "name": NOM_SITE, "url": ADRESSE + "a-propos.html"}})
        blocs += [{"@context": "https://schema.org", "@type": "PodcastEpisode", "name": x["titre"], "description": x["resume"], "url": f"{adresse}#ep-{x['id']}",
                   "datePublished": x["date"], "inLanguage": "fr", "partOfSeries": {"@type": "PodcastSeries", "name": "L'Encre du lundi", "url": adresse},
                   "associatedMedia": {"@type": "MediaObject", "contentUrl": f"{ADRESSE}podcast/{x['id']}.mp3", "encodingFormat": "audio/mpeg"}}
                  for x in episodes_podcast() if x["audio"]]
    if fichier == "strips.html":
        blocs += [{"@context": "https://schema.org", "@type": "VideoObject", "name": f"{v.TITRE} : les gardiens d'encre de Disney Lorcana", "description": " ".join(v.TEXTE),
                   "thumbnailUrl": f"{ADRESSE}videos/{v.ID}.jpg", "contentUrl": f"{ADRESSE}videos/{v.ID}.mp4", "uploadDate": v.PUBLIEE, "duration": f"PT{v.DUREE:.0f}S", "inLanguage": "fr"}
                  for v in VIDEOS if (DOCS / "videos" / f"{v.ID}.mp4").exists()]
    return "".join(f'\n<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>' for b in blocs)


def image_partage(fichier: str) -> str:
    """L'aperçu du lien partagé : celui du deck pour son guide et ses listes (visuel_partage.py), celui du site ailleurs."""
    if fichier == "guide.html":
        return "partage-leviathan.jpg"
    nom = fichier.removesuffix(".html").removeprefix("guide-")
    return next((f"partage-{x}.jpg" for x in PARTAGES if nom == x or nom.startswith(x + "-")), PARTAGE)


def date_page(fichier: str) -> str | None:
    """La vraie date de mise à jour d'une page, quand ses données la portent ; sinon rien. Jamais la date du jour : Google
    ignore les dates fausses. Pas de date pour les pages mises à jour chaque matin (QUOTIDIENNES)."""
    if fichier.startswith("guide"):
        return date_guide("guide-corps.html" if fichier == "guide.html" else fichier.replace(".html", "-corps.html"))[0]
    if fichier.startswith("mot-"):
        return next(m["relu"] for m in MOTS if fichier == f"mot-{m['id']}.html")
    if fichier == "lieux.html":
        return "2026-12-26"
    if fichier == "proteger-son-deck.html":
        return "2026-12-30"
    if fichier in ("scelle.html", "a-venir.html"):             # à relire avec le règlement (scellé) et à chaque annonce (à venir)
        return "2026-12-31"
    source = {"coconut.html": "coconut", "deck-demarrage.html": "demarrage", "meta.html": "meta", "tendances.html": "tendances", "duels.html": "duels", "tier-list.html": "tierlist", "teams.html": "teams", "forme-dlc.html": "forme-dlc"}.get(fichier)
    if source:
        doc = json.loads((ASSETS / f"{source}.json").read_text(encoding="utf-8"))
        return doc.get("releve") or doc.get("verifie") or doc["date"]
    return None


def plan_du_site(sorties: dict) -> str:
    """sitemap.xml : toutes les pages publiques, pour la Search Console de Google (pas la 404 ni le journal)."""
    pages = sorted(f for f in sorties if f.endswith(".html") and f not in ("404.html", "journal.html", *DEPLACEES))
    pages.remove("index.html")
    lignes = "".join(f"  <url><loc>{ADRESSE}{f}</loc>{f'<lastmod>{d}</lastmod>' if (d := date_page(f)) else ''}</url>\n" for f in ["", *pages])
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{lignes}</urlset>\n'


def index_recherche(sorties: dict, mots: list) -> str:
    """recherche.json : [titre, adresse, contexte] pour chaque page, chaque section titrée (h2 avec id), chaque terme
    de l'encyclopédie et chaque mot-clé. Les cartes ont leur propre recherche (cartes.html?q=…)."""
    def texte(h):
        h = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", h, flags=re.S)
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

    def mots_de(t):
        """Les mots d'une section, sans accents ni doublons : la recherche y trouve ce que le titre ne dit pas."""
        t = unicodedata.normalize("NFD", t.casefold().replace("œ", "oe").replace("æ", "ae"))
        t = "".join(c for c in t if not unicodedata.combining(c))
        return " ".join(dict.fromkeys(m for m in re.findall(r"[a-z0-9]+", t) if len(m) > 2 or m.isdigit()))
    entrees = []
    for f, t in sorted(sorties.items()):
        if not f.endswith(".html") or f == "404.html" or f in DEPLACEES:
            continue
        h1 = re.search(r"<h1>(.*?)</h1>", t, re.S)
        titre = texte(h1[1]) if h1 else f
        chapo = re.search(r'<p class="chapo">(.*?)</p>', t, re.S)
        main = t[t.find("<main"):t.rfind("</main>")]
        if f in QUOTIDIENNES:     # sans les titres des vidéos ni leur ordre : l'index ne doit pas changer chaque matin
            main = " ".join(sorted(mots_de(texte(re.sub(r'<ul class="nouvelles">.*?</ul>|<h2>.*?</h2>|<div class="filtre-replays".*?</div>|<p class="(?:derniere|note)">.*?</p>', " ", main, flags=re.S))).split()))
        sections = list(re.finditer(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', main, re.S))
        debut = sections[0].start() if sections else len(main)
        entrees.append([titre, f, texte(chapo[1])[:140] if chapo else "", mots_de(texte(main[:debut]))])
        for k, m in enumerate(sections):
            fin = sections[k + 1].start() if k + 1 < len(sections) else len(main)
            entrees.append([texte(m[2]), f"{f}#{m[1]}", titre, mots_de(texte(main[m.end():fin]))])
        if f == "encyclopedie.html":
            for i, dt, dd in re.findall(r'<div class="terme" id="([^"]+)"><dt>(.*?)</dt><dd>(.*?)</dd>', t, re.S):
                entrees.append([texte(dt), f"{f}#{i}", "Encyclopédie : " + texte(dd)[:120], mots_de(texte(dd))])
        if f == "matchups.html":
            for i, h in re.findall(r'<(?:article|section|details)[^>]* id="([^"]+)"[^>]*>.*?<h[23][^>]*>(.*?)</h[23]>', t, re.S):
                entrees.append([texte(h), f"{f}#{i}", "Matchup de Leviathan Retro", ""])
    for m in mots:
        entrees.append([m["nom"], f"regles.html#{cle(m['nom'])}", "Mot-clé : " + m["definition"][:120], mots_de(m["definition"])])
    vus, uniques = set(), []
    for x in entrees:
        if x[1] not in vus:
            vus.add(x[1])
            uniques.append(x)
    return json.dumps(uniques, ensure_ascii=False, separators=(",", ":"))


def manifeste() -> dict:
    """Ce qu'il faut au navigateur pour proposer « Installer l'application » (écran d'accueil du téléphone)."""
    return {"name": NOM_SITE, "short_name": NOM_COURT, "description": "Cartes, decks, compteur et outils de tournoi Disney Lorcana, en français.",
            "lang": "fr", "start_url": "./", "scope": "./", "display": "standalone",
            "background_color": "#fcf1ec", "theme_color": COULEUR_APPLI,
            "icons": [{"src": f, "sizes": f"{t}x{t}", "type": "image/png", "purpose": "any maskable"} for f, t in zip(ICONES, (192, 512))]}


def service_worker(sorties: dict, versions: dict, v_cartes: str) -> str:
    """assets/sw.js complété : la liste des fichiers à garder pour le hors-ligne, et une version qui change avec le site."""
    pages = sorted(f for f in sorties if f.endswith(".html"))
    fichiers = (["./"] + pages + [f"{f}?v={versions[f]}" for f in STATIQUES] + [f"cartes.json?v={v_cartes}", f"jouees.json?v={versions['jouees.json']}"]
                + [POLICES[0], "manifest.webmanifest", "paysage.svg", f"{PDF_SAC}?v={version_pdf_sac()}"] + ICONES + [f"embleme-{a}.svg" for a in STRIPS.EMBLEMES])
    modele = (ASSETS / "sw.js").read_text(encoding="utf-8")
    empreinte = hashlib.sha256("".join(sorties[f] for f in sorted(sorties) if f not in QUOTIDIENNES).encode() + v_cartes.encode() + modele.encode()).hexdigest()[:10]
    return modele.replace("__VERSION__", empreinte).replace("__FICHIERS__", json.dumps(fichiers, indent=1))


def copies() -> dict:
    """Fichiers recopiés tels quels dans chaque version du site : chemin dans le site -> fichier d'origine."""
    return ({"phosphor-MIT.txt": ASSETS / "icones/phosphor-MIT.txt", PDF_SAC: ASSETS / "checklist" / PDF_SAC}
            | {f: ASSETS / "polices" / f for f in POLICES}
            | {f"logos-teams/{src.name}": src for src in sorted((ASSETS / "logos-teams").glob("*.webp"))}
            | {f: ASSETS / "icones" / f for f in ICONES + [PARTAGE] + [f"partage-{x}.jpg" for x in PARTAGES]})


def comparer(dossier: Path, sorties: dict) -> int:
    """Compare ce qui serait écrit avec le contenu du dossier, sans rien écrire. Renvoie le nombre d'écarts.

    Un fichier qui ne diffère que par les numéros de version (?v=…, cache de sw.js) est compté à part : c'est la suite
    d'un autre écart, listé lui aussi."""
    neutre = lambda t: re.sub(r"const CACHE = 'lorcana-[0-9a-f]{10}'", "const CACHE", re.sub(r"\?v=[0-9a-f]{8}", "?v=", t))
    nouveaux, changes, versions = [], [], []
    for f, t in sorties.items():
        cible = dossier / f
        if not cible.exists():
            nouveaux.append(f)
        elif (ancien := cible.read_bytes()) != t.encode("utf-8"):
            a, b = neutre(ancien.decode("utf-8")), neutre(t)
            if a == b:
                versions.append(f)
                continue
            i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            changes.append((f, *(repr(x[max(0, i - 30):i + 60]) for x in (a, b))))
    for f, src in copies().items():
        if not (dossier / f).exists():
            nouveaux.append(f)
        elif (dossier / f).read_bytes() != src.read_bytes():
            changes.append((f, "fichier recopié", "l'original a changé"))
    perdus = sorted(x.name for x in dossier.glob("*.html") if x.name not in sorties)
    print(f"{dossier.relative_to(RACINE)}/ : {len(changes)} changé(s), {len(nouveaux)} nouveau(x), {len(perdus)} page(s) qui ne sont plus générées, {len(versions)} par le numéro de version seul")
    for f, avant, apres in changes:
        print(f"  ≠ {f}\n      avant : {avant}\n      après : {apres}")
    for signe, noms in (("+", nouveaux), ("-", perdus)):
        for f in noms:
            print(f"  {signe} {f}")
    return len(changes) + len(nouveaux) + len(perdus) + len(versions)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--comparer", action="store_true", help="liste ce qui changerait, sans rien écrire")
    a = p.parse_args()

    source = DOCS / "cartes.json"
    if not source.exists():
        raise SystemExit("docs/cartes.json manque : lancer d'abord python3 -I donnees.py")
    brut = source.read_bytes()
    base = json.loads(brut)
    decks = [charger_deck(s, base) for s in DECKS]
    for d in decks:
        print(f"{d['slug']} : valide, {d['total']} cartes, {d['encrables']} encrables, {euros(d['prix'])}")
    matchups = json.loads((ASSETS / "matchups.json").read_text(encoding="utf-8"))
    mots, ressources, agenda, actus = (json.loads((ASSETS / f).read_text(encoding="utf-8")) for f in ("mots-cles.json", "ressources.json", "calendrier.json", "actus.json"))
    journal = charger_journal(matchups)
    print(f"journal (privé) : {len(journal)} match(s)")

    public = generer(base, brut, decks, matchups, mots, ressources, agenda, actus, None) | CLOUDFLARE | {".nojekyll": "", "CNAME": DOMAINE + "\n",
                                                                                                                   "robots.txt": f"User-agent: *\nAllow: /\n\nSitemap: {ADRESSE}sitemap.xml\n"}   # GitHub Pages sert les fichiers tels quels, sur ce domaine
    local = generer(base, brut, decks, matchups, mots, ressources, agenda, actus, journal) | {"cartes.json": brut.decode("utf-8")}
    if a.comparer:
        ecarts = 0
        for dossier, sorties in ((DOCS, public), (PRIVE / "site", local)):
            if dossier.exists():
                ecarts += comparer(dossier, sorties)
            else:
                print(f"{dossier.relative_to(RACINE)}/ : absent, pas comparé")
        print("(comparaison : rien n'a été écrit)")
        raise SystemExit(1 if ecarts else 0)
    for dossier, sorties in ((DOCS, public), (PRIVE / "site", local)):
        print(f"{dossier.relative_to(RACINE)}/ : {', '.join(sorties)}")
        if a.dry_run:
            continue
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / "logos-teams").mkdir(exist_ok=True)
        for f, src in copies().items():
            (dossier / f).write_bytes(src.read_bytes())
        for f, t in sorties.items():
            (dossier / f).write_text(t, encoding="utf-8")
        if dossier != DOCS:   # les MP3 sont écrits dans docs/podcast/ par podcast.py : la version locale en garde une copie
            (dossier / "podcast").mkdir(exist_ok=True)
            for x in episodes_podcast():
                for ext in (".mp3", ".json"):
                    src = DOCS / "podcast" / f"{x['id']}{ext}"
                    if src.exists() and (not (dossier / "podcast" / src.name).exists() or (dossier / "podcast" / src.name).stat().st_mtime < src.stat().st_mtime):
                        (dossier / "podcast" / src.name).write_bytes(src.read_bytes())
            (dossier / "videos").mkdir(exist_ok=True)         # de même pour docs/videos/, écrit par video.py --site
            for src in (DOCS / "videos").glob("*"):
                (dossier / "videos" / src.name).write_bytes(src.read_bytes())
    print("(simulation : rien n'a été écrit)" if a.dry_run else "ok : python3 -m http.server 8767 --bind 127.0.0.1 --directory prive/site")


if __name__ == "__main__":
    main()
