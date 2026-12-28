"""Les gardiens d'encre : huit petites souris, une par grand deck du chapitre (28/12/2026).

Personnages originaux, clin d'œil à la plus célèbre des souris sans la copier : pelage naturel, moustaches, jamais la tête noire aux deux disques, ni culotte rouge ni gants blancs.
Les deux encres du deck se lisent aux oreilles (une par encre) et sur l'accessoire, tiré de la decklist ; tout le reste est sobre. Deux dessins : les portraits en ombres chinoises, toujours de profil (ombre), et les souris de face avec leurs expressions, pour les scènes (gardien). SVG pur, sans filtre : pages, animations, films et images de partage.
Repère d'un gardien : (0, 0) au milieu du corps, sommet vers -78, pieds vers 56, largeur utile de -50 à 54.
"""
import math
import random

NUIT, OR, OR_CLAIR, CREME = "#120d24", "#c9a35a", "#f6dc9a", "#fff3dc"
# encre : (clair, base, ombre)
TEINTES = {
    "Ambre": ("#ffdf93", "#e79a26", "#8a4a0c"), "Améthyste": ("#dcb8fa", "#8748bd", "#3f1a66"), "Émeraude": ("#a9ecb9", "#2c8f55", "#0c4429"),
    "Rubis": ("#ffb0a6", "#cc2f48", "#6b0d24"), "Saphir": ("#a6dcfb", "#1f7fbd", "#0a3c66"), "Acier": ("#eef3f8", "#8b99a8", "#3c4956"),
}
# id : nom, deck (archétype de meta.json), encres, caractère, humeur du portrait, pose du portrait, qui elle est
GARDIENS = {
    "vigie": ("La Vigie", "detectives", ("Ambre", "Saphir"), "Rien n'échappe à sa loupe. Elle relève chaque indice, pioche une carte de plus, et referme le dossier.", "malin", (False, False), "souris détective"),
    "abysse": ("L'Abysse", "leviathan", ("Rubis", "Émeraude"), "Il attend au fond, sans un bruit. Quand il remonte, la table entière est emportée.", "colere", (False, False), "souris exploratrice des profondeurs"),
    "zenith": ("Le Zénith", "circle", ("Ambre", "Émeraude"), "Ce qui fane entre ses pattes refleurit. Une chanson, et ce qui dormait dans la défausse se relève.", "fier", (False, False), "souris des saisons"),
    "rafale": ("La Rafale", "green-steel", ("Émeraude", "Acier"), "Tu la vois passer, jamais s'arrêter. Le temps de lever les yeux, elle a déjà gagné deux Lore.", "clin", (False, False), "souris ailée"),
    "augure": ("L'Augure", "purple-steel", ("Améthyste", "Acier"), "Le jour, elle dort sur son grimoire. La nuit, elle a déjà lu la fin de la partie avant le premier tour.", "fier", (False, False), "souris au grimoire"),
    "muse": ("La Muse", "yurple", ("Ambre", "Améthyste"), "Sa voix allume les étoiles une à une. Personne ne remarque que la main se vide.", "chante", (False, False), "souris chanteuse"),
    "chronarque": ("Le Chronarque", "retro", ("Améthyste", "Émeraude"), "Il rejoue l'instant jusqu'à ce qu'il lui convienne. Ta meilleure carte ? Retournée dans ta main.", "malin", (False, False), "souris horlogère"),
    "regente": ("La Régente", "princesses", ("Ambre", "Émeraude"), "Elle ne court pas : on s'écarte. Au quatrième tour, la couronne est déjà posée.", "fier", (False, False), "souris couronnée"),
}


def polaire(r: float, a: float, cx: float = 0, cy: float = 0) -> tuple:
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def p(x: float, y: float) -> str:
    return f"{x:.1f} {y:.1f}"


def etoile(x: float, y: float, r: float, couleur: str = OR_CLAIR, opacite: float = 1) -> str:
    """Étoile à quatre branches : le motif du site."""
    k = r * .16
    return (f'<path d="M{p(x, y - r)}Q{p(x + k, y - k)} {p(x + r, y)}Q{p(x + k, y + k)} {p(x, y + r)}Q{p(x - k, y + k)} {p(x - r, y)}Q{p(x - k, y - k)} {p(x, y - r)}Z" '
            f'fill="{couleur}"{"" if opacite == 1 else f" opacity=\"{opacite}\""}/>')


# ---------- Outils de dessin ----------
def melange(c: str, d: str, k: float) -> str:
    """Couleur entre c et d (k = part de d)."""
    return "#" + "".join(f"{round(int(c[n:n + 2], 16) * (1 - k) + int(d[n:n + 2], 16) * k):02x}" for n in (1, 3, 5))


def forme(d: str, fond: str, t: float = 1.7) -> str:
    """Une pièce peinte : couleur, puis volume (lumière en haut à gauche, ombre en bas à droite). Contour teinté par gardien(), jamais noir."""
    trait = f'stroke="{NUIT}" stroke-width="{t * .8:.1f}" stroke-linejoin="round"'
    if fond.startswith("url(") and t > 1.3:
        return f'<path d="{d}" fill="{fond}" {trait}/><path d="{d}" fill="url(#om-{fond[7:-1]})"/>'
    return f'<path d="{d}" fill="{fond}" {trait}/>'


def ligne(d: str, couleur: str, t: float = 1.2, o: float = 1) -> str:
    return f'<path d="{d}" fill="none" stroke="{couleur}" stroke-width="{t}" stroke-linecap="round" stroke-linejoin="round"{"" if o == 1 else f" opacity=\"{o}\""}/>'


def miroir(s: str) -> str:
    """La pièce et son reflet."""
    return f'{s}<g transform="scale(-1 1)">{s}</g>'


# humeur : (coin intérieur, coin extérieur, hauteur de la paupière, bas de l'œil), en rayons d'œil
OEIL = {"fier": (.1, -.25, .95, 1.3), "malin": (.35, -.4, .62, 1.25), "clin": (.2, -.3, .95, 1.3), "colere": (.65, -.6, .3, 1.25), "triste": (-.55, .4, .8, 1.25), "surpris": (0, 0, 1.75, 1.75)}


