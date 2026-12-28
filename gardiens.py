"""Les gardiens d'encre : une créature magique par grand deck du chapitre, aux deux encres de ce deck (28/12/2026).

Créatures originales, nées des thèmes des decklists (enquête, machine engloutie, gargouilles, cour royale…) : aucun personnage ni visuel Disney. Chacune a sa silhouette, son visage et neuf humeurs.
Dessin en SVG pur (dégradés, sans filtre) : le même code sert aux pages, aux animations, aux films et aux images de partage.
Repère d'un gardien : (0, 0) au milieu du corps, sommet vers -90, pieds vers 56, largeur utile de -66 à 66.
"""
import math
import random

NUIT, OR, OR_CLAIR, CREME = "#120d24", "#c9a35a", "#f6dc9a", "#fff3dc"
# encre : (clair, base, ombre)
TEINTES = {
    "Ambre": ("#ffdf93", "#e79a26", "#8a4a0c"), "Améthyste": ("#dcb8fa", "#8748bd", "#3f1a66"), "Émeraude": ("#a9ecb9", "#2c8f55", "#0c4429"),
    "Rubis": ("#ffb0a6", "#cc2f48", "#6b0d24"), "Saphir": ("#a6dcfb", "#1f7fbd", "#0a3c66"), "Acier": ("#eef3f8", "#8b99a8", "#3c4956"),
}
# id : nom, deck (archétype de meta.json), encres, caractère, humeur du portrait, pose du portrait, créature
GARDIENS = {
    "vigie": ("La Vigie", "detectives", ("Ambre", "Saphir"), "Rien n'échappe à sa loupe. Elle relève chaque indice, pioche une carte de plus, et referme le dossier.", "malin", (False, False), "ratonne laveuse détective"),
    "abysse": ("L'Abysse", "leviathan", ("Rubis", "Émeraude"), "Il attend au fond, sans un bruit. Quand il remonte, la table entière est emportée.", "colere", (False, False), "dragon-machine des profondeurs"),
    "zenith": ("Le Zénith", "circle", ("Ambre", "Émeraude"), "D'un côté ses bois fleurissent, de l'autre ils brûlent. Une chanson, et ce qui dormait dans la défausse se relève.", "fier", (False, False), "cerf de la vie et de la mort"),
    "rafale": ("La Rafale", "green-steel", ("Émeraude", "Acier"), "Tu la vois passer, jamais s'arrêter. Le temps de lever les yeux, elle a déjà gagné deux Lore.", "clin", (False, False), "hase aux ailes d'acier"),
    "augure": ("L'Augure", "purple-steel", ("Améthyste", "Acier"), "Statue le jour, lectrice la nuit. Elle a lu la fin de la partie avant le premier tour.", "fier", (False, False), "chouette-gargouille"),
    "muse": ("La Muse", "yurple", ("Ambre", "Améthyste"), "Sa voix allume les étoiles une à une. Personne ne remarque que la main se vide.", "chante", (False, False), "lionne à crinière de flammes"),
    "chronarque": ("Le Chronarque", "retro", ("Améthyste", "Émeraude"), "Il rejoue l'instant jusqu'à ce qu'il lui convienne. Ta meilleure carte ? Retournée dans ta main.", "malin", (False, False), "tortue gardienne du temps"),
    "regente": ("La Régente", "princesses", ("Ambre", "Émeraude"), "Elle ne court pas : on s'écarte. Au quatrième tour, la couronne est déjà posée.", "fier", (False, False), "paon de la cour"),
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


def tube(d: str, l: float, fond: str, anneaux: str = "") -> str:
    """Un cou ou un corps de serpent : un trait épais, cerné, avec des anneaux."""
    return ligne(d, NUIT, l + 3.4) + ligne(d, fond, l) + (f'<path d="{d}" fill="none" stroke="{anneaux}" stroke-width="{l - 1}" stroke-dasharray="1.3 6.2" opacity=".35"/>' if anneaux else "")


def miroir(s: str) -> str:
    """La pièce et son reflet."""
    return f'{s}<g transform="scale(-1 1)">{s}</g>'


def lueur(x: float, y: float, r: float, ident: str) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lu-{ident})"/>'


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


def flamme(x: float, y: float, k: float, c: tuple) -> str:
    """Une flamme d'encre ; c : teintes."""
    return (f'<g transform="translate({x} {y}) scale({k})"><circle cx="0" cy="-3" r="13" fill="{c[0]}" opacity=".2"/><path d="M1 -17C2 -9 10 -7 8 1C7 7 -7 8 -8 1C-9 -4 -4 -6 -4 -11C-1 -9 1 -12 1 -17Z" fill="{c[1]}"/>'
            f'<path d="M1 -9C2 -4 6 -3 5 1C4 5 -4 5 -5 1C-5 -2 -1 -4 1 -9Z" fill="{c[0]}"/><ellipse cx="0" cy="1.500" rx="2" ry="2.200" fill="#fff"/></g>')


def feuille(x: float, y: float, t: float, c: str, k: float = 1) -> str:
    return f'<g transform="translate({x} {y}) rotate({t}) scale({k})"><path d="M0 0Q6 -7 0 -15Q-6 -7 0 0Z" fill="{c}"/><path d="M0 -1V-12" stroke="#fff" stroke-width=".8" opacity=".5"/></g>'


def ailes(b: tuple, B: str, dx: float = 0, dy: float = 0, k: float = 1) -> str:
    """Deux ailes de plumes ; classe « aile » : elles battent dans les animations."""
    plumes = "".join(forme(d, B, t) for d, t in (("M8 30C38 34 60 12 64 -16C66 -32 68 -42 62 -54C50 -46 45 -34 44 -22Z", 1.6), ("M8 28C32 30 50 12 52 -12C53 -26 54 -36 49 -46C39 -38 34 -28 33 -14Z", 1.6), ("M6 26C24 24 38 10 38 -8C38 -18 39 -27 34 -35C26 -28 22 -18 21 -7Z", 1.6), ("M4 24C16 20 26 8 26 -4C26 -12 26 -18 22 -24C15 -18 12 -10 12 -2Z", 1.6)))
    nervures = ligne("M18 27C44 22 56 2 59 -36M16 24C36 18 45 2 46 -30M12 21C26 14 33 2 33 -20", b[0], 1.1, .75)
    une = f'<g class="aile">{plumes}{nervures}</g>'
    return f'<g transform="translate({dx} {dy}) scale({k})"><g transform="scale(-1 1)">{une}</g>{une}</g>'


