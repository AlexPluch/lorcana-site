"""Vidéo longue « Quel deck Lorcana jouer au chapitre 14 ? » (1920 × 1080) : texte, chiffres et scènes. Fabriquée par video_longue.py.

Chiffres : part des decks au DLC de Tampa (Lorcanahunter, Main Event 1, 1 388 decks), matchups Duels.ink du 06/12 au 23/12/2026
(assets/duels.json), prix Cardmarket du 21/12/2026 (page budget.html), rangs de la tier list du 23/12/2026.
Une scène = (genre, réglages, temps) ; un temps = (voix, texte lu, ce qui s'affiche).
  « gros »   : affiche = (gros chiffre, unité, ligne 1, ligne 2) ; « barres » : affiche = nombre de lignes visibles.
"""
ID = "quel-deck-chapitre-14"
TITRE = "Quel deck Lorcana jouer au chapitre 14 ?"
J, P = "Jessica", "Pierre"


def deck(nom, rang, encres, chapitre, *temps):
    return ("gros", {"titre": nom, "rang": rang, "encres": encres, "chapitre": chapitre}, temps)


SCENES = [
    ("gros", {"titre": "Quel deck jouer ?", "encres": ("saphir", "ambre"), "chapitre": "Quel deck jouer ?"}, (
        (J, "Soixante-huit euros. C'est le prix d'un des deux meilleurs decks de Lorcana en ce moment.", ("68 €", "le deck complet", "Un des deux meilleurs decks", "du moment.")),
        (P, "Et à l'autre bout, il y en a un à presque trois cents euros, qui n'est même pas classé aussi haut.", ("297 €", "le plus cher", "Et il est classé", "un cran plus bas.")),
        (J, "Alors, quel deck jouer au chapitre quatorze ? On passe les huit principaux en revue : ce qu'ils font, ce qui les bat, ce qu'ils coûtent. Et à la fin, trois questions pour choisir le tien.", ("8", "decks au banc d'essai", "Leur plan, leur point faible,", "leur prix.")),
    )),
    ("barres", {"titre": "Sur quoi repose ce classement", "chapitre": "La méthode", "hote": "ondin", "max": 1, "lignes": [
        ("Les grands tournois", "Bangkok, Londres, Tampa", None, "ambre"), ("La part du terrain", "1 388 decks connus à Tampa", None, "emeraude"), ("Les duels", "parties en ligne, 6 au 23 décembre", None, "saphir")]}, (
        (P, "Attends un peu. Les meilleurs decks, mais selon qui ?", 0),
        (J, "Trois sources. D'abord les grands tournois du chapitre : Bangkok, Londres et Tampa.", 1),
        (J, "Ensuite, la part de chaque deck à Tampa. Ce que tu vas croiser compte autant que ce qui gagne.", 2),
        (J, "Et enfin les duels, un deck contre l'autre, sur les parties en ligne du mois de décembre. Ça reste un avis, daté du vingt-trois décembre. Le prochain grand tournoi peut tout changer.", 3),
    )),
    deck("Circle of Life", "S", ("ambre", "emeraude"), "Circle of Life",
        (J, "On commence par le deck que tout le monde doit savoir battre : Circle of Life, en Ambre et Émeraude. C'est le plus joué à Tampa, avec un peu plus de quinze pour cent des decks.", ("15,4 %", "des decks à Tampa", "Le plus joué.", "Gagne Bangkok, puis Londres.")),
        (J, "Son plan : piocher, chanter, et préparer un grand coup de balai. Une chanson met un dommage sur chaque personnage adverse. Puis Prince Philippe arrive de la défausse, et bannit tous ceux qui sont blessés.", ("1 + 1", "dommage, puis balayage", "Une chanson blesse le plateau,", "Prince Philippe le balaie.")),
        (P, "Donc, si je pose tous mes personnages d'un coup, je risque de tout perdre ?", ("0", "personnage restant", "Garde toujours de quoi", "reconstruire en main.")),
        (J, "Exactement. Contre lui, garde deux personnages en main. Son pire adversaire est le Rétro vert-violet : il ne gagne que quarante-deux pour cent de ces duels.", ("42 %", "contre Rétro vert-violet", "C'est son duel", "le plus difficile.")),
        (P, "Côté budget, il faut environ cent quatre-vingts euros. Pour toi si tu aimes les parties longues et les tours à plusieurs étapes.", ("181 €", "la liste de Casemind", "Pour toi si tu aimes", "préparer un grand tour.")),
    ),
    deck("Detectives", "S", ("ambre", "saphir"), "Detectives",
        (J, "Deuxième deck au sommet : Detectives, en Ambre et Saphir. Vainqueur d'un des deux grands tournois de Londres, et premier des rondes suisses à Tampa, avec treize victoires et deux défaites.", ("13-2", "en rondes suisses à Tampa", "Le choix le plus", "régulier du moment.")),
        (J, "La règle à retenir tient en une phrase : joue deux personnages par tour. C'est ce qui fait piocher Nick Wilde, tour après tour. Le deck ne s'essouffle presque jamais.", ("2", "personnages par tour", "Nick Wilde pioche", "à la fin de chacun de ces tours.")),
        (P, "D'accord. Et ce deck, comment est-ce qu'on peut le battre ?", ("?", "le point faible", "Tout le monde", "s'y prépare.")),
        (J, "En allant plus vite que lui. Princesses aggro gagne à peu près deux duels sur trois contre Detectives. Sinon, retire ses piocheurs avant que la machine démarre.", ("34 %", "contre Princesses aggro", "Il n'aime pas", "la vitesse.")),
        (P, "Et c'est lui, le deck à soixante-huit euros. Si tu devais n'en acheter qu'un, ce serait notre conseil.", ("68 €", "la liste de Doug Rice", "Le meilleur rapport", "résultats et prix.")),
    ),
    deck("Ambre/Améthyste", "A", ("ambre", "amethyste"), "Ambre/Améthyste",
        (J, "On passe au rang A, avec le vainqueur surprise. Ambre et Améthyste ne représentait que six virgule six pour cent des decks à Tampa. Et il a gagné, devant mille cinq cent seize joueurs.", ("6,6 %", "des decks à Tampa", "Et pourtant, c'est lui", "qui gagne le tournoi.")),
        (J, "Il accélère son encre avec Grand-Mère Feuillage et Bayonne, pour poser Démona dès le tour quatre. Démona épuise tout le plateau adverse. Et un personnage épuisé, ça se défie.", ("Tour 4", "Démona, qui coûte 6", "Elle épuise tout le plateau", "adverse d'un seul coup.")),
        (P, "Et contre quels decks est-ce qu'il a du mal ?", ("45 %", "contre Detectives", "Son duel le plus", "délicat en ligne.")),
        (J, "Il n'a pas de très mauvais duel : il part un peu derrière contre Detectives et Leviathan. En revanche, il est cher. Deux cent vingt-trois euros, dont quatre-vingt-cinq pour les quatre Démona.", ("223 €", "la liste de doutor", "Pour toi si tu veux", "un deck sans gros trou.")),
    ),
    deck("Améthyste/Acier", "A", ("amethyste", "acier"), "Améthyste/Acier",
        (J, "Améthyste et Acier, c'est le deck des défis. Ses petits personnages frappent beaucoup plus fort qu'ils ne coûtent, et Shere Khan leur permet d'attaquer des personnages encore redressés.", ("10,5 %", "des decks à Tampa", "Il gagne les défis", "que les autres évitent.")),
        (J, "C'est le poison des decks rapides : soixante pour cent de victoires contre Princesses aggro.", ("60 %", "contre Princesses aggro", "Le contre-choix", "face aux decks rapides.")),
        (P, "Mais il souffre contre Leviathan et contre Rétro. Et c'est ici qu'on trouve la liste la plus chère : deux cent quatre-vingt-dix-sept euros. L'autre version tourne autour de deux cent vingt.", ("221 €", "à 297 € selon la liste", "Pour toi si ton magasin", "joue beaucoup d'aggro.")),
    ),
    deck("Émeraude/Acier", "A", ("emeraude", "acier"), "Émeraude/Acier évasif",
        (J, "Voici maintenant le deck Émeraude et Acier, dans sa version insaisissable. Ses personnages passent au-dessus du plateau : presque personne ne peut les défier. Un au tour un, un au tour deux, et ainsi de suite.", ("1-2-3-4", "un personnage par tour", "Des insaisissables,", "très durs à défier.")),
        (J, "Au tour quatre, Elinor arrive. Avec trois personnages épuisés, elle blesse, elle marque et elle pioche, à chaque fin de tour.", ("Tour 4", "Elinor", "Un dommage, un Lore,", "une carte. À chaque tour.")),
        (P, "Le point faible, c'est justement la pioche. Si tu bannis Elinor et Mushu, le deck s'essouffle vite.", ("44 %", "contre Améthyste/Acier", "Sans Elinor ni Mushu,", "il tombe à court de cartes.")),
        (J, "Cent quarante-sept euros. C'est aussi le plus simple à prendre en main de cette liste. Pour un premier tournoi, il est très bien.", ("147 €", "la liste d'Anatidae", "Pour toi si tu prépares", "ton premier tournoi.")),
    ),
    deck("Princesses aggro", "A", ("ambre", "emeraude"), "Princesses aggro",
        (J, "Dernier deck du rang A : Princesses aggro, finaliste à Tampa. Pocahontas pose deux personnages pour le prix d'un, et tout le monde part à l'aventure.", ("6", "Lore au tour 3", "Sa meilleure sortie,", "si personne ne l'arrête.")),
        (J, "Il bat nettement Detectives, avec soixante-six pour cent de victoires.", ("66 %", "contre Detectives", "Le meilleur duel", "de toute cette vidéo.")),
        (P, "Mais il tombe à quarante pour cent contre les deux decks Acier. C'est un pari : regarde ce qui se joue chez toi avant de le choisir.", ("40 %", "contre les decks Acier", "Tout dépend", "de ton terrain.")),
        (J, "Il coûte cent trente euros. Pour toi si tu aimes gagner vite, et passer à la partie suivante.", ("130 €", "la liste de Pidgeypotpie", "Pour toi si tu aimes", "les parties courtes.")),
    ),
    deck("Rétro vert-violet", "B", ("emeraude", "amethyste"), "Rétro vert-violet",
        (J, "On arrive au rang B : des decks forts, mais exigeants. Le Rétro vert-violet transforme un personnage en un autre, plus gros, tour après tour. Un trois devient un cinq, puis un sept, puis un neuf.", ("3-5-7-9", "la chaîne du Rétro-fusil", "Un petit personnage", "devient Prince Philippe.")),
        (J, "Il bat Circle of Life, et il bat Leviathan. Mais Detectives et les decks rapides lui font mal.", ("58 %", "contre Circle of Life", "Et seulement 43 %", "contre Detectives.")),
        (P, "Cent quinze euros, et beaucoup d'entraînement. À Tampa, il en a placé vingt-quatre dans les deux cent cinquante premiers, mais aucun dans le top huit.", ("115 €", "la liste de jordenjorden", "Pour toi si tu comptes", "ne jouer que lui.")),
    ),
    deck("Leviathan Retro", "B", ("rubis", "emeraude"), "Leviathan Retro",
        (J, "Et le dernier, Leviathan Retro. Le combo le plus spectaculaire du format : Olaf arrive presque gratuitement, se transforme en Léviathan, et le plateau adverse disparaît.", ("10", "de force bannie d'un coup", "Olaf devient Léviathan,", "le plateau adverse disparaît.")),
        (P, "Et ce deck, il coûte seulement trente-huit euros ?", ("38 €", "la liste standard", "Le deck de tournoi", "le moins cher du site.")),
        (J, "Oui. Le moins cher des huit. Mais il est très polarisé : il bat Améthyste et Acier, et il s'effondre contre Detectives, avec trente-cinq pour cent de victoires.", ("35 %", "contre Detectives", "Et Detectives, c'est", "un adversaire sur sept.")),
        (P, "Pour s'amuser et apprendre sans se ruiner, difficile de faire mieux.", ("5,5 %", "des decks à Tampa", "Pour toi si tu aimes", "les combos.")),
    ),
    ("barres", {"titre": "Ce que coûte chaque deck", "chapitre": "Les prix comparés", "max": 230, "unite": " €", "lignes": [
        ("Leviathan Retro", "B", 38, "rubis"), ("Detectives", "S", 68, "saphir"), ("Rétro vert-violet", "B", 115, "emeraude"), ("Princesses aggro", "A", 130, "ambre"),
        ("Émeraude/Acier", "A", 147, "emeraude"), ("Circle of Life", "S", 181, "ambre"), ("Améthyste/Acier", "A", 221, "amethyste"), ("Ambre/Améthyste", "A", 223, "amethyste")]}, (
        (P, "Résumons les prix, avec la liste la moins chère de chaque deck. En dessous de soixante-dix euros, tu en as deux : Leviathan et Detectives.", 2),
        (P, "Entre cent quinze et cent cinquante euros, trois decks très jouables.", 5),
        (J, "Et au-dessus, trois decks qui gagnent des tournois. Mais Detectives en gagne aussi, pour bien moins cher : le prix ne fait pas le rang. Ces prix sont ceux de Cardmarket le vingt et un décembre, sans les frais de port.", 8),
    )),
    ("barres", {"titre": "Trois questions pour choisir", "chapitre": "Trois questions pour choisir", "hote": "zephyrine", "max": 1, "lignes": [
        ("Combien de soirs pour t'entraîner ?", "peu : Émeraude/Acier ou Detectives", None, "emeraude"), ("Que joue-t-on autour de toi ?", "beaucoup de Detectives : Princesses", None, "ambre"), ("Qu'est-ce qui t'amuse ?", "tu joueras mieux ce que tu aimes", None, "amethyste")]}, (
        (J, "Alors, lequel est pour toi ? Première question : combien de soirs peux-tu t'entraîner ? Si c'est peu, prends Émeraude et Acier, ou Detectives. Évite les deux decks Rétro.", 1),
        (P, "Deuxième question : qu'est-ce qu'on joue autour de toi ? Si ta boutique est pleine de Detectives, Princesses aggro devient un excellent choix. Si elle est pleine d'aggro, prends Améthyste et Acier.", 2),
        (J, "Et la troisième, la plus importante : qu'est-ce qui t'amuse ? Entre deux decks de cette liste, l'écart est souvent de deux ou trois points. Un deck que tu connais par cœur vaut plus que ça.", 3),
    )),
    ("gros", {"titre": "Il manque un point", "encres": ("ambre", "amethyste"), "chapitre": "Pour aller plus loin"}, (
        (J, "Toutes les listes, les guides et le plan de chaque duel sont gratuits, en français, sur dix-neuf lore point F R.", ("19", "lore.fr", "Listes, guides et duels,", "gratuits et en français.")),
        (P, "Et toi, tu joues quoi au chapitre quatorze ? Dis-le en commentaire, avec le deck que tu ne supportes plus de croiser.", ("?", "à toi", "Quel deck joues-tu", "au chapitre 14 ?")),
        (J, "Abonne-toi si tu veux la mise à jour après le prochain grand tournoi. Bonne partie, et surtout, trouve le vingtième point !", ("20", "le point qui manquait", "À bientôt,", "Illumineur.")),
    )),
]