def oeil(x: float, y: float, r: float, cote: int, humeur: str, iris: tuple, cle: str) -> str:
    """Un œil brillant. cote : -1 à gauche, 1 à droite. iris : (clair, base, ombre)."""
    if humeur in ("doux", "chante") or (humeur == "clin" and cote == 1):
        return ligne(f"M{p(x - r, y + r * .35)}Q{p(x, y - r * .95)} {p(x + r, y + r * .35)}", NUIT, 2.2)
    if humeur == "dort":
        return ligne(f"M{p(x - r, y)}Q{p(x, y + r * 1.1)} {p(x + r, y)}", NUIT, 2.2)
    dedans, dehors, haut, bas = OEIL[humeur]
    g, d = (dehors, dedans) if cote < 0 else (dedans, dehors)
    paupiere = f"M{p(x - r, y + g * r)}C{p(x - r * .8, y - haut * r)} {p(x + r * .8, y - haut * r)} {p(x + r, y + d * r)}"
    contour = f"{paupiere}C{p(x + r * .85, y + bas * r)} {p(x - r * .85, y + bas * r)} {p(x - r, y + g * r)}Z"
    k = .8 if humeur == "surpris" else 1
    sourcil = ""
    if humeur in ("colere", "triste", "surpris"):
        leve = {"colere": 1.15, "triste": 1.5, "surpris": 1.95}[humeur]
        sourcil = ligne(f"M{p(x - r * .9, y + g * r * .8 - r * leve)}L{p(x + r * .9, y + d * r * .8 - r * leve)}", NUIT, 1.7)
    return (f'<clipPath id="{cle}"><path d="{contour}"/></clipPath><g clip-path="url(#{cle})"><path d="{contour}" fill="#fffaf0"/><circle cx="{x:.1f}" cy="{y + r * .12:.1f}" r="{r * .86 * k:.1f}" fill="{iris[1]}"/>'
            f'<circle cx="{x:.1f}" cy="{y + r * .5:.1f}" r="{r * .5 * k:.1f}" fill="{iris[0]}"/><circle cx="{x:.1f}" cy="{y + r * .1:.1f}" r="{r * .48 * k:.1f}" fill="{NUIT}"/>'
            f'<circle cx="{x - r * .3:.1f}" cy="{y - r * .22:.1f}" r="{r * .27:.1f}" fill="#fff"/><circle cx="{x + r * .32:.1f}" cy="{y + r * .42:.1f}" r="{r * .13:.1f}" fill="#fff"/></g>{ligne(paupiere, NUIT, 2)}{sourcil}')


def bouche(x: float, y: float, l: float, humeur: str) -> str:
    if humeur in ("chante", "surpris"):
        return f'<ellipse cx="{x}" cy="{y + 1.6}" rx="{l * .42:.1f}" ry="{l * (.6 if humeur == "chante" else .5):.1f}" fill="#5a1230" stroke="{NUIT}" stroke-width="1.3"/>'
    creux = {"triste": -2.4, "colere": -2, "dort": .8, "fier": 1.8, "malin": 2.6}.get(humeur, 3)
    if humeur in ("malin", "clin"):                             # sourire en coin
        return ligne(f"M{p(x - l * .5, y + .6)}Q{p(x + l * .2, y + creux + 1)} {p(x + l, y - 1.2)}", NUIT, 1.5)
    return ligne(f"M{p(x - l, y)}Q{p(x, y + creux * 1.3)} {p(x + l, y)}", NUIT, 1.5)


def feuille(x: float, y: float, t: float, c: str, k: float = 1) -> str:
    return f'<g transform="translate({x} {y}) rotate({t}) scale({k})"><path d="M0 0Q6 -7 0 -15Q-6 -7 0 0Z" fill="{c}"/><path d="M0 -1V-12" stroke="#fff" stroke-width=".8" opacity=".5"/></g>'


def ailes(b: tuple, B: str, dx: float = 0, dy: float = 0, k: float = 1) -> str:
    """Deux ailes de plumes ; classe « aile » : elles battent dans les animations."""
    plumes = "".join(forme(d, B, t) for d, t in (("M8 30C38 34 60 12 64 -16C66 -32 68 -42 62 -54C50 -46 45 -34 44 -22Z", 1.6), ("M8 28C32 30 50 12 52 -12C53 -26 54 -36 49 -46C39 -38 34 -28 33 -14Z", 1.6), ("M6 26C24 24 38 10 38 -8C38 -18 39 -27 34 -35C26 -28 22 -18 21 -7Z", 1.6), ("M4 24C16 20 26 8 26 -4C26 -12 26 -18 22 -24C15 -18 12 -10 12 -2Z", 1.6)))
    nervures = ligne("M18 27C44 22 56 2 59 -36M16 24C36 18 45 2 46 -30M12 21C26 14 33 2 33 -20", b[0], 1.1, .75)
    une = f'<g class="aile">{plumes}{nervures}</g>'
    return f'<g transform="translate({dx} {dy}) scale({k})"><g transform="scale(-1 1)">{une}</g>{une}</g>'


# ---------- La famille : une même souris, huit caractères ----------
# pelage : (clair, base, ombre)
PELAGES = {"perle": ("#f1ece6", "#cfc7c0", "#8f8681"), "brun": ("#dcc0a2", "#b08c6b", "#6e5039"), "creme": ("#fffaf0", "#f0dfc4", "#b99a73"), "ardoise": ("#b9b5bf", "#85808f", "#4a4555")}


def patte(d: str, F: str) -> str:
    """Un bras : un trait épais et cerné, couleur du pelage."""
    return ligne(d, "#4a3a48", 10.4) + ligne(d, F, 8)


def cape(fond: str, doublure: str) -> str:
    return forme("M-14 -14C-30 2 -37 32 -36 54Q0 62 36 54C37 32 30 2 14 -14Z", fond) + f'<path d="M-24 53C-24 30 -18 8 -10 -8H10C18 8 24 30 24 53Q0 59 -24 53Z" fill="{doublure}"/>'