# ---------- Les huit créatures : (derrière, corps, visage(humeur, clé), devant) ----------
# a, b : teintes des deux encres ; A, B, C : dégradés (première encre, seconde, crème)
def vigie(i, a, b, A, B, C):                                    # decklist : détectives, indices, loupe, dossier
    queue = (forme("M10 50C42 62 70 40 64 8C61 -8 66 -22 56 -36C38 -32 29 -12 32 8C35 24 26 34 8 34Z", A) + "".join(forme(d, B, 1.5) for d in ("M56 -36C48 -34 42 -29 38 -22C44 -17 54 -16 62 -20C62 -26 60 -32 56 -36Z", "M32 -8C40 -3 52 -2 62 -6C61 0 63 4 64 8C54 12 42 11 32 6C31 1 31 -4 32 -8Z", "M33 21C42 25 54 26 63 21C61 29 57 36 51 41C42 40 34 37 29 32C32 29 33 25 33 21Z")))
    corps = (queue + forme("M-21 55C-31 32 -22 -2 0 -8C22 -2 31 32 21 55C9 60 -9 60 -21 55Z", A) + forme("M0 -4C-15 2 -14 16 -11 26C-8 36 -4 40 0 42C4 40 8 36 11 26C14 16 15 2 0 -4Z", C, 1.4)
             + miroir(forme("M-2 57C-4 46 -2 34 -7 28C-15 30 -18 44 -17 57Z", A, 1.4) + forme("M-1.500 58C-1 52 -3 47 -9 47C-16 47 -19 52 -18 58Z", B, 1.4) + ligne("M-12 53v4M-7 53v4", NUIT, 1, .5))
             + miroir(forme("M0 9C-8 4 -16 -2 -19 -8C-26 -2 -30 8 -28 20C-20 22 -8 18 0 9Z", B, 1.6)) + forme("M-4 7L4 7L2.500 12L6 27L0 33L-6 27L-2.500 12Z", OR, 1.2) + ligne("M-26 17C-18 18 -8 15 0 9C8 15 18 18 26 17", OR_CLAIR, 1.2, .8)
             + miroir(forme("M-27 -35C-39 -48 -38 -66 -27 -68C-17 -68 -9 -60 -8 -50Z", A) + forme("M-26 -42C-33 -51 -32 -61 -26 -62C-20 -62 -15 -57 -13 -51Z", B, 1.1))
             + forme("M0 -5C-7 -6 -11 -12 -19 -15C-26 -16 -32 -18 -37 -16C-33 -22 -34 -28 -31 -37C-25 -50 -12 -54 0 -54C12 -54 25 -50 31 -37C34 -28 33 -22 37 -16C32 -18 26 -16 19 -15C11 -12 7 -6 0 -5Z", A)
             + forme("M0 -5C-7 -6 -11 -12 -19 -15C-26 -16 -32 -18 -37 -16C-34 -20 -33 -24 -33 -28C-24 -38 -8 -38 0 -26C8 -38 24 -38 33 -28C33 -24 34 -20 37 -16C32 -18 26 -16 19 -15C11 -12 7 -6 0 -5Z", C, 1.4)
             + miroir(f'<path d="M-3 -27C-9 -38 -25 -39 -31 -26C-29 -17 -18 -17 -11 -20C-6 -22 -3 -24 -3 -27Z" fill="{b[2]}"/><path d="M-5 -28C-11 -36 -24 -37 -29 -27" fill="none" stroke="{b[1]}" stroke-width="2.400" opacity=".9"/>')
             + forme("M-31 -46C-21 -53 -16 -53 -15 -57C-14 -74 -7 -79 1 -75C9 -80 16 -73 16 -57C17 -53 22 -53 32 -45C21 -41 11 -43 0 -43C-11 -43 -21 -41 -31 -46Z", B) + forme("M-15.500 -58C-6 -54 8 -54 16.500 -58L17 -51C8 -47 -8 -47 -16 -51Z", OR, 1.1) + ligne("M1 -75C0 -70 -2 -66 -7 -63", b[2], 1.4, .8))
    def visage(h, k):
        return (oeil(-14, -27, 6, -1, h, a, k + "g") + oeil(14, -27, 6, 1, h, a, k + "d") + bouche(0, -9.500, 4, h) + f'<path d="M-4 -16.500Q0 -18.500 4 -16.500Q2.500 -11.500 0 -11.200Q-2.500 -11.500 -4 -16.500Z" fill="{NUIT}"/><circle cx="-1" cy="-15.800" r=".9" fill="#fff"/>')
    loupe = (lueur(-46, 0, 28, i) + ligne("M-37 11L-25 27", melange(a[2], NUIT, .4), 7) + ligne("M-37 11L-25 27", OR, 4.4) + f'<circle cx="-46" cy="0" r="14.500" fill="{b[0]}" fill-opacity=".35" stroke="{OR}" stroke-width="3.600"/>' + ligne("M-54 -4C-52 -10 -47 -12 -43 -11", "#fff", 2.2, .9) + etoile(-44, 2, 6, "#fff"))
    feuillets = "".join(f'<g transform="translate({x} {y}) rotate({t})"><path d="M-6 -8H4L7 -5V8H-6Z" fill="{CREME}"/><path d="M-3 -3H3M-3 0H4M-3 3H2" stroke="{b[1]}" stroke-width="1"/></g>' for x, y, t in ((-56, -40, -18), (-40, -66, 14), (60, -58, 20)))
    return lueur(0, -20, 62, i), corps, visage, "", feuillets + loupe


def abysse(i, a, b, A, B, C):
    aileron = lambda x, y, t, k=1: f'<g transform="translate({x} {y}) rotate({t}) scale({k})">{forme("M-9 3Q-8 -12 3 -19Q3 -9 10 3Z", B, 1.4)}{ligne("M-3 1Q-2 -8 2 -13", NUIT, .9, .5)}</g>'
    queue = f'<g transform="translate(-50 26) rotate(-28)">{forme("M2 6C-10 4 -22 -4 -24 -20C-16 -18 -12 -14 -8 -16C-8 -24 -4 -30 2 -34C4 -26 6 -20 12 -18C16 -20 20 -18 24 -14C18 -4 12 6 2 6Z", B)}{ligne("M2 2L-16 -13M2 2L2 -26M2 2L18 -12", NUIT, 1, .5)}</g>'
    corps = (queue + aileron(-24, 34, -14) + aileron(4, 40, 0) + aileron(33, 33, 30) + tube("M-50 28C-36 52 40 56 48 34C54 12 10 18 -2 4C-6 -2 -2 -10 0 -16", 21, A, NUIT)
             + ligne("M-46 34C-30 53 34 56 44 38", a[0], 2, .55) + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{b[0]}" opacity=".22"/><circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{b[0]}" stroke-width="1.500"/><path d="M{x} {y - 4}V{y + 4}" stroke="{b[0]}" stroke-width="1.300"/>' for x, y in ((-29, 42), (-9, 47), (12, 47.500), (32, 43)))
             + "".join(f'<circle cx="{x}" cy="{y}" r="1.700" fill="{OR_CLAIR}"/>' for x, y in ((-19, 46), (2, 48.500), (22, 46), (43, 34), (46, 25), (36, 14), (24, 9), (12, 5)))
             + miroir(forme("M17 -26L52 -46Q45 -34 56 -26Q44 -22 50 -9Q35 -9 15 -15Z", B) + ligne("M21 -24L47 -41M21 -20L50 -26M20 -17L44 -12", NUIT, 1, .55)
                      + forme("M8 -48C15 -58 29 -60 34 -74C37 -84 32 -90 27 -93C28 -83 20 -76 11 -73C3 -69 1 -60 2 -52Z", C, 1.5) + ligne("M12 -61q5 -1 6 -7M20 -65q5 -2 5 -8M27 -72q4 -3 3 -9", OR, 1.4))
             + forme("M0 -3C-9 -3 -14 -8 -16 -15C-24 -20 -28 -34 -21 -45C-14 -55 14 -55 21 -45C28 -34 24 -20 16 -15C14 -8 9 -3 0 -3Z", A)
             + forme("M0 -52C-9 -52 -16 -48 -19 -42L-11 -39L0 -31L11 -39L19 -42C16 -48 9 -52 0 -52Z", OR, 1.3) + ligne("M-14 -44L0 -36L14 -44", "#fff1c4", 1.1, .8) + forme("M0 -57L6 -47L0 -37L-6 -47Z", b[0], 1.3) + ligne("M-2 -50L0 -53", "#fff", 1.2) + f'<path d="M0 -4C-8 -4 -12 -8 -13 -14C-8 -20 8 -20 13 -14C12 -8 8 -4 0 -4Z" fill="{a[0]}" opacity=".6"/>'
             + miroir(f'<ellipse cx="4" cy="-14.500" rx="1.700" ry="1.100" fill="{NUIT}"/>' + ligne("M13 -12C26 -8 34 2 30 12C28 17 22 16 23 11", OR_CLAIR, 1.6) + "".join(f'<path d="M{x} {y}q3 -2.600 6 0" fill="none" stroke="{a[0]}" stroke-width="1.200" opacity=".7"/>' for x, y in ((14, -40), (17, -34), (9, -45)))))
    def visage(h, k):
        crocs = "" if h in ("chante", "surpris", "dort") else miroir('<path d="M4 -8.300l3 0l-1.500 4z" fill="#fff"/>')
        return oeil(-11, -29, 6, -1, h, b, k + "g") + oeil(11, -29, 6, 1, h, b, k + "d") + bouche(0, -8.500, 6.5, h) + crocs
    perle = lueur(18, 14, 17, i) + f'<circle cx="18" cy="14" r="7" fill="{b[0]}" stroke="{NUIT}" stroke-width="1.300"/><circle cx="15.800" cy="11.600" r="2.200" fill="#fff"/>'
    return lueur(0, -20, 62, i), corps, visage, "", perle


