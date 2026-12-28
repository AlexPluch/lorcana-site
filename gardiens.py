"""Les gardiens d'encre : huit petites souris, une par grand deck du chapitre (28/12/2026).

Personnages originaux, clin d'œil à la plus célèbre des souris sans la copier : pelage naturel, moustaches, jamais la tête noire aux deux disques, ni culotte rouge ni gants blancs.
Les deux encres du deck se lisent aux oreilles (une par encre) et sur l'accessoire, tiré de la decklist ; tout le reste est sobre. Les souris jouent les scènes de l'Atelier (strips, animations, films) ; ailleurs, chaque deck a son emblème (emblemes.py). SVG pur, sans filtre.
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
    "chronarque": ("Le Chronarque", "retro", ("Émeraude", "Améthyste"), "Il rejoue l'instant jusqu'à ce qu'il lui convienne. Ta meilleure carte ? Retournée dans ta main.", "malin", (False, False), "souris horlogère"),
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


# ---------- Le portrait, pour la galerie de l'Atelier ----------
def portrait(qui: str) -> str:
    """Portrait : la souris sur un parchemin uni, sous une étoile filante. Les deux encres ne reviennent qu'en bas du cadre, d'un trait."""
    nom, _, encres, _, humeur, pose, espece = GARDIENS[qui]
    a, b = TEINTES[encres[0]][1], TEINTES[encres[1]][1]
    i = "p-" + qui
    arche = "M14 246V104C14 50 54 14 110 14C166 14 206 50 206 104V246Z"
    return (f'<svg viewBox="0 0 220 262" role="img" aria-label="{nom}, {espece}, aux encres {encres[0]} et {encres[1]}"><defs><clipPath id="ar-{i}"><path d="{arche}"/></clipPath>'
            f'<linearGradient id="fo-{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#f1e2c6"/></linearGradient>'
            f'<linearGradient id="fi-{i}"><stop offset="0" stop-color="{OR}" stop-opacity="0"/><stop offset="1" stop-color="{OR}"/></linearGradient></defs>'
            f'<path d="{arche}" fill="url(#fo-{i})"/><g clip-path="url(#ar-{i})"><path d="M14 224Q110 212 206 224V246H14Z" fill="#e6d3b1"/><path d="M14 241H110V246H14Z" fill="{a}"/><path d="M110 241H206V246H110Z" fill="{b}"/></g>'
            f'<path d="M40 112C44 60 84 32 128 34C148 35 162 42 172 52" fill="none" stroke="url(#fi-{i})" stroke-width="1.800" stroke-linecap="round"/>{etoile(174, 54, 9, OR)}'
            f'<g transform="translate(110 153) scale(1.28)">{gardien(qui, i, [("", humeur)], pose)}</g>'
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