def vigie(a, b, A, B, F):                                       # Detectives : chapeau, loupe
    chapeau = forme("M-34 -52C-20 -60 20 -60 34 -52C22 -45 -22 -45 -34 -52Z", A) + forme("M-19 -54C-20 -70 -13 -77 -5 -74Q0 -71 5 -74C13 -77 20 -70 19 -54Q0 -49 -19 -54Z", A) + f'<path d="M-19.300 -59Q0 -54 19.300 -59L19 -54Q0 -49 -19 -54Z" fill="{b[1]}"/>'
    col = forme("M-15 -13L0 -4L15 -13L20 -2L7 8L0 0L-7 8L-20 -2Z", A, 1.5) + forme("M-3 0H3L5 18L0 24L-5 18Z", B, 1.2)
    loupe = ligne("M-31 17L-26 30", OR, 5) + f'<circle cx="-35" cy="5" r="12" fill="#fff" fill-opacity=".9" stroke="{OR}" stroke-width="3.400"/>' + ligne("M-42 3Q-40 -3 -34 -4", "#fff", 2)
    return "", col, chapeau, loupe


def abysse(a, b, A, B, F):                                      # Leviathan Retro : l'exploratrice des cités englouties
    lunettes = ligne("M-25 -47Q0 -56 25 -47", "#5a4030", 5) + "".join(f'<circle cx="{x}" cy="-54" r="8.500" fill="{b[0]}" stroke="{OR}" stroke-width="3"/>' + ligne(f"M{x - 4} -55q1 -4 4 -4", "#fff", 1.6) for x in (-10, 10))
    foulard = forme("M-18 -14Q0 -4 18 -14L20 -5Q0 7 -20 -5Z", A, 1.5) + forme("M8 -1L20 18L10 17L4 24L0 2Z", A, 1.4)
    cristal = f'<circle cx="-33" cy="6" r="17" fill="{b[0]}" opacity=".35"/>' + forme("M-33 -11L-26 0L-29 19H-37L-40 0Z", B, 1.4) + ligne("M-33 -11V19M-40 0H-26", b[0], 1, .8)
    return "", foulard, lunettes, cristal


def zenith(a, b, A, B, F):                                      # Circle of Life : ce qui fane refleurit
    couronne = "".join(feuille(x, y, t, b[1], .8) for x, y, t in ((-22, -48, -70), (-13, -54, -40), (0, -57, 0), (13, -54, 40), (22, -48, 70)))
    def fleur(x, y, r):
        return "".join(f'<circle cx="{polaire(r, k * 72 - 90, x, y)[0]:.1f}" cy="{polaire(r, k * 72 - 90, x, y)[1]:.1f}" r="{r * .78:.1f}" fill="{a[0]}" stroke="{a[1]}" stroke-width=".8"/>' for k in range(5)) + f'<circle cx="{x}" cy="{y}" r="{r * .6:.1f}" fill="{a[1]}"/>'
    tige = ligne("M-28 32C-32 18 -30 6 -34 -4", b[1], 2.4) + feuille(-30, 14, 60, b[1], .8) + fleur(-34, -9, 6)
    return "", "", couronne + fleur(-17, -52, 4) + fleur(0, -56, 5) + fleur(17, -52, 4), tige


def rafale(a, b, A, B, F):                                      # Émeraude/Acier évasif : on la voit passer
    echarpe = forme("M-18 -14Q0 -4 18 -14L20 -5Q0 7 -20 -5Z", A, 1.5) + forme("M14 -8C28 -12 34 0 50 -8C48 -1 47 3 51 8C36 14 28 2 14 1Z", A, 1.4)
    return ailes(b, B, 0, 2, .82), echarpe, "", ""


def augure(a, b, A, B, F):                                      # Améthyste/Acier : le grimoire et la lune
    lune = ligne("M-23 -49Q0 -58 23 -49", b[1], 2.6) + f'<path d="M5 -66A9 9 0 1 0 5 -50A7 7 0 1 1 5 -66Z" fill="{b[0]}" stroke="{b[2]}" stroke-width="1"/>'
    agrafe = forme("M-17 -14Q0 -5 17 -14L19 -6Q0 5 -19 -6Z", A, 1.4) + f'<circle cx="0" cy="-3" r="4" fill="{b[0]}" stroke="{b[2]}" stroke-width="1.100"/>'
    livre = forme("M-46 12L-24 17L-2 12V34L-24 39L-46 34Z", A, 1.5) + forme("M-43 9Q-33 7 -24 13Q-15 7 -5 9V30Q-15 28 -24 34Q-33 28 -43 30Z", "#fffaf0", 1) + ligne("M-24 13V34M-39 15q6 -1 11 2M-39 21q6 -1 11 2M-20 17q5 -3 11 -2M-20 23q5 -3 11 -2", a[1], 1, .7)
    return cape(A, b[1]), agrafe, lune, f'<g transform="translate(6 -13)">{livre}</g>'


def muse(a, b, A, B, F):                                        # Ambre/Améthyste : elle chante et la main se vide
    noeud = f'<g transform="translate(17 -56) rotate(24)">{forme("M0 0C-6 -9 -15 -9 -15 0C-15 9 -6 9 0 0C6 -9 15 -9 15 0C15 9 6 9 0 0Z", B, 1.3)}<circle r="3.400" fill="{a[1]}"/></g>'
    robe = forme("M-14 -10Q0 -3 14 -10C18 8 27 30 28 47Q0 57 -28 47C-27 30 -18 8 -14 -10Z", B) + ligne("M-28 44Q0 54 28 44", a[1], 2.4) + ligne("M-14 -9Q0 -2 14 -9", a[0], 2.4)
    lyre = ligne("M-42 -8C-48 8 -44 24 -34 26C-24 24 -20 8 -26 -8", OR, 3.6) + ligne("M-42 -3H-26", OR, 2.6) + ligne("M-38 -3V23M-34 -3V24M-30 -3V23", OR_CLAIR, 1)
    return "", robe, noeud, lyre