def zenith(i, a, b, A, B, C):
    bois = "M8 -50C10 -62 22 -64 27 -78M13 -60C22 -58 34 -58 41 -70M18 -65C13 -73 14 -82 18 -90M31 -61C38 -56 46 -56 51 -60"
    fleur = lambda x, y, r, c: "".join(f'<circle cx="{polaire(r, k * 72 - 90, x, y)[0]:.1f}" cy="{polaire(r, k * 72 - 90, x, y)[1]:.1f}" r="{r * .72:.1f}" fill="{c}" stroke="{NUIT}" stroke-width=".700"/>' for k in range(5)) + f'<circle cx="{x}" cy="{y}" r="{r * .55:.1f}" fill="{OR}"/>'
    soleil = lueur(0, -76, 34, i) + forme("".join(f"M{p(*polaire(13, t - 9, 0, -76))}L{p(*polaire(20 if n % 2 else 23, t, 0, -76))}L{p(*polaire(13, t + 9, 0, -76))}Z" for n, t in enumerate(range(-90, 270, 30))), OR_CLAIR, .9) + f'<circle cx="0" cy="-76" r="11.500" fill="#fff0b8" stroke="{OR}" stroke-width="1.600"/>'
    corps = (forme("M-19 2C-27 16 -22 30 -15 36L-15 56H-5L-3.500 38H3.500L5 56H15L15 36C22 30 27 16 19 2C10 -8 -10 -8 -19 2Z", A) + miroir(forme("M-15.500 50H-4.500L-4 57H-16.500Z", OR, 1.4) + ligne("M-12 38L-12 48", NUIT, 1, .4))
             + miroir(ligne(bois, melange(a[2], NUIT, .4), 6.4) + ligne(bois, "#f3cf86", 4) + ligne(bois, "#fff6dc", 1.1, .8))
             + "".join(feuille(-x, y, -t, b[1]) for x, y, t in ((25, -74, 10), (40, -68, 40), (17, -84, -30), (33, -59, 120), (14, -60, -50), (47, -58, 80))) + fleur(-28, -80, 3.8, a[0]) + fleur(-42, -72, 3.4, "#fff") + fleur(-18, -92, 3, b[0]) + fleur(-53, -61, 3, a[0])
             + flamme(28, -78, .75, b) + flamme(42, -69, .7, b) + flamme(18, -88, .6, b) + flamme(52, -58, .6, b)
             + forme("M0 -16C-19 -14 -29 0 -25 14C-20 11 -18 13 -17 20C-12 17 -10 21 -9 28C-5 25 -2 30 0 37C2 30 5 25 9 28C10 21 12 17 17 20C18 13 20 11 25 14C29 0 19 -14 0 -16Z", B)
             + ligne("M-14 -2C-17 4 -17 8 -16 13M-6 2C-8 10 -8 16 -8 21M0 4V28M6 2C8 10 8 16 8 21M14 -2C17 4 17 8 16 13", b[0], 1.2, .6)
             + miroir(forme("M11 -42C20 -52 32 -52 37 -47C33 -38 21 -33 12 -35Z", A) + forme("M16 -41C22 -47 29 -48 33 -46C29 -40 22 -37 16 -38Z", C, .9))
             + forme("M0 -4C-8 -4 -10 -10 -11 -17C-19 -23 -20 -38 -14 -47C-7 -54 7 -54 14 -47C20 -38 19 -23 11 -17C10 -10 8 -4 0 -4Z", A)
             + f'<path d="M0 -4.800C-7 -4.800 -9 -10 -8 -15C-5 -20 5 -20 8 -15C9 -10 7 -4.800 0 -4.800Z" fill="{CREME}"/><path d="M0 -50C-4 -42 -3 -34 0 -24C3 -34 4 -42 0 -50Z" fill="{a[0]}" opacity=".75"/>' + etoile(0, -44, 5, "#fff"))
    def visage(h, k):
        return oeil(-10, -30, 5.3, -1, h, b, k + "g") + oeil(10, -30, 5.3, 1, h, b, k + "d") + f'<path d="M-4 -15.500Q0 -17.500 4 -15.500Q3 -11.500 0 -11.200Q-3 -11.500 -4 -15.500Z" fill="{NUIT}"/>' + bouche(0, -8.800, 3.6, h)
    return lueur(0, -30, 62, i) + soleil, corps, visage, "", ""


def rafale(i, a, b, A, B, C):
    corps = (ailes(b, B, -2, -10, .95) + f'<circle cx="-39" cy="14" r="8" fill="{CREME}" stroke="{NUIT}" stroke-width="1.500"/>'
             + forme("M-22 24C-42 26 -54 38 -64 50C-67 55 -61 59 -55 56C-44 51 -32 48 -20 44Z", A) + forme("M12 18C28 20 42 28 53 40C57 45 52 51 46 48C34 42 20 40 6 36Z", A) + forme("M6 24C18 30 28 40 34 51C36 57 29 59 25 55C16 47 4 42 -4 38Z", A)
             + forme("M-38 26C-44 8 -26 -8 -4 -8C14 -8 26 4 24 18C22 34 4 40 -10 40C-22 40 -34 38 -38 26Z", A) + f'<path d="M-24 34C-10 40 14 36 22 22C10 28 -10 26 -24 34Z" fill="{CREME}" opacity=".9"/>'
             + ligne("M-32 18C-32 6 -20 -2 -6 -3", "#fff", 1.4, .45)
             + forme("M-9 -8C2 2 18 2 30 -8C32 0 28 8 20 9C8 10 -2 8 -9 2Z", B, 1.4) + forme("M-6 0C-22 -2 -34 4 -46 -2C-42 8 -50 10 -56 8C-46 20 -22 18 -4 8Z", B, 1.4)
             + '<g transform="translate(10 0)">' + forme("M-9 -40C-21 -52 -27 -72 -20 -90C-8 -82 0 -60 0 -42Z", A) + forme("M-9 -46C-16 -56 -20 -70 -17 -80C-10 -72 -5 -58 -4 -46Z", C, .9)
             + forme("M2 -42C4 -58 16 -76 34 -82C38 -66 26 -48 12 -37Z", A) + forme("M8 -45C11 -57 20 -68 30 -73C31 -62 23 -50 14 -42Z", C, .9)
             + forme("M0 -4C-13 -4 -22 -11 -22 -23C-22 -37 -12 -46 0 -46C12 -46 22 -37 22 -23C22 -11 13 -4 0 -4Z", A) + f'<path d="M0 -5C-8 -5 -13 -9 -12 -14C-9 -18 -4 -16 0 -19C4 -16 9 -18 12 -14C13 -9 8 -5 0 -5Z" fill="{CREME}"/>'
             + forme("M-20 -33C-10 -41 10 -41 20 -33L18 -38C10 -46 -10 -46 -18 -38Z", B, 1.2) + forme("M0 -46L4 -40L0 -34L-4 -40Z", a[0], 1.1) + "</g>")
    def visage(h, k):
        return (f'<g transform="translate(10 0)">' + oeil(-10.5, -25, 6, -1, h, a, k + "g") + oeil(10.5, -25, 6, 1, h, a, k + "d") + bouche(0, -10.5, 3.6, h) + f'<path d="M-3 -16.500H3L0 -13Z" fill="{NUIT}" stroke="{NUIT}" stroke-linejoin="round"/>' + miroir(ligne("M10 -13L22 -15M10 -11L21 -9", "#fff", .8, .7)) + "</g>")
    vent = "".join(ligne(d, c, 1.8, .8) for d, c in (("M-66 30C-56 26 -50 32 -44 28", b[0]), ("M-64 18H-50", a[0]), ("M-58 -14C-50 -18 -46 -12 -40 -16", b[0])))
    return lueur(0, -16, 60, i), corps, visage, "", vent


