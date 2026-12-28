"""Les gardiens d'encre : les huit emblèmes de decks (emblemes.py) devenus personnages, avec un visage, des bras et l'accessoire de leur symbole (28/12/2026).

Personnages originaux, qui jouent les scènes de l'Atelier (strips, animations, films). Le corps est l'hexagone aux deux encres du deck. Ni gants blancs, ni oreilles rondes, ni visuel Disney. SVG pur, sans filtre.
Repère d'un gardien : (0, 0) au milieu du corps, sommet vers -78, pieds vers 56, largeur utile de -55 à 55 (ailes : 80).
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
    "vigie": ("La Vigie", "detectives", ("Ambre", "Saphir"), "Rien n'échappe à sa loupe. Elle relève chaque indice, pioche une carte de plus, et referme le dossier.", "malin", (False, False), "l'œil des Detectives"),
    "abysse": ("L'Abysse", "leviathan", ("Rubis", "Émeraude"), "Il attend au fond, sans un bruit. Quand il remonte, la table entière est emportée.", "colere", (False, False), "la machine des profondeurs"),
    "zenith": ("Le Zénith", "circle", ("Ambre", "Émeraude"), "Ce qui fane entre ses mains refleurit. Une chanson, et ce qui dormait dans la défausse se relève.", "fier", (False, False), "le soleil de la savane"),
    "rafale": ("La Rafale", "green-steel", ("Émeraude", "Acier"), "Tu la vois passer, jamais s'arrêter. Le temps de lever les yeux, elle a déjà gagné deux Lore.", "clin", (False, False), "l'aile qu'on n'attrape pas"),
    "augure": ("L'Augure", "purple-steel", ("Améthyste", "Acier"), "Le jour, elle dort sur son grimoire. La nuit, elle a déjà lu la fin de la partie avant le premier tour.", "fier", (False, False), "la gargouille au grimoire"),
    "muse": ("La Muse", "yurple", ("Ambre", "Améthyste"), "Sa voix allume les étoiles une à une. Personne ne remarque que la main se vide.", "chante", (False, False), "la flamme qui chante"),
    "chronarque": ("Le Chronarque", "retro", ("Émeraude", "Améthyste"), "Il rejoue l'instant jusqu'à ce qu'il lui convienne. Ta meilleure carte ? Retournée dans ta main.", "malin", (False, False), "la montre qui recule"),
    "regente": ("La Régente", "princesses", ("Ambre", "Émeraude"), "Elle ne court pas : on s'écarte. Au quatrième tour, la couronne est déjà posée.", "fier", (False, False), "la couronne des Princesses"),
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


# ---------- La famille : l'emblème du deck, avec un visage, des bras et l'accessoire de son symbole ----------
DORE, DORE_OMBRE, CLAIR, CLAIR_OMBRE = "#ffd268", "#e09a34", "#fff8e8", "#e3cfa8"
CORPS = "M0 -53L37 -32V12L0 33L-37 12V-32Z"


def disque(x: float, y: float, r: float, c: str, t: float = 1.7) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{NUIT}" stroke-width="{t}"/>'


def cerne(d: str, t: float, c: str) -> str:
    """Un trait cerné de nuit : bras, jambes, manches."""
    return ligne(d, NUIT, t + 3) + ligne(d, c, t)


# Chaque accessoire rend (derrière le corps, sur la tête, dans la main) ; la main tenue est en (-46, 14).
def vigie(a, b):                                                # Detectives : chapeau, loupe
    chapeau = (forme("M-25 -45C-28 -66 -15 -75 0 -70C15 -75 28 -66 25 -45Z", CLAIR) + forme("M-25.500 -53Q0 -46 25.500 -53V-44H-25.500Z", b[1]) + forme("M-43 -43C-32 -52 32 -52 43 -43C41 -34 24 -38 0 -38C-24 -38 -41 -34 -43 -43Z", CLAIR))
    loupe = cerne("M-46 14V2", 4, DORE_OMBRE) + disque(-46, -11, 12.500, DORE) + disque(-46, -11, 8.500, "#d8f0ff", 1.300) + ligne("M-51 -11Q-51 -16 -46 -17", "#fff", 1.800)
    return "", chapeau, loupe


def abysse(a, b):                                               # Leviathan Retro : la crête de la machine, un cristal
    crete = "".join(forme(d, a[1]) for d in ("M-22 -40L-31 -62L-8 -50Z", "M22 -40L31 -62L8 -50Z", "M-12 -46L0 -76L12 -46Z", "M34 -28L52 -34L36 -10Z", "M-34 -28L-52 -34L-36 -10Z"))
    return crete, "", ligne("M-46 14V4", NUIT, 3) + forme("M-46 -20L-37 -8L-42 6H-50L-55 -8Z", b[0]) + ligne("M-55 -8H-37M-46 -20V6", b[1], 1.200)


def zenith(a, b):                                               # Circle of Life : le soleil et la fleur
    rayons = "".join(forme(f"M{p(*polaire(38, t - 9, 0, -12))}L{p(*polaire(60, t, 0, -12))}L{p(*polaire(38, t + 9, 0, -12))}Z", DORE, 1.900) for t in range(-190, 20, 20))
    fleur = cerne("M-46 14C-44 6 -48 2 -46 -8", 2, b[1]) + feuille(-45, 4, 60, b[1], .7) + "".join(disque(*polaire(6.500, t, -46, -13), 4.800, CLAIR, 1.300) for t in range(0, 360, 60)) + disque(-46, -13, 4, DORE, 1.300)
    return rayons, "", fleur


def rafale(a, b):                                               # Émeraude/Acier évasif : ailes et écharpe de vent
    B = "#cbd6e1"
    une = '<g class="aile">' + forme("M30 6C38 -24 56 -44 78 -54C82 -46 80 -40 76 -37C81 -33 79 -26 73 -23C77 -18 73 -11 66 -10C68 -4 61 2 54 1C48 8 36 12 30 6Z", B) + ligne("M76 -37Q60 -30 48 -18M73 -23Q60 -18 50 -9M66 -10Q56 -8 50 -3", NUIT, 1.300) + "</g>"
    bandeau = forme("M-37 -33L0 -54L37 -33V-25L0 -45L-37 -25Z", a[2]) + forme("M0 -58L6 -49L0 -40L-6 -49Z", CLAIR)
    return miroir(une), bandeau, ligne("M-60 6H-48M-64 14H-50M-60 22H-48", CLAIR, 2.400)


def augure(a, b):                                               # Améthyste/Acier : ailes de gargouille, grimoire
    une = forme("M30 4C32 -20 44 -40 66 -54C66 -42 70 -34 80 -30C72 -24 70 -14 73 -4C63 -8 57 -3 56 6C48 0 38 0 30 6Z", melange(a[0], b[0], .5)) + ligne("M34 0C42 -18 52 -34 64 -46M38 2C50 -12 62 -22 74 -27", NUIT, 1.300)
    cornes = miroir(forme("M14 -46C15 -58 22 -66 32 -70C30 -60 31 -50 27 -38Z", CLAIR))
    livre = '<g transform="translate(-46 5)">' + forme("M-17 -10L0 -6L17 -10V12L0 16L-17 12Z", DORE_OMBRE) + forme("M0 -6C-5 -10 -10 -10 -14 -9V8C-10 7 -5 8 0 11C5 8 10 7 14 8V-9C10 -10 5 -10 0 -6Z", CLAIR, 1.500) + ligne("M0 -6V11M-10 -4q4 -1 7 1M-10 1q4 -1 7 1M10 -4q-4 -1 -7 1M10 1q-4 -1 -7 1", a[1], 1.300) + "</g>"
    return miroir(une) + cornes, "", livre


def muse(a, b):                                                 # Ambre/Améthyste : la flamme qui chante
    flammes = forme("M-30 -34C-40 -52 -26 -60 -24 -72C-14 -68 -12 -60 -12 -54C-6 -64 -2 -74 4 -84C8 -70 16 -66 18 -56C22 -60 24 -64 24 -70C36 -60 38 -46 30 -32Z", CLAIR, 1.900) + forme("M-20 -38C-26 -50 -18 -54 -17 -60C-10 -56 -8 -50 -8 -46C-3 -52 0 -58 3 -66C8 -56 13 -52 14 -44C18 -46 20 -50 21 -54C28 -48 27 -42 22 -36Z", DORE, 1)
    note = ligne("M-50 8V-16L-36 -20V4M-50 -10L-36 -14", NUIT, 6) + ligne("M-50 8V-16L-36 -20V4M-50 -10L-36 -14", DORE, 3) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="5" ry="3.800" transform="rotate(-18 {x} {y})" fill="{DORE}" stroke="{NUIT}" stroke-width="1.500"/>' for x, y in ((-53, 9), (-39, 5)))
    return flammes, "", note


def chronarque(a, b):                                           # Rétro vert-violet : la montre qui recule
    remontoir = cerne("M0 -52V-62", 7, DORE) + f'<circle cy="-69" r="6.500" fill="none" stroke="{NUIT}" stroke-width="7"/><circle cy="-69" r="6.500" fill="none" stroke="{DORE}" stroke-width="3.800"/>'
    montre = disque(-46, -5, 15.500, DORE) + disque(-46, -5, 11.500, CLAIR, 1.300) + ligne("M-46 -5L-42 1M-46 -5H-51", NUIT, 2) + ligne("M-39 -6A7.500 7.500 0 0 0 -47 -13", b[1], 2.200) + f'<path d="M-46 -17V-9L-52 -13Z" fill="{b[1]}"/>'
    return remontoir, "", montre


def regente(a, b):                                              # Princesses aggro : couronne, sceptre
    couronne = (forme("M-27 -39L-34 -68L-15 -56L0 -78L15 -56L34 -68L27 -39Q0 -31 -27 -39Z", DORE) + "".join(disque(x, y, 3.800, CLAIR, 1.400) for x, y in ((-34, -69), (0, -79), (34, -69)))
                + forme("M0 -62L5.500 -53L0 -44L-5.500 -53Z", b[1], 1.300) + disque(-16, -46, 3, a[1], 1.200) + disque(16, -46, 3, a[1], 1.200))
    return "", couronne, cerne("M-46 32V-8", 3.400, DORE) + forme("M-46 -28L-37 -16L-46 -3L-55 -16Z", b[1]) + ligne("M-51 -17L-46 -24", b[0], 1.800)


ACCESSOIRES = {"vigie": vigie, "abysse": abysse, "zenith": zenith, "rafale": rafale, "augure": augure, "muse": muse, "chronarque": chronarque, "regente": regente}


def gardien(qui: str, ident: str, visages: list | None = None, bras: tuple = (False, False), objet: bool = True) -> str:
    """Un gardien en (0, 0) : l'emblème de son deck, vivant. visages : [(classe, humeur)], le premier visible. ident : unique dans la page (dégradés). bras : un côté levé = la main libre se lève. objet=False : mains vides."""
    encres, humeur = GARDIENS[qui][2], GARDIENS[qui][4]
    a, b = TEINTES[encres[0]], TEINTES[encres[1]]
    degrade = lambda nom, c: f'<linearGradient id="{nom}-{ident}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{melange(c[1], c[0], .34)}"/><stop offset="1" stop-color="{melange(c[1], c[0], .04)}"/></linearGradient>'
    derriere, coiffe, tenu = ACCESSOIRES[qui](a, b)
    ma, mb = melange(a[1], a[0], .45), melange(b[1], b[0], .45)    # mains aux encres : jamais de gants blancs (Mickey)
    jambes = cerne("M-13 26V49", 6, a[1]) + cerne("M13 26V49", 6, b[1]) + forme("M-9 55H-25C-26 47 -17 45 -9 48Z", DORE_OMBRE) + forme("M9 55H25C26 47 17 45 9 48Z", DORE_OMBRE)
    corps = (f'<path d="{CORPS}" fill="{OR}" stroke="{NUIT}" stroke-width="9" stroke-linejoin="round"/><path d="{CORPS}" fill="{OR}" stroke="{OR}" stroke-width="6" stroke-linejoin="round"/>'
             f'<path d="M0 -53L-37 -32V12L0 33Z" fill="url(#a-{ident})"/><path d="M0 -53L37 -32V12L0 33Z" fill="url(#b-{ident})"/><path d="{CORPS}" fill="none" stroke="{NUIT}" stroke-width="1.600" stroke-linejoin="round"/>')
    libre = cerne("M39 0C48 -4 52 -14 53 -24" if any(bras) else "M39 2C48 6 51 13 48 21", 6, b[1]) + (disque(53, -27, 6, mb) if any(bras) else disque(47, 24, 6, mb))

    def visage(h, k):
        return (oeil(-13.5, -14, 8.6, -1, h, ("#b98a5a", "#5a3a2a", "#2a1810"), k + "g") + oeil(13.5, -14, 8.6, 1, h, ("#b98a5a", "#5a3a2a", "#2a1810"), k + "d")
                + "".join(f'<ellipse cx="{x}" cy="1" rx="5" ry="3" fill="#ff9f8f" opacity=".6"/>' for x in (-25, 25)) + f'<g transform="translate(0 6) scale(1.35)">{bouche(0, 0, 5.500, h)}</g>')
    faces = "".join(f'<g class="{c}"{"" if n == 0 else " opacity=\"0\""}>{visage(h, f"y{n}-{ident}")}</g>' for n, (c, h) in enumerate(visages or [("", humeur)]))
    main = cerne("M-39 2C-46 4 -48 8 -46 14", 6, a[1])
    return (f'<defs>{degrade("a", a)}{degrade("b", b)}</defs><ellipse cx="0" cy="56" rx="34" ry="4.500" fill="{NUIT}" opacity=".18"/>{derriere}{jambes}{libre}{corps}{coiffe}{faces}{main}'
            f'{tenu if objet else ""}{disque(-46, 15, 6, ma)}')


# ---------- Le portrait, pour la galerie de l'Atelier ----------
def portrait(qui: str) -> str:
    """Le personnage seul, sur fond transparent."""
    nom, _, encres, _, humeur, pose, espece = GARDIENS[qui]
    return f'<svg viewBox="0 0 220 200" role="img" aria-label="{nom}, {espece}, aux encres {encres[0]} et {encres[1]}"><g transform="translate(110 116) scale(1.32)">{gardien(qui, "p-" + qui, [("", humeur)], pose)}</g></svg>'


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