def chronarque(a, b, A, B, F):                                  # Rétro vert-violet : on rejoue l'instant
    gilet = forme("M-17 -10L0 10L17 -10C22 8 24 24 22 38Q0 47 -22 38C-24 24 -22 8 -17 -10Z", A) + "".join(f'<circle cx="0" cy="{y}" r="1.700" fill="{OR_CLAIR}"/>' for y in (18, 26, 34)) + forme("M0 -4L-12 -10V4ZM0 -4L12 -10V4Z", B, 1.2) + f'<circle cx="0" cy="-3.500" r="2.800" fill="{b[0]}"/>'
    monocle = f'<circle cx="10" cy="-37.500" r="8.600" fill="#fff" fill-opacity=".14" stroke="{OR}" stroke-width="2"/>' + ligne("M18 -34C25 -26 24 -12 18 2", OR, 1)
    montre = f'<circle cx="-35" cy="4" r="13" fill="#fffaf0" stroke="{OR}" stroke-width="3.200"/>' + ligne("M-35 -10v-4", OR, 4) + ligne("M-35 4V-4M-35 4L-29 7", NUIT, 1.8) + "".join(ligne(f"M{p(*polaire(9.5, t, -35, 4))}L{p(*polaire(8, t, -35, 4))}", a[1], 1.2) for t in range(0, 360, 90))
    return "", gilet, monocle, montre


def regente(a, b, A, B, F):                                     # Princesses aggro : la couronne au quatrième tour
    couronne = forme("M-15 -53L-18 -70L-8 -62L0 -76L8 -62L18 -70L15 -53Q0 -48 -15 -53Z", OR_CLAIR, 1.5) + f'<circle cx="0" cy="-58" r="2.800" fill="{b[1]}"/>'
    hermine = forme("M-19 -14Q0 -4 19 -14C25 -8 26 0 23 5Q0 15 -23 5C-26 0 -25 -8 -19 -14Z", "#fffaf0", 1.4) + "".join(ligne(f"M{x} {y}v3", NUIT, 1.6) for x, y in ((-15, -4), (-7, 3), (7, 3), (15, -4))) + f'<circle cx="0" cy="-3" r="3.600" fill="{b[1]}" stroke="{OR}" stroke-width="1.300"/>'
    sceptre = ligne("M-33 -8L-27 44", OR, 3) + f'<circle cx="-34" cy="-13" r="6" fill="{b[1]}" stroke="{OR}" stroke-width="1.800"/>' + etoile(-34, -22, 5, OR)
    return cape(A, b[1]), hermine, couronne, sceptre


SOURIS = {"vigie": (vigie, "brun"), "abysse": (abysse, "ardoise"), "zenith": (zenith, "creme"), "rafale": (rafale, "perle"), "augure": (augure, "ardoise"), "muse": (muse, "creme"), "chronarque": (chronarque, "brun"), "regente": (regente, "perle")}


def gardien(qui: str, ident: str, visages: list | None = None, bras: tuple = (False, False), objet: bool = True) -> str:
    """Un gardien en (0, 0). visages : [(classe, humeur)], le premier visible. ident : unique dans la page (dégradés). bras : un côté levé = la patte libre se lève. objet=False : pattes vides."""
    encres, humeur = GARDIENS[qui][2], GARDIENS[qui][4]
    a, b = TEINTES[encres[0]], TEINTES[encres[1]]
    dessin, pelage = SOURIS[qui]
    f = PELAGES[pelage]
    degrade = lambda nom, c, m: f'<linearGradient id="{nom}-{ident}" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{m}"/></linearGradient>'
    defs = degrade("a", melange(a[1], a[0], .3), melange(a[1], a[2], .3)) + degrade("b", melange(b[1], b[0], .3), melange(b[1], b[2], .3)) + degrade("f", f[0], f[1])
    A, B, F = (f"url(#{x}-{ident})" for x in "abf")
    derriere, tenue, coiffe, tenu = dessin(a, b, A, B, F)
    queue = ligne("M14 48C40 58 58 44 50 28C45 18 34 24 39 32", "#4a3a48", 6) + ligne("M14 48C40 58 58 44 50 28C45 18 34 24 39 32", melange(f[1], "#d99a94", .45), 3.8)
    # une oreille par encre : c'est là que se lit le deck
    oreilles = "".join(f'<circle cx="{x}" cy="-60" r="17.500" fill="{F}" stroke="{NUIT}" stroke-width="1.400"/><circle cx="{x * .98:.1f}" cy="-58.500" r="11.500" fill="{melange(t[1], f[0], .34)}"/>' for x, t in ((-25, a), (25, b)))
    corps = (miroir(forme("M-4 54C-6 48 -22 46 -24 54C-24 58 -6 58 -4 54Z", F, 1.5)) + forme("M0 -18C-16 -16 -25 14 -23 36C-21 52 -10 54 0 54C10 54 21 52 23 36C25 14 16 -16 0 -18Z", F)
             + f'<path d="M0 0C-9 4 -14 20 -13 34C-11 46 -5 49 0 49C5 49 11 46 13 34C14 20 9 4 0 0Z" fill="{f[0]}" opacity=".8"/>')
    leve = any(bras)
    libre = patte("M18 0C30 -2 36 -14 38 -26" if leve else "M17 0C26 8 27 18 20 27", f[1])
    tete = (forme("M0 -62C-18 -62 -29 -50 -28 -36C-27 -24 -12 -14 0 -13C12 -14 27 -24 28 -36C29 -50 18 -62 0 -62Z", F)
            + f'<path d="M0 -33C-10 -33 -16 -27 -14 -22C-10 -16 -4 -14 0 -14C4 -14 10 -16 14 -22C16 -27 10 -33 0 -33Z" fill="{f[0]}"/>'
            + miroir(ligne("M13 -24L31 -28M13 -21L31 -20", f[2], .9, .8)))

    def visage(h, k):
        return (oeil(-10, -38, 5.6, -1, h, ("#b98a5a", "#5a3a2a", "#2a1810"), k + "g") + oeil(10, -38, 5.6, 1, h, ("#b98a5a", "#5a3a2a", "#2a1810"), k + "d")
                + f'<path d="M-4.200 -29.500Q0 -32 4.200 -29.500Q3.200 -25 0 -24.500Q-3.200 -25 -4.200 -29.500Z" fill="#8e4a55"/><circle cx="-1.200" cy="-28.800" r="1" fill="#fff" opacity=".8"/>' + ligne("M0 -24.500V-22", "#4a3a48", 1.2) + bouche(0, -21.5, 5, h))
    faces = "".join(f'<g class="{c}"{"" if n == 0 else " opacity=\"0\""}>{visage(h, f"y{n}-{ident}")}</g>' for n, (c, h) in enumerate(visages or [("", humeur)]))
    bras_objet = patte("M-17 0C-25 4 -33 12 -36 21", f[1])
    poing = f'<circle cx="-36" cy="22" r="5.200" fill="{f[1]}" stroke="#4a3a48" stroke-width="1.300"/>'
    monocle = qui == "chronarque"                               # le monocle passe devant l'œil, les coiffes derrière les expressions
    s = f'{queue}{derriere}{corps}{tenue}{libre}{oreilles}{tete}{"" if monocle else coiffe}{faces}{coiffe if monocle else ""}'
    s += bras_objet + (f'<g transform="translate(-5 0)">{tenu}</g>' if objet else "") + poing
    for lettre, teinte in (("a", a[2]), ("b", b[2]), ("f", f[2])):   # contour dans la couleur de la pièce, jamais noir
        s = s.replace(f'fill="url(#{lettre}-{ident})" stroke="{NUIT}"', f'fill="url(#{lettre}-{ident})" stroke="{melange(teinte, NUIT, .4)}"')
    return f'<defs>{defs}</defs><ellipse cx="0" cy="56" rx="34" ry="4.500" fill="{NUIT}" opacity=".18"/>{s}'