def augure(i, a, b, A, B, C):                                   # decklist : gargouilles qui se changent en statues, grimoire, boutique de magie
    lune = f'<circle cx="0" cy="-34" r="50" fill="{OR_CLAIR}" opacity=".18"/><circle cx="0" cy="-34" r="43" fill="#fbe8b6"/><circle cx="-16" cy="-52" r="6" fill="{OR}" opacity=".28"/><circle cx="22" cy="-56" r="4" fill="{OR}" opacity=".28"/><circle cx="30" cy="-38" r="5" fill="{OR}" opacity=".22"/>'
    voilure = forme("M-20 -10C-30 -36 -48 -52 -66 -56C-62 -44 -69 -34 -66 -20C-59 -20 -62 -6 -57 4C-51 1 -51 16 -44 22C-38 16 -36 26 -28 30C-22 20 -18 8 -16 -4Z", A) + ligne("M-20 -8L-64 -54M-20 -6L-64 -21M-20 -4L-55 2M-20 0L-43 20", b[2], 2.4) + ligne("M-20 -8L-64 -54M-20 -6L-64 -21M-20 -4L-55 2M-20 0L-43 20", b[0], 1, .8)
    fissures = "M-20 30L-13 24L-15 17L-8 12M18 40L12 33L16 26M-6 48L-3 40L-8 35M22 14L16 10"
    corps = (miroir(voilure) + forme("M0 -53C-27 -53 -34 -26 -30 4C-28 34 -16 53 0 55C16 53 28 34 30 4C34 -26 27 -53 0 -53Z", B) + "".join(ligne(f"M{x - 4} {y}q4 5.500 8 0", b[2], 1.4, .55) for y, xs in ((4, (-9, 0, 9)), (12, (-13, -4.5, 4.5, 13)), (20, (-9, 0, 9)), (28, (-12, -4, 4, 12))) for x in xs)
             + ligne(fissures, a[1], 3.6, .5) + ligne(fissures, a[0], 1.3)
             + miroir(forme("M-13 -47C-20 -56 -36 -60 -42 -78C-30 -76 -8 -68 -3 -51Z", A) + ligne("M-36 -71C-29 -65 -20 -62 -13 -54", a[0], 1.3, .7))
             + miroir(forme("M-28 -28C-28 -42 -14 -46 0 -36V-20C-6 -10 -26 -12 -28 -28Z", A, 1.4) + f'<circle cx="-13" cy="-28" r="12.500" fill="{CREME}"/>' + "".join(ligne(f"M{p(*polaire(9.500, t, -13, -28))}L{p(*polaire(12, t, -13, -28))}", a[1], 1.1, .7) for t in range(90, 271, 20)))
             + forme("M-32 -42C-17 -43 -5 -38 0 -26C5 -38 17 -43 32 -42C22 -53 7 -53 0 -46C-7 -53 -22 -53 -32 -42Z", B, 1.5) + ligne("M-26 -44C-15 -46 -6 -42 0 -34C6 -42 15 -46 26 -44", "#fff", 1.1, .8)
             + forme("M0 -59L6 -50L0 -41L-6 -50Z", OR_CLAIR, 1.2) + f'<ellipse cx="0" cy="-50" rx="1.700" ry="4.200" fill="{a[2]}"/>')
    def visage(h, k):
        bec = forme("M-5 -20Q0 -25 5 -20Q4 -13 0 -9Q-4 -13 -5 -20Z", OR, 1.3) + (forme("M-3 -10Q0 -3 3 -10Z", "#5a1230", 1) if h in ("chante", "surpris") else "")
        return oeil(-13, -28, 8.4, -1, h, a, k + "g") + oeil(13, -28, 8.4, 1, h, a, k + "d") + bec
    livre = (lueur(0, 40, 30, i) + forme("M0 47C-9 40 -25 40 -33 44V60C-25 56 -9 56 0 62C9 56 25 56 33 60V44C25 40 9 40 0 47Z", a[1], 1.3) + f'<path d="M0 45C-8 38 -23 38 -30 42V56C-23 52 -8 53 0 59C8 53 23 52 30 56V42C23 38 8 38 0 45Z" fill="{CREME}"/>'
             + ligne("M0 45V59", "#b08a50", 1.2) + ligne("M-25 45C-18 43 -10 45 -5 48M-25 49C-18 47 -10 49 -5 52M5 48C10 45 18 43 25 45M5 52C10 49 18 47 25 49", a[1], 1.1, .8) + etoile(-16, 30, 5, "#fff") + etoile(12, 25, 4, a[0]) + etoile(22, 34, 3, OR_CLAIR))
    return lueur(0, -30, 62, i) + lune, corps, visage, "", livre


def muse(i, a, b, A, B, C):                                     # decklist : le lion orateur, les flammes froides, l'hiver, l'arbre qui conseille
    langues = lambda r0, r1, r2, dec, pas: "M" + "".join(f"{p(*polaire(r0, t, 0, -30))}Q{p(*polaire(r1 * .82, t - 4, 0, -30))} {p(*polaire(r1 if n % 2 else r2, t + 14, 0, -30))}Q{p(*polaire(r1 * .7, t + 13, 0, -30))} " for n, t in enumerate(range(dec, dec + 360, pas))) + p(*polaire(r0, dec, 0, -30)) + "Z"
    criniere = f'<path d="{langues(34, 62, 52, 0, 20)}" fill="{b[0]}" opacity=".28"/>' + forme(langues(31, 54, 46, 8, 20), B) + f'<path d="{langues(27, 43, 37, 0, 20)}" fill="{melange(b[0], b[1], .35)}"/><path d="{langues(24, 34, 31, 10, 20)}" fill="{a[0]}" opacity=".9"/>'
    queue = ligne("M14 48C44 58 60 40 48 22", melange(a[2], NUIT, .45), 8.4) + ligne("M14 48C44 58 60 40 48 22", a[1], 6) + f'<g transform="translate(47 22) rotate(-18) scale(1.5)">{flamme(0, 0, 1, b)}</g>'
    corps = (queue + forme("M-23 55C-34 34 -26 -2 0 -8C26 -2 34 34 23 55C10 60 -10 60 -23 55Z", A) + forme("M0 -4C-15 4 -13 22 -9 32C-6 39 -3 42 0 44C3 42 6 39 9 32C13 22 15 4 0 -4Z", C, 1.4)
             + miroir(forme("M-2 57C-4 44 -1 32 -7 24C-17 27 -21 42 -20 57Z", A, 1.4) + forme("M-1.500 58C-1 52 -4 48 -11 48C-19 48 -23 53 -21 58Z", A, 1.4) + ligne("M-14 54v3.500M-9 54v3.500", a[2], 1.1, .8))
             + criniere + miroir(forme("M-14 -48C-25 -47 -31 -54 -28 -61C-22 -66 -10 -62 -7 -52Z", A, 1.5) + f'<path d="M-15 -51C-22 -51 -25 -55 -23 -58C-19 -61 -13 -58 -11 -53Z" fill="{b[1]}"/>')
             + forme("M0 -4C-10 -4 -15 -8 -19 -14C-27 -22 -27 -38 -20 -46C-12 -54 12 -54 20 -46C27 -38 27 -22 19 -14C15 -8 10 -4 0 -4Z", A)
             + f'<path d="M0 -5C-9 -5 -14 -9 -13 -14C-10 -20 -5 -17 0 -21C5 -17 10 -20 13 -14C14 -9 9 -5 0 -5Z" fill="{CREME}"/><path d="M-4 -49C-3 -40 -3 -30 -5 -20H5C3 -30 3 -40 4 -49Z" fill="{a[0]}" opacity=".6"/>'
             + ligne("M-19 -44C-10 -37 10 -37 19 -44", OR_CLAIR, 2.4) + forme("M0 -47L5 -40L0 -32L-5 -40Z", b[0], 1.2) + ligne("M-15 -2C-6 5 6 5 15 -2", OR, 3.4) + forme("M0 1L5 8L0 15L-5 8Z", b[0], 1.2))
    def visage(h, k):
        return oeil(-11, -28, 6, -1, h, b, k + "g") + oeil(11, -28, 6, 1, h, b, k + "d") + bouche(0, -10, 4.6, h) + f'<path d="M-4.500 -18Q0 -20 4.500 -18Q3 -13 0 -12.500Q-3 -13 -4.500 -18Z" fill="{b[2]}"/>'
    notes = "".join(f'<g transform="translate({x} {y}) scale({k})" fill="{c}"><path d="M-4 6v-15l11 -3v14" fill="none" stroke="{c}" stroke-width="2.200" stroke-linejoin="round"/><ellipse cx="-7" cy="6" rx="3.800" ry="3"/><ellipse cx="4" cy="2.500" rx="3.800" ry="3"/></g>' for x, y, k, c in ((-58, -58, 1, OR_CLAIR), (58, -50, .9, b[0]), (-60, -8, .75, b[0])))
    return lueur(0, -30, 66, i), corps, visage, "", notes


def chronarque(i, a, b, A, B, C):
    heures = "".join(f"M{p(*polaire(16.5, t, 18, 0))}L{p(*polaire(20 if t % 90 else 14, t, 18, 0))}" for t in range(0, 360, 30))
    plaques = "M-12 30L-6 14M-9 -8L-4 -6M6 -32L10 -22M34 -33L28 -22M56 -6L41 -4M56 26L38 14M18 34V23"
    def spire(dec, c, t):                                       # le portail qui remonte le temps
        d = "M" + "L".join(p(*polaire(64 - n * .62, dec + n * 7, 10, -14)) for n in range(76))
        return ligne(d, c, t * 3, .16) + ligne(d, c, t, .75)
    portail = f'<circle cx="10" cy="-14" r="60" fill="{a[2]}" opacity=".4"/>' + spire(0, a[0], 2.4) + spire(120, b[0], 2.4) + spire(240, OR_CLAIR, 1.4) + "".join(etoile(*polaire(q, t, 10, -14), k, "#fff6dc") for t, q, k in ((-140, 62, 5), (-85, 58, 6), (-40, 64, 4.5), (-110, 44, 4)))
    corps = (forme("M58 36C66 38 70 44 71 50C64 50 56 48 52 43Z", B) + forme("M-22 36C-26 46 -26 52 -24 57H-7C-4 50 -4 44 -4 38Z", B) + forme("M32 38C30 46 31 52 33 57H51C54 50 54 42 52 36Z", B) + ligne("M-20 53v4M-14 53v4M38 53v4M45 53v4", NUIT, 1.2, .6)
             + tube("M-14 30C-36 28 -40 8 -35 -10", 15, B, NUIT) + ligne("M-30 30C-44 22 -45 6 -41 -8", b[0], 1.6, .6)
             + forme("M-24 34C-28 -10 -6 -40 18 -40C44 -40 64 -10 61 34Z", A) + ligne(plaques, NUIT, 1.8, .7) + ligne("M-18 20C-16 -8 -2 -28 14 -34", "#fff", 1.6, .5)
             + forme("M-29 33C-10 27 46 27 65 33C67 41 60 45 52 45H-16C-25 45 -31 41 -29 33Z", OR, 1.6) + ligne("M-24 38C-8 34 44 34 60 38", "#fff1c4", 1.3, .9)
             + f'<circle cx="18" cy="0" r="24.500" fill="{OR}" stroke="{NUIT}" stroke-width="1.600"/><circle cx="18" cy="0" r="21" fill="{CREME}" stroke="{NUIT}" stroke-width="1"/>' + ligne(heures, NUIT, 1.5) + ligne(f"M18 0L{p(*polaire(15, -140, 18, 0))}", a[2], 2.4) + ligne(f"M18 0L{p(*polaire(10, -60, 18, 0))}", b[2], 2.8) + f'<circle cx="18" cy="0" r="2.400" fill="{NUIT}"/>'
             + forme("M-38 -4C-54 -4 -61 -14 -60 -26C-59 -40 -49 -49 -36 -49C-23 -49 -14 -40 -14 -27C-14 -14 -22 -4 -38 -4Z", B)
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .7:.1f}" fill="{b[0]}" opacity=".5"/>' for x, y, r in ((-46, -43, 3), (-36, -45, 3.6), (-27, -42, 2.6)))
             + f'<path d="M-37 -5C-45 -5 -50 -9 -51 -14C-44 -19 -30 -19 -23 -14C-24 -9 -29 -5 -37 -5Z" fill="{b[0]}" opacity=".75"/>')
    def visage(h, k):
        blancs = ligne("M-56 -36Q-50 -41 -44 -37", CREME, 3) + ligne("M-30 -37Q-24 -41 -18 -36", CREME, 3)
        return (oeil(-47.5, -27, 6, -1, h, a, k + "g") + oeil(-26.5, -27, 6, 1, h, a, k + "d") + blancs + bouche(-37, -11, 6, h) + f'<circle cx="-39" cy="-16.500" r="1" fill="{NUIT}"/><circle cx="-35" cy="-16.500" r="1" fill="{NUIT}"/>'
                + forme("M-43 -5C-42 4 -39 8 -37 12C-35 8 -32 4 -31 -5C-35 -2 -39 -2 -43 -5Z", CREME, 1.1))
    lunettes = f'<g fill="#fff" fill-opacity=".1" stroke="{OR_CLAIR}" stroke-width="1.700"><circle cx="-47.500" cy="-26.500" r="8.600"/><circle cx="-26.500" cy="-26.500" r="8.600"/><path d="M-39 -27.500q2 -2 4 0" fill="none"/></g>'
    return lueur(6, -20, 62, i) + portail, corps, visage, lunettes, ""