# ---------- Les portraits : huit ombres chinoises, chacune dans son attitude ----------
OMBRE, PAPIER = "#1f1a42", "#fbf1dc"


def membre(points: list, largeurs: list, filet: bool = False, couleur: str = OMBRE) -> str:
    """Un membre effilé : une courbe qui passe par les points, avec une largeur à chacun. filet : un fin liseré clair, pour le détacher du corps."""
    pts = [points[0], *points, points[-1]]
    axe = []
    for n in range(len(points) - 1):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = pts[n:n + 4]
        for i in range(8 + (n == len(points) - 2)):
            t = i / 8
            f = lambda a, b, c, d: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            axe.append((f(ax, bx, cx, dx), f(ay, by, cy, dy), largeurs[n] + (largeurs[n + 1] - largeurs[n]) * t))
    g, d = [], []
    for i, (x, y, l) in enumerate(axe):
        (x0, y0, _), (x1, y1, _) = axe[max(0, i - 1)], axe[min(len(axe) - 1, i + 1)]
        k = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / k * l / 2, (x1 - x0) / k * l / 2
        g.append((x + nx, y + ny)); d.append((x - nx, y - ny))
    r0, r1 = largeurs[0] / 2, largeurs[-1] / 2
    chemin = f"M{'L'.join(p(*q) for q in g)}A{r1:.1f} {r1:.1f} 0 0 0 {p(*d[-1])}L{'L'.join(p(*q) for q in d[::-1])}A{r0:.1f} {r0:.1f} 0 0 0 {p(*g[0])}Z"
    return f'<path d="{chemin}" fill="{couleur}"{f" stroke=\"{PAPIER}\" stroke-width=\"1.300\"" if filet else ""}/>'


def tete(x: float, y: float, angle: float, a: str, b: str, coiffe: str = "", sens: int = 1, k: float = 1) -> str:
    """Tête de profil : museau pointu, moustaches, une oreille par encre. coiffe : posée derrière l'oreille proche."""
    oreille = lambda ex, ey, r, c, t: f'<g transform="translate({ex} {ey}) rotate({t})"><ellipse rx="{r}" ry="{r * 1.1:.1f}" fill="{OMBRE}" stroke="{PAPIER}" stroke-width="1.200"/><ellipse cx=".8" cy="1" rx="{r * .68:.1f}" ry="{r * .76:.1f}" fill="{c}"/></g>'
    return (f'<g transform="translate({x} {y}) scale({sens * k} {k}) rotate({angle})">{oreille(20, -17, 11.5, b, 34) if coiffe else oreille(10, -23, 12.5, b, 16)}'
            f'<path d="M-19 3C-20 -11 -8 -18 5 -16C16 -14 23 -5 31 3C34 6 33 10 29 11C22 13 16 18 5 18.500C-9 19 -18 15 -19 3Z" fill="{OMBRE}"/><circle cx="31.500" cy="5.500" r="2.700" fill="{OMBRE}"/>'
            f'<path d="M23 9L39 15M22 11L35 21M25 7L42 9" stroke="{OMBRE}" stroke-width=".8" stroke-linecap="round" opacity=".75"/>{coiffe}{oreille(-17, -14, 13.5, a, -34) if coiffe else oreille(-10, -20, 15.5, a, -14)}</g>')


def pied(x: float, y: float, l: float = 19, sens: int = 1) -> str:
    return f'<path d="M{x - 4 * sens} {y}C{x - 5 * sens} {y - 9} {x + 6 * sens} {y - 9} {x + l * sens} {y - 3}Q{x + (l + 2) * sens} {y} {x + (l - 2) * sens} {y}Z" fill="{OMBRE}"/>'


def plein(d: str, c: str, filet: bool = True) -> str:
    return f'<path d="{d}" fill="{c}"{f" stroke=\"{PAPIER}\" stroke-width=\"1.200\" stroke-linejoin=\"round\"" if filet else ""}/>'


def corolle(x: float, y: float, r: float, c: str, coeur: str) -> str:
    return "".join(f'<ellipse transform="rotate({k * 60} {x} {y})" cx="{x}" cy="{y - r * .8:.1f}" rx="{r * .42:.1f}" ry="{r * .72:.1f}" fill="{c}"/>' for k in range(6)) + f'<circle cx="{x}" cy="{y}" r="{r * .34:.1f}" fill="{coeur}"/>'