def regente(i, a, b, A, B, C):
    roue = []
    for rang, (l, r, angles) in enumerate(((75, 7.2, range(-172, -7, 15)), (57, 5.8, [t + 7.5 for t in range(-172, -22, 15)]))):
        for n, t in enumerate(angles):
            un, deux = (a, b) if (n + rang) % 2 else (b, a)
            (x, y), (gx, gy), (dx, dy) = polaire(l, t, 0, 18), polaire(l * .78, t - 9.5, 0, 18), polaire(l * .78, t + 9.5, 0, 18)
            (ox, oy) = polaire(l - r - 2.5, t, 0, 18)
            roue.append(forme(f"M0 18Q{p(gx, gy)} {p(*polaire(l, t - 4, 0, 18))}Q{p(*polaire(l + 5, t, 0, 18))} {p(*polaire(l, t + 4, 0, 18))}Q{p(dx, dy)} 0 18Z", f"url(#{'a' if un is a else 'b'}-{i})", 1.2) + ligne(f"M0 18L{p(ox, oy)}", OR_CLAIR, .8, .55)
                        + f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r}" fill="{deux[1]}" stroke="{OR_CLAIR}" stroke-width="1.100"/><circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r * .6:.1f}" fill="{deux[0]}"/><circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r * .32:.1f}" fill="{NUIT}"/>')
    ecailles = "".join(ligne(f"M{x - 3.5} {y}q3.500 5 7 0", a[0], 1.2, .9) for y, xs in ((24, (-7, 0, 7)), (31, (-3.5, 3.5)), (38, (-6, 0, 6)), (45, (-3, 3))) for x in xs)
    corps = ("".join(roue) + miroir(ligne("M-6 52v5M-10 59l4 -4l4 4", OR, 2.4)) + forme("M0 -4C-15 2 -23 18 -19 34C-15 48 -7 54 0 56C7 54 15 48 19 34C23 18 15 2 0 -4Z", A) + ecailles
             + forme("M0 -52C-13 -52 -19 -43 -18 -33C-17 -24 -10 -20 -10 -8C-10 2 -17 8 -15 16C-10 14 -8 20 -4 19C-2 22 2 22 4 19C8 20 10 14 15 16C17 8 10 2 10 -8C10 -20 17 -24 18 -33C19 -43 13 -52 0 -52Z", B)
             + ligne("M-7 -14C-7 -2 -11 4 -11 10M7 -14C7 -2 11 4 11 10", b[0], 1.2, .6) + miroir(f'<path d="M-15 -38C-14 -46 -6 -48 -2 -42C-1 -34 -4 -27 -9 -26C-14 -28 -16 -32 -15 -38Z" fill="{CREME}" opacity=".9"/>')
             + ligne("M-11 -3C-5 2 5 2 11 -3", OR_CLAIR, 2.4) + forme("M0 -1L4 5L0 11L-4 5Z", a[0], 1.1)
             + forme("M-15 -47C-19 -54 -18 -60 -15 -64C-13 -59 -11 -57 -9 -57C-8 -63 -5 -70 0 -75C5 -70 8 -63 9 -57C11 -57 13 -59 15 -64C18 -60 19 -54 15 -47C6 -52 -6 -52 -15 -47Z", OR_CLAIR, 1.5) + f'<circle cx="0" cy="-58" r="2.600" fill="{b[1]}"/><circle cx="-9" cy="-54.500" r="1.700" fill="{a[1]}"/><circle cx="9" cy="-54.500" r="1.700" fill="{a[1]}"/>' + etoile(0, -76, 5, "#fff6dc"))
    def visage(h, k):
        bec = forme("M-4.500 -28Q0 -33 4.500 -28Q3 -21 0 -17.500Q-3 -21 -4.500 -28Z", OR, 1.2) + (forme("M-3 -19Q0 -11 3 -19Z", "#5a1230", 1) if h in ("chante", "surpris") else "")
        return oeil(-8.6, -37, 5.2, -1, h, a, k + "g") + oeil(8.6, -37, 5.2, 1, h, a, k + "d") + bec
    vent = "".join(feuille(*q) for q in ((-58, -58, 40, a[1], .8), (-34, -78, 80, b[0], .7), (36, -80, 110, a[0], .8), (60, -56, 150, b[1], .8), (-62, 44, 20, b[0], .7), (56, 48, -60, a[0], .8), (-44, 54, 100, a[1], .6)))
    return lueur(0, -20, 62, i), corps, visage, "", vent


CREATURES = {"vigie": vigie, "abysse": abysse, "zenith": zenith, "rafale": rafale, "augure": augure, "muse": muse, "chronarque": chronarque, "regente": regente}


def gardien(qui: str, ident: str, visages: list | None = None, bras: tuple = (False, False), objet: bool = True) -> str:
    """Un gardien en (0, 0). visages : [(classe, humeur)], le premier visible. ident : unique dans la page (dégradés). bras : un côté levé = la créature se dresse. objet=False : sans ce qui flotte autour d'elle."""
    encres, humeur = GARDIENS[qui][2], GARDIENS[qui][4]
    a, b = TEINTES[encres[0]], TEINTES[encres[1]]

    def degrade(nom, c, m, o):
        return f'<linearGradient id="{nom}-{ident}" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{c}"/><stop offset=".38" stop-color="{m}"/><stop offset="1" stop-color="{o}"/></linearGradient>'
    defs = (degrade("a", *a) + degrade("b", *b) + degrade("c", "#ffffff", CREME, "#e9cfa8")
            + f'<radialGradient id="lu-{ident}"><stop offset="0" stop-color="#fff3d0" stop-opacity=".8"/><stop offset=".4" stop-color="{a[0]}" stop-opacity=".35"/><stop offset="1" stop-color="{b[1]}" stop-opacity="0"/></radialGradient>')
    defs += (f'<radialGradient id="om-{ident}" cx=".34" cy=".2" r=".95"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#1a0b3a" stop-opacity=".5"/></radialGradient>')
    derriere, corps, visage, dessus, autour = CREATURES[qui](ident, a, b, f"url(#a-{ident})", f"url(#b-{ident})", f"url(#c-{ident})")
    for lettre, teinte in (("a", a[2]), ("b", b[2]), ("c", "#8a5a34")):   # contour dans la couleur de la pièce, comme sur une peinture
        cherche, trait = f'fill="url(#{lettre}-{ident})" stroke="{NUIT}"', f'fill="url(#{lettre}-{ident})" stroke="{melange(teinte, NUIT, .45)}"'
        derriere, corps, dessus, autour = (x.replace(cherche, trait) for x in (derriere, corps, dessus, autour))
    faces = "".join(f'<g class="{c}"{"" if n == 0 else " opacity=\"0\""}>{visage(h, f"y{n}-{ident}")}</g>' for n, (c, h) in enumerate(visages or [("", humeur)]))
    sol = f'<ellipse cx="-14" cy="57" rx="36" ry="6" fill="{a[1]}" opacity=".3"/><ellipse cx="16" cy="58" rx="36" ry="6" fill="{b[1]}" opacity=".3"/><ellipse cx="0" cy="57" rx="38" ry="5" fill="{NUIT}" opacity=".45"/>'
    dresse = ' transform="translate(0 56) scale(.97 1.06) translate(0 -56)"' if any(bras) else ""
    return f'<defs>{defs}</defs>{sol}{derriere}<g{dresse}>{corps}{faces}{dessus}</g>{autour if objet else ""}'


def tour(x: float, sol: float, l: float, h: float, toit: float, feux: int = 2) -> str:
    """Une tour de conte : mur, toit pointu bordé d'or, fenêtres allumées. Dessin maison, aucun château existant."""
    feu = "".join(f'<path d="M{x - 1.6:.1f} {sol - h + 9 + 11 * k:.1f}v-3.4a1.6 1.6 0 0 1 3.2 0v3.4z" fill="#ffd98a"/>' for k in range(feux))
    return (f'<path d="M{x - l / 2:.1f} {sol}V{sol - h}h-2L{x:.1f} {sol - h - toit}L{x + l / 2 + 2:.1f} {sol - h}h-2V{sol}Z" fill="#1a1236"/>'
            f'<path d="M{x - l / 2 - 2:.1f} {sol - h}L{x:.1f} {sol - h - toit}L{x + l / 2 + 2:.1f} {sol - h}" fill="none" stroke="{OR}" stroke-width=".9" opacity=".85"/>{feu}')