def ombre(qui: str, a: str, b: str) -> str:
    """La silhouette du gardien, dans l'arche de 220 × 262 ; sol à 224. a, b : ses deux encres."""
    if qui == "vigie":                                          # penchée, elle remonte la piste
        return (membre([(66, 176), (40, 182), (28, 160), (38, 140), (30, 126)], [7, 5.5, 4, 3, 1.6]) + membre([(78, 178), (64, 198), (66, 220)], [20, 12, 7]) + pied(66, 224)
                + membre([(112, 142), (134, 160), (140, 176)], [11, 8, 6]) + membre([(122, 128), (100, 140), (78, 172)], [22, 34, 40])
                + membre([(84, 178), (104, 196), (98, 220)], [26, 14, 7.5], True) + pied(98, 224)
                + tete(134, 114, 14, a, b, plein("M-10 -13C-12 -36 -5 -43 2 -38C9 -43 15 -35 13 -13Z", OMBRE) + plein("M-10.300 -21C-3 -24 7 -24 13.300 -21L13 -12H-10Z", OR, False) + plein("M-20 -11C-8 -17 12 -17 25 -9C10 -8 -6 -8 -20 -11Z", OMBRE))
                + f'<circle cx="172" cy="184" r="17" fill="{a}" fill-opacity=".22" stroke="{OMBRE}" stroke-width="4"/><path d="M161 178Q165 171 172 171" fill="none" stroke="#fff" stroke-width="2.400" stroke-linecap="round"/>' + membre([(158, 193), (142, 203)], [5, 6])
                + membre([(114, 138), (120, 170), (145, 200)], [14, 10, 7], True))
    if qui == "abysse":                                         # debout sur un rocher, elle éclaire le fond
        return (f'<path d="M58 226C64 208 82 202 100 204C124 200 146 208 156 226Z" fill="{OMBRE}"/><circle cx="168" cy="96" r="30" fill="{b}" opacity=".15"/>'
                + membre([(94, 178), (66, 190), (46, 176), (52, 158), (42, 146)], [7, 5.5, 4, 3, 1.6]) + membre([(96, 170), (84, 188), (82, 204)], [18, 11, 7]) + pied(82, 207, 17)
                + membre([(112, 126), (104, 150), (102, 174)], [22, 32, 34]) + membre([(108, 172), (122, 186), (118, 202)], [22, 12, 7.5], True) + pied(118, 206, 17)
                + membre([(104, 134), (90, 150), (100, 164)], [11, 8, 6], True) + tete(116, 102, -14, a, b)
                + plein("M98 118C108 126 122 126 130 118L131 127C120 135 106 135 96 127Z", a) + plein("M100 122C84 118 74 130 56 122C60 130 60 134 54 140C72 146 86 134 101 131Z", a)
                + plein("M168 76L178 91L172 118H163L158 91Z", b) + f'<path d="M168 76V118M158 91H178" stroke="#fff" stroke-width="1" opacity=".6"/>' + membre([(116, 134), (142, 140), (164, 122)], [14, 9.500, 7], True))
    if qui == "zenith":                                         # assise, elle respire la fleur qui revient
        return (membre([(74, 210), (46, 216), (30, 196), (42, 176), (34, 156)], [8, 6, 4.5, 3.4, 2]) + corolle(33, 147, 10, a, PAPIER)
                + membre([(108, 142), (92, 166), (88, 198)], [22, 38, 54]) + membre([(92, 204), (124, 190), (128, 216)], [36, 24, 9], True) + pied(126, 224, 22)
                + tete(118, 118, 10, a, b) + f'<path d="M152 222C160 196 150 172 164 142" fill="none" stroke="{b}" stroke-width="3" stroke-linecap="round"/>' + plein("M156 186C168 182 176 172 176 162C164 164 156 172 156 186Z", b) + plein("M154 200C142 196 136 188 136 178C148 182 154 190 154 200Z", b) + corolle(165, 136, 15, a, OMBRE)
                + membre([(106, 148), (118, 172), (150, 168)], [14, 10, 6.5], True))
    if qui == "rafale":                                         # en plein saut
        return (membre([(66, 156), (42, 166), (26, 150), (34, 132), (22, 122)], [8, 6, 4.5, 3, 1.6]) + membre([(76, 154), (56, 178), (32, 186)], [22, 12, 6]) + membre([(34, 186), (20, 196)], [6, 4])
                + "".join(membre([(112, 132), (112 + l * .55 * math.cos(math.radians(t + 9)), 132 + l * .55 * math.sin(math.radians(t + 9))), polaire(l, t, 112, 132)], [7, 13, 3], True, b) for l, t in ((44, -166), (58, -155), (72, -144), (84, -133), (92, -122)))
                + membre([(124, 126), (102, 140), (74, 154)], [22, 32, 32]) + membre([(80, 156), (84, 184), (60, 202)], [26, 13, 7], True) + membre([(62, 201), (46, 208)], [6.500, 4.500])
                + tete(140, 114, -6, a, b) + plein("M118 124C126 134 138 136 146 132L145 141C134 145 120 142 112 132Z", a) + plein("M116 126C100 124 98 112 82 116C86 122 85 126 80 130C94 136 104 134 114 135Z", a)
                + membre([(126, 138), (152, 146), (178, 134)], [13, 8, 5.500], True) + f'<ellipse cx="96" cy="226" rx="44" ry="3.500" fill="{OMBRE}" opacity=".16"/>')
    if qui == "augure":                                         # sur ses livres, elle lit la fin de la partie
        livres = plein("M50 212H146Q150 219 146 226H50Q45 219 50 212Z", OMBRE) + plein("M58 198H138Q142 205 138 212H58Q53 205 58 198Z", b) + f'<path d="M62 202H134M62 208H134" stroke="{PAPIER}" stroke-width="1.200" opacity=".8"/><path d="M54 216H142M54 222H142" stroke="{PAPIER}" stroke-width="1" opacity=".5"/>'
        return (livres + membre([(74, 194), (48, 204), (34, 190), (40, 172), (30, 160)], [7, 5.5, 4, 3, 1.6]) + membre([(110, 128), (96, 150), (92, 182)], [22, 36, 46])
                + plein("M100 118C78 128 64 160 62 198H104C98 170 104 142 118 126Z", a) + membre([(96, 188), (134, 178), (138, 200)], [26, 20, 8], True) + pied(136, 212, 20)
                + tete(118, 104, 20, a, b) + plein("M148 142C158 136 168 136 178 142V168C168 162 158 162 148 168C142 160 134 158 126 160L124 136C134 134 142 136 148 142Z", PAPIER) + f'<path d="M148 142C158 136 168 136 178 142V168C168 162 158 162 148 168C142 160 134 158 126 160L124 136C134 134 142 136 148 142ZM148 142V168" fill="none" stroke="{OMBRE}" stroke-width="2.600" stroke-linejoin="round"/>'
                + membre([(108, 138), (116, 164), (146, 169)], [14, 10, 6.500], True) + f'<path d="M172 54A15 15 0 1 0 186 76A12.500 12.500 0 1 1 172 54Z" fill="{b}"/>')
    if qui == "muse":                                           # tête levée, elle tient la note
        note = lambda x, y, k, c: f'<g transform="translate({x} {y}) scale({k})"><ellipse rx="5" ry="3.800" transform="rotate(-20)" fill="{c}"/><path d="M4.300 -1V-19Q11 -16 11 -8" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/></g>'
        return (membre([(76, 206), (50, 214), (32, 198), (40, 180), (28, 170)], [7, 5.5, 4, 3, 1.6]) + pied(88, 226) + pied(112, 226) + membre([(110, 134), (128, 120), (146, 126), (160, 114)], [12, 9, 7, 5])
                + membre([(102, 118), (100, 136), (98, 154)], [18, 25, 22]) + plein("M88 140C94 146 106 146 112 140C114 162 126 194 138 218C118 226 78 226 58 218C74 196 86 164 88 140Z", b) + f'<path d="M60 213C80 221 116 221 136 213" fill="none" stroke="{a}" stroke-width="2.600"/><path d="M92 156C90 178 84 198 76 214M106 156C108 178 114 198 120 214" fill="none" stroke="{PAPIER}" stroke-width="1" opacity=".45"/>'
                + tete(106, 98, -30, a, b) + membre([(98, 134), (84, 154), (104, 166)], [13, 9, 6], True) + note(164, 82, 1.2, a) + note(184, 106, .9, b) + note(150, 52, .8, b))
    if qui == "chronarque":                                     # accoudée à sa montre, elle a tout son temps
        montre = (f'<path d="M150 134v-12" stroke="{OMBRE}" stroke-width="8"/><circle cx="150" cy="114" r="7" fill="none" stroke="{OMBRE}" stroke-width="3.200"/><circle cx="150" cy="180" r="44" fill="{OMBRE}"/><circle cx="150" cy="180" r="37" fill="{PAPIER}"/><circle cx="150" cy="180" r="37" fill="{a}" opacity=".14"/>'
                  + "".join(f'<path d="M{p(*polaire(33, t, 150, 180))}L{p(*polaire(28 if t % 90 else 25, t, 150, 180))}" stroke="{a}" stroke-width="{1.6 if t % 90 else 3}" stroke-linecap="round"/>' for t in range(0, 360, 30)) + f'<path d="M150 180V158M150 180L166 188" stroke="{OMBRE}" stroke-width="3.200" stroke-linecap="round"/><circle cx="150" cy="180" r="3.400" fill="{b}"/>')
        return (membre([(62, 184), (36, 196), (22, 180), (30, 162), (20, 150)], [7, 5.5, 4, 3, 1.6]) + montre + membre([(74, 184), (90, 204), (84, 220)], [18, 11, 7]) + pied(86, 226)
                + membre([(90, 122), (76, 148), (70, 180)], [20, 32, 34]) + membre([(66, 184), (58, 206), (64, 220)], [22, 12, 7.5], True) + pied(62, 226) + tete(98, 98, 4, a, b)
                + plein("M94 120L82 112L82 129ZM94 120L107 114L105 131Z", b) + membre([(88, 130), (108, 146), (126, 138)], [14, 10, 7], True))
    # la régente : elle ne court pas, on s'écarte
    return (membre([(74, 206), (46, 216), (28, 206), (26, 190)], [6, 5, 3.6, 1.6]) + pied(92, 226) + pied(116, 226) + membre([(108, 116), (106, 140), (104, 170)], [18, 27, 28]) + f'<path d="M90 160H118C120 184 126 206 136 224H76Z" fill="{OMBRE}"/>'
            + plein("M100 108C80 122 70 170 34 224H98C90 190 92 140 114 116Z", a) + f'<path d="M94 126C84 160 74 194 56 222M99 130C92 164 86 196 78 222" fill="none" stroke="{PAPIER}" stroke-width="1" opacity=".5"/>'
            + tete(114, 90, -6, a, b, plein("M-10 -13L-14 -33L-5 -25L1 -40L7 -25L16 -33L13 -13Q1 -18 -10 -13Z", OR) + f'<circle cx="1.500" cy="-20" r="2.600" fill="{b}"/>')
            + f'<path d="M166 222V104" stroke="{OMBRE}" stroke-width="3.400" stroke-linecap="round"/>' + plein("M166 78L175 91L166 106L157 91Z", b) + membre([(110, 126), (134, 148), (164, 140)], [14, 10, 7], True))


def portrait(qui: str) -> str:
    """Portrait : la silhouette de la souris (ombre) sur un parchemin uni, sous une étoile filante."""
    nom, _, encres, *_, espece = GARDIENS[qui]
    a, b = TEINTES[encres[0]][1], TEINTES[encres[1]][1]
    i = "p-" + qui
    gauche = ' transform="translate(220 0) scale(-1 1)"' if qui in ("abysse", "augure", "muse") else ""   # l'étoile laisse la place à ce que la souris tient
    arche = "M14 246V104C14 50 54 14 110 14C166 14 206 50 206 104V246Z"
    return (f'<svg viewBox="0 0 220 262" role="img" aria-label="{nom}, {espece}, aux encres {encres[0]} et {encres[1]}"><defs><clipPath id="ar-{i}"><path d="{arche}"/></clipPath>'
            f'<linearGradient id="fo-{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#f1e2c6"/></linearGradient>'
            f'<linearGradient id="fi-{i}"><stop offset="0" stop-color="{OR}" stop-opacity="0"/><stop offset="1" stop-color="{OR}"/></linearGradient></defs>'
            f'<path d="{arche}" fill="url(#fo-{i})"/><g clip-path="url(#ar-{i})"><path d="M14 224Q110 212 206 224V246H14Z" fill="#e6d3b1"/><path d="M14 241H110V246H14Z" fill="{a}"/><path d="M110 241H206V246H110Z" fill="{b}"/></g>'
            f'<g{gauche}><path d="M40 112C44 60 84 32 128 34C148 35 162 42 172 52" fill="none" stroke="url(#fi-{i})" stroke-width="1.800" stroke-linecap="round"/>{etoile(174, 54, 9, OR)}</g>'
            f'{ombre(qui, a, b)}'
            f'<path d="{arche}" fill="none" stroke="{OR}" stroke-width="2"/></svg>')