def scene(qui: str, a: tuple, b: tuple) -> str:
    """Le lieu du gardien, dans l'arche (220 × 260). a, b : teintes de ses deux encres."""
    (ac, ab, ao), (bc, bb, bo) = a, b
    if qui == "vigie":                                          # les toits de la ville, sous la lune
        toits = "".join(tour(*t) for t in ((30, 214, 20, 34, 16, 2), (52, 214, 22, 56, 24, 3), (170, 214, 22, 64, 28, 4), (192, 214, 20, 40, 18, 2)))
        return f'<circle cx="164" cy="66" r="27" fill="#fff0c4" opacity=".16"/><circle cx="164" cy="66" r="18" fill="#fff0c4"/><circle cx="158" cy="61" r="3.4" fill="{OR}" opacity=".4"/><circle cx="169" cy="72" r="2.4" fill="{OR}" opacity=".4"/>{toits}'
    if qui == "abysse":                                         # le fond de l'eau : bulles, algues, corail
        algues = "".join(f'<path d="M{x} 236C{x - 12} {236 - h * .35:.0f} {x + 12} {236 - h * .65:.0f} {x + d} {236 - h}C{x + 17} {236 - h * .6:.0f} {x - 5} {236 - h * .35:.0f} {x + 8} 236Z" fill="{c}" opacity=".85"/>'
                         for x, h, d, c in ((22, 84, 4, bb), (38, 54, -4, bo), (54, 34, 3, ab), (186, 90, -2, ab), (170, 56, 5, ao), (156, 34, -3, bb)))
        bulles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" fill-opacity=".1" stroke="{bc}" stroke-width=".9"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .22:.1f}" fill="#fff"/>'
                         for x, y, r in ((36, 104, 5), (46, 82, 3), (32, 132, 3.4), (186, 96, 4.4), (178, 74, 2.8), (192, 128, 6), (60, 56, 2.4), (158, 48, 3.6)))
        arches = "".join(f'<path d="M{x} 214V{y}a{l / 2} {l / 2} 0 0 1 {l} 0V214h-7V{y + 2}a{l / 2 - 7} {l / 2 - 7} 0 0 0 {-(l - 14)} 0V214Z" fill="{NUIT}" opacity=".5"/><path d="M{x} {y}a{l / 2} {l / 2} 0 0 1 {l} 0" fill="none" stroke="{bc}" stroke-width="1.200" opacity=".6"/>' for x, y, l in ((18, 150, 40), (160, 138, 46)))
        return arches + algues + bulles
    if qui == "zenith":                                         # l'aube sur un pré en fleurs
        fleurs = "".join(f'<path d="M{x} 236Q{x + 3} {y + 14} {x} {y}" stroke="{bb}" stroke-width="1.6" fill="none"/>' + "".join(f'<circle cx="{polaire(4.2, k * 72 - 90, x, y)[0]:.1f}" cy="{polaire(4.2, k * 72 - 90, x, y)[1]:.1f}" r="3" fill="{c}"/>' for k in range(5)) + f'<circle cx="{x}" cy="{y}" r="2.4" fill="#fff6dc"/>'
                         for x, y, c in ((28, 198, ac), (44, 212, bc), (58, 222, ac), (192, 196, bc), (177, 212, ac), (163, 222, bc)))
        return f'<ellipse cx="110" cy="206" rx="120" ry="46" fill="{ac}" opacity=".28"/><ellipse cx="110" cy="210" rx="84" ry="26" fill="#fff0c4" opacity=".3"/>{fleurs}'
    if qui == "rafale":                                         # au-dessus des nuages, dans le vent
        nuage = lambda x, y, k, o: f'<path transform="translate({x} {y}) scale({k})" d="M-34 8C-46 8 -46 -8 -32 -7C-32 -20 -12 -24 -6 -13C2 -24 22 -18 20 -5C34 -8 38 8 26 8Z" fill="#dfeaf2" opacity="{o}"/>'
        vents = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" opacity=".7"/>' for d, c in (("M18 84C48 70 66 92 84 78C94 70 86 58 77 64", bc), ("M204 122C182 132 178 112 160 118", ac), ("M24 142C38 134 46 146 58 138", ac), ("M146 40C166 28 186 48 176 56C169 61 163 53 169 49", bc)))
        chute = f'<path d="M0 260V120C16 112 30 116 40 128C48 150 44 200 52 260ZM220 260V104C204 100 190 106 182 120C172 150 178 206 168 260Z" fill="{NUIT}" opacity=".5"/><path d="M14 260V124h14V260ZM192 260V112h12V260Z" fill="#e8f6ff" opacity=".4"/><path d="M18 126V250M24 128V250M196 114V250M200 114V250" stroke="#fff" stroke-width="1" opacity=".6"/>'
        return chute + nuage(44, 206, 1, .34) + nuage(180, 200, .9, .3) + nuage(40, 60, .5, .22) + nuage(186, 84, .45, .22) + nuage(110, 222, 1.7, .26) + vents
    if qui == "augure":                                         # la grotte aux cristaux
        def cristal(x, h, l, d, c, o):
            return (f'<path d="M{x - l} 238L{x - l + d} {238 - h * .78:.0f}L{x + d} {238 - h}L{x + l + d} {238 - h * .74:.0f}L{x + l} 238Z" fill="{c}" opacity="{o}"/><path d="M{x + d} {238 - h}L{x + d * .6:.1f} {238 - h * .66:.0f}L{x} 238H{x + l}L{x + l + d} {238 - h * .74:.0f}Z" fill="#fff" opacity=".2"/>'
                    f'<path d="M{x - l + d} {238 - h * .78:.0f}L{x + d} {238 - h}L{x + l + d} {238 - h * .74:.0f}" fill="none" stroke="#fff" stroke-width=".9" opacity=".7"/>')
        return "".join(cristal(*c) for c in ((26, 92, 8, -5, ab, .9), (44, 58, 7, -2, bb, .8), (60, 34, 6, -3, ab, .8), (194, 98, 8, 5, bb, .85), (176, 62, 7, 3, ab, .9), (160, 34, 6, 3, bb, .8)))
    if qui == "muse":                                           # le saule aux mille lueurs, dans la neige
        r = random.Random(4)
        tronc = f'<path d="M4 236C24 200 20 150 10 104C4 74 14 40 40 14L62 6C42 40 36 70 42 104C50 150 48 204 74 236Z" fill="{bo}"/><path d="M26 220C36 180 32 140 26 104M40 214C44 180 38 150 34 116" stroke="{bc}" stroke-width="1.600" fill="none" opacity=".55"/>'
        lianes = "".join(f'<path d="M{x} {y}C{x - 3} {y + h * .4:.0f} {x + 3} {y + h * .7:.0f} {x} {y + h}" stroke="{c}" stroke-width="1.300" fill="none" opacity=".65"/><circle cx="{x}" cy="{y + h}" r="5" fill="{c}" opacity=".25"/><circle cx="{x}" cy="{y + h}" r="2" fill="#fff6dc"/>'
                         for x, y, h, c in ((58, 6, 52, ac), (76, 8, 34, bc), (94, 10, 24, ac), (128, 10, 26, bc), (146, 12, 38, ac), (162, 18, 60, bc), (178, 30, 84, ac), (192, 46, 66, bc), (200, 60, 96, ac)))
        neige = "".join(f'<circle cx="{r.uniform(16, 204):.0f}" cy="{r.uniform(20, 230):.0f}" r="{r.uniform(.8, 2):.1f}" fill="#fff" opacity="{r.uniform(.5, .95):.1f}"/>' for _ in range(34))
        return tronc + lianes + neige
    if qui == "chronarque":                                     # la tour de l'horloge et les cadrans qui flottent
        def montre(x, y, r, a1, a2):
            return (f'<circle cx="{x}" cy="{y}" r="{r + 3}" fill="{ac}" opacity=".16"/><circle cx="{x}" cy="{y}" r="{r}" fill="#f7e8c4" stroke="{OR}" stroke-width="1.8"/><path d="M{x} {y}L{p(*polaire(r * .72, a1, x, y))}M{x} {y}L{p(*polaire(r * .5, a2, x, y))}" stroke="{NUIT}" stroke-width="1.3" stroke-linecap="round"/>'
                    f'<path d="M{x} {y - r}v-3.4" stroke="{OR}" stroke-width="2.6"/>')
        return (tour(32, 214, 20, 48, 24, 3) + tour(188, 214, 24, 76, 34, 1) + montre(188, 158, 8, -90, 10) + montre(38, 92, 9, -60, 60) + montre(56, 52, 6, 180, -70) + montre(178, 72, 7.5, -120, -10))
    if qui == "regente":                                        # le palais au bout de la roseraie
        palais = "".join(tour(*t) for t in ((28, 212, 15, 40, 22, 2), (46, 212, 17, 66, 32, 3), (64, 212, 14, 36, 18, 1), (156, 212, 14, 36, 18, 1), (174, 212, 17, 74, 34, 4), (192, 212, 15, 44, 22, 2)))
        roses = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/><path d="M{x - r * .5:.1f} {y}a{r * .5:.1f} {r * .5:.1f} 0 1 1 {r * .8:.1f} {r * .3:.1f}" fill="none" stroke="{NUIT}" stroke-width=".9" opacity=".6"/>'
                        for x, y, r, c in ((24, 222, 6, ab), (38, 229, 5, ac), (52, 235, 5, ab), (196, 222, 6, ac), (182, 229, 5, ab), (168, 235, 5, ac)))
        return palais + f'<path d="M0 236C20 206 44 220 66 240H0ZM220 236C200 206 176 220 154 240H220Z" fill="{bo}"/>' + roses
    return ""