# ---------- Le décor : la nuit d'encre, son observatoire et ses six aurores ----------
AURORES = ("#f2b441", "#a765dc", "#3fb06d", "#e0485f", "#3b9bdc", "#a9b7c6")


def observatoire(x: float, sol: float, k: float = 1) -> str:
    """L'observatoire des Illumineurs, en silhouette : tours à toits pointus, coupole et sa lunette, fenêtres allumées. Bâtiment inventé pour ce site."""
    ombre, fil = "#150f2b", "#c9a35a"
    tours = ((-84, 20, 46, 26), (-50, 24, 84, 40), (50, 24, 104, 50), (80, 18, 58, 28))      # x, largeur, hauteur du mur, hauteur du toit
    murs = "".join(f'<path d="M{tx - w / 2} 0V-{m}H{tx - w / 2 - 3}L{tx} -{m + t}L{tx + w / 2 + 3} -{m}H{tx + w / 2}V0Z" fill="{ombre}"/><path d="M{tx - w / 2 - 3} -{m}L{tx} -{m + t}L{tx + w / 2 + 3} -{m}" fill="none" stroke="{fil}" stroke-width="1.1" opacity=".65"/>'
                   f'<path d="M{tx} -{m + t}v-12l9 3.4l-9 3.4" fill="{fil}" stroke="{fil}" stroke-width=".9"/>' for tx, w, m, t in tours)
    fenetres = "".join(f'<path d="M{fx - 2.5} -{fy}v-6a2.5 2.5 0 0 1 5 0v6z" fill="#ffd98a"/>' for fx, fy in ((-84, 28), (-50, 34), (-50, 62), (-20, 16), (0, 16), (20, 16), (50, 40), (50, 64), (50, 86), (80, 36)))
    return (f'<g transform="translate({x} {sol}) scale({k})"><path d="M-104 0V-22H104V0Z" fill="{ombre}"/>{murs}<path d="M-34 0V-40a34 34 0 0 1 68 0V0Z" fill="{ombre}"/><path d="M-34 -40a34 34 0 0 1 68 0M-34 -36h68" fill="none" stroke="{fil}" stroke-width="1.2" opacity=".8"/>'
            f'<path d="M-9 -66L4 -61L22 -100L12 -104Z" fill="#33285c" stroke="{fil}" stroke-width="1"/>{fenetres}</g>')


def nuit(ident: str, l: float, h: float, sol: float, tour: tuple | None = None, voiles: float = .22, table: bool = True) -> str:
    """Ciel étoilé, aurores aux six encres, collines, sol. tour : (x, échelle) de l'observatoire. sol : hauteur de l'horizon."""
    r = random.Random(19)
    etoiles = "".join(f'<circle cx="{r.uniform(0, l):.0f}" cy="{r.uniform(0, sol * .85):.0f}" r="{r.choice((.7, .9, 1.3, 1.7)) * h / 400:.1f}" fill="#fff" opacity="{r.uniform(.35, .95):.2f}"/>' for _ in range(int(46 + l / 30)))
    rubans = []
    for i, c in enumerate(AURORES):                             # voiles verticaux, fondus vers le haut
        x, larg = l * (.04 + i * .165), l * .2
        rubans.append(f'<linearGradient id="v{i}-{ident}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset=".35" stop-color="{c}" stop-opacity="{voiles}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
                      f'<path d="M{x:.0f} {sol}C{x + larg * .5:.0f} {sol * .7:.0f} {x - larg * .3:.0f} {sol * .4:.0f} {x + larg * .4:.0f} 0H{x + larg * 1.3:.0f}C{x + larg * .7:.0f} {sol * .4:.0f} {x + larg * 1.6:.0f} {sol * .7:.0f} {x + larg:.0f} {sol}Z" fill="url(#v{i}-{ident})"/>')
    loin = f"M0 {sol}Q{l * .18} {sol - h * .13} {l * .4} {sol - h * .03}T{l * .74} {sol - h * .05}T{l} {sol - h * .08}V{h}H0Z"
    pres = f"M0 {sol + h * .06}Q{l * .25} {sol - h * .02} {l * .5} {sol + h * .05}T{l} {sol + h * .02}V{h}H0Z"
    fin = (f'<linearGradient id="so-{ident}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d2148"/><stop offset="1" stop-color="#150f2b"/></linearGradient><path d="{pres}" fill="url(#so-{ident})"/>'
           f'<path d="M0 {sol + h * .06}Q{l * .25} {sol - h * .02} {l * .5} {sol + h * .05}T{l} {sol + h * .02}" fill="none" stroke="#c9a35a" stroke-width="{h / 260:.1f}" opacity=".7"/>') if table else ""
    return (f'<linearGradient id="ci-{ident}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#130d2a"/><stop offset=".6" stop-color="#33215c"/><stop offset="1" stop-color="#6d3a6c"/></linearGradient>'
            f'<rect width="{l}" height="{h}" fill="url(#ci-{ident})"/>{"".join(rubans)}{etoiles}<path d="{loin}" fill="#231940"/>{observatoire(tour[0], sol - h * .02, tour[1]) if tour else ""}{fin}')