def trainee(a: str, b: str, avant: bool) -> str:
    """La poussière d'étoiles qui s'enroule autour du gardien : la moitié derrière lui, l'autre devant."""
    pts = []
    for i in range(121):
        t = i / 120
        ang, ray = 8 + t * 345, 88 - 14 * t                     # un tour : devant la robe, puis derrière les épaules
        pts.append((110 + ray * math.cos(math.radians(ang)), 222 - 128 * t ** 1.5 + ray * .2 * math.sin(math.radians(ang)), math.sin(math.radians(ang)) > 0, t))
    r, o, bout = random.Random(19 if avant else 5), [], []
    for x, y, d, t in pts + [(0, 0, not avant, 1)]:
        if d == avant:
            bout.append((x, y, t))
        elif bout:
            haut = [(x, y - 2.6 * math.sin(math.pi * k / max(1, len(bout) - 1)) * (1.2 - t)) for k, (x, y, t) in enumerate(bout)]
            bas = [(x, y + 2.6 * math.sin(math.pi * k / max(1, len(bout) - 1)) * (1.2 - t)) for k, (x, y, t) in enumerate(bout)][::-1]
            o.append(f'<path d="M{"L".join(p(*q) for q in haut[::3] + bas[::3])}Z" fill="#fff3d0" opacity="{.85 if avant else .5}"/>')
            for x, y, _ in bout[::4]:
                c = r.choice((a, b, "#fff", OR_CLAIR))
                x, y = x + r.uniform(-5, 5), y + r.uniform(-7, 7)
                o.append(etoile(x, y, r.uniform(3, 5.4), c) if r.random() < .3 else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(.6, 1.5):.1f}" fill="{c}"/>')
            bout = []
    return "".join(o)


def volute(c: str, sens: int) -> str:
    """Un ruban d'encre lumineuse qui monte et s'enroule derrière le gardien."""
    d = "M96 236C40 226 18 186 34 150C48 120 26 108 20 86C16 66 36 50 52 60C66 70 58 88 46 86C38 84 38 76 44 74"
    return f'<g transform="translate({0 if sens > 0 else 220} 0) scale({sens} 1)" fill="none" stroke="{c}" stroke-linecap="round"><path d="{d}" stroke-width="13" opacity=".14"/><path d="{d}" stroke-width="6" opacity=".32"/><path d="{d}" stroke-width="1.800" opacity=".95"/><path d="M90 232C50 220 34 186 46 156C56 132 38 118 32 100" stroke-width="1.300" opacity=".6"/></g>'


def portrait(qui: str) -> str:
    """Portrait en vitrail : le gardien chez lui, sous les aurores de ses deux encres, dans une arche d'or."""
    nom, _, encres, _, humeur, pose, espece = GARDIENS[qui]
    a, b = TEINTES[encres[0]], TEINTES[encres[1]]
    (ac, ab, ao), (bc, bb, bo) = a, b
    i, r = "p-" + qui, random.Random(qui)
    ciel = "".join(f'<circle cx="{r.uniform(18, 202):.0f}" cy="{r.uniform(18, 150):.0f}" r="{r.choice((.5, .7, .9, 1.2))}" fill="#fff" opacity="{r.uniform(.45, 1):.1f}"/>' for _ in range(38))
    ciel += "".join(etoile(x, y, k, "#fff6dc", .9) for x, y, k in ((74, 38, 4), (143, 30, 5), (28, 112, 3.6), (195, 112, 4)))
    voile = lambda x, l, c: f'<path d="M{x} 214C{x + l * .7:.0f} 150 {x - l * .5:.0f} 90 {x + l * .5:.0f} 0H{x + l * 1.5:.0f}C{x + l * .6:.0f} 90 {x + l * 1.7:.0f} 150 {x + l} 214Z" fill="url(#{c}-{i})"/>'
    rayons = "".join(f'<path d="M110 -20L{x} 260H{x + l}Z" fill="url(#ra-{i})"/>' for x, l in ((-40, 30), (18, 22), (70, 26), (124, 26), (180, 24), (226, 34)))
    arche = "M14 246V104C14 50 54 14 110 14C166 14 206 50 206 104V246Z"
    vertical = lambda n, c, o: f'<linearGradient id="{n}-{i}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/><stop offset=".45" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
    return (f'<svg viewBox="0 0 220 262" role="img" aria-label="{nom}, {espece}, aux encres {encres[0]} et {encres[1]}"><defs><clipPath id="ar-{i}"><path d="{arche}"/></clipPath>{vertical("va", ab, .55)}{vertical("vb", bb, .55)}'
            f'<linearGradient id="ci-{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#150e30"/><stop offset=".55" stop-color="#3a2768"/><stop offset="1" stop-color="#7a4a86"/></linearGradient>'
            f'<linearGradient id="ra-{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3d0" stop-opacity=".26"/><stop offset=".8" stop-color="#fff3d0" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="gl-{i}"><stop offset="0" stop-color="#fff3d0" stop-opacity=".62"/><stop offset=".45" stop-color="{ac}" stop-opacity=".25"/><stop offset="1" stop-color="{bc}" stop-opacity="0"/></radialGradient></defs>'
            f'<g clip-path="url(#ar-{i})"><rect width="220" height="260" fill="url(#ci-{i})"/>{voile(-16, 62, "va")}{voile(48, 58, "va")}{voile(104, 58, "vb")}{voile(164, 62, "vb")}{ciel}{rayons}'
            f'<path d="M0 206Q55 184 110 204V260H0Z" fill="{ao}"/><path d="M110 204Q165 184 220 206V260H110Z" fill="{bo}"/>{scene(qui, a, b)}'
            f'<path d="M0 238Q110 214 220 238V260H0Z" fill="{NUIT}" opacity=".55"/><ellipse cx="110" cy="134" rx="98" ry="104" fill="url(#gl-{i})"/><ellipse cx="110" cy="230" rx="74" ry="11" fill="#fff3d0" opacity=".28"/>'
            f'{volute(ac, 1)}{volute(bc, -1)}{trainee(ac, bc, False)}<g transform="translate(110 162) scale(1.14)">{gardien(qui, i, [("", humeur)], pose)}</g>{trainee(ac, bc, True)}<path d="M0 262V232C10 226 16 236 26 233C34 228 40 238 50 236C58 230 66 241 76 238C86 234 96 243 110 239V262Z" fill="{ab}"/><path d="M220 262V230C210 226 204 236 194 232C186 228 180 239 170 236C160 231 154 241 144 238C134 235 124 243 110 239V262Z" fill="{bb}"/></g>'
            f'<path d="{arche}" fill="none" stroke="{OR}" stroke-width="3"/><path d="M20 241V105C20 54 58 20 110 20C162 20 200 54 200 105V241Z" fill="none" stroke="{OR_CLAIR}" stroke-width=".8" opacity=".7"/>'
            f'{etoile(110, 14, 9, "#fff0c4")}<path d="M110 231L123.500 238.500V253.500L110 261L96.500 253.500V238.500Z" fill="{OR}" stroke="{NUIT}" stroke-width="1.500"/><path d="M110 235.500V256.500L100.500 251V241Z" fill="{ab}"/><path d="M110 235.500V256.500L119.500 251V241Z" fill="{bb}"/><path d="M100.500 241L110 235.500L119.500 241" stroke="#fff" stroke-width="1" fill="none" opacity=".6"/></svg>')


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
