"""Les gardiens d'encre : un par grand deck du chapitre, drapé dans les deux encres de ce deck (28/12/2026).

Personnages originaux : cape à capuche, visage dans l'ombre, regard de lumière. Aucun visage, aucun visuel Disney.
Dessin en SVG pur (dégradés, sans filtre) : le même code sert aux pages, aux animations, aux films et aux images de partage.
Repère d'un gardien : (0, 0) au milieu de la cape, capuche vers -70, ourlet vers 56.
"""
import math

NUIT, OR, OR_CLAIR = "#120d24", "#c9a35a", "#f6dc9a"
# encre : (clair, base, ombre)
TEINTES = {
    "Ambre": ("#ffdf93", "#e79a26", "#8a4a0c"), "Améthyste": ("#dcb8fa", "#8748bd", "#3f1a66"), "Émeraude": ("#a9ecb9", "#2c8f55", "#0c4429"),
    "Rubis": ("#ffb0a6", "#cc2f48", "#6b0d24"), "Saphir": ("#a6dcfb", "#1f7fbd", "#0a3c66"), "Acier": ("#eef3f8", "#8b99a8", "#3c4956"),
}
# id : nom, deck (archétype de meta.json), encres, caractère, humeur du portrait, bras levés du portrait
GARDIENS = {
    "vigie": ("La Vigie", "detectives", ("Ambre", "Saphir"), "Rien ne lui échappe. Elle relève chaque indice, pioche une carte de plus, et referme le dossier.", "malin", (False, True)),
    "abysse": ("L'Abysse", "leviathan", ("Rubis", "Émeraude"), "Il attend au fond, sans un bruit. Quand il remonte, la table entière est emportée.", "colere", (False, False)),
    "zenith": ("Le Zénith", "circle", ("Ambre", "Émeraude"), "Ce qui tombe revient avec lui. Une chanson, et tout ce qui dormait dans la défausse se relève.", "doux", (True, True)),
    "rafale": ("La Rafale", "green-steel", ("Émeraude", "Acier"), "Tu la vois passer, jamais s'arrêter. Le temps de lever les yeux, elle a déjà gagné deux Lore.", "clin", (False, True)),
    "augure": ("L'Augure", "purple-steel", ("Améthyste", "Acier"), "Elle a lu la fin de la partie avant le premier tour. L'armure, c'est pour ceux qui n'y croient pas.", "fier", (False, False)),
    "muse": ("La Muse", "yurple", ("Ambre", "Améthyste"), "Sa voix allume les étoiles une à une. Personne ne remarque que la main se vide.", "chante", (True, False)),
    "chronarque": ("Le Chronarque", "retro", ("Améthyste", "Émeraude"), "Il rejoue l'instant jusqu'à ce qu'il lui convienne. Ta meilleure carte ? Retournée dans ta main.", "malin", (True, False)),
    "regente": ("La Régente", "princesses", ("Ambre", "Émeraude"), "Elle ne court pas : on s'écarte. Au quatrième tour, la couronne est déjà posée.", "fier", (False, False)),
}

CAPE = "M-19 -22C-32 -8 -38 22 -43 50C-36 57 -31 47 -24 53C-17 59 -12 49 -4 55C4 61 9 50 17 54C25 58 31 48 43 50C38 22 32 -8 19 -22Z"
CAPUCHE = "M5 -72C-7 -65 -27 -51 -28 -29C-28 -15 -20 -7 -12 -3C-5 1 5 1 12 -3C20 -7 28 -15 28 -29C28 -44 19 -55 12 -61C9 -64 8 -68 5 -72Z"
OUVERTURE = "M1 -51C-11 -47 -17 -37 -16 -26C-15 -14 -7 -8 0 -7C7 -8 15 -14 16 -26C17 -37 12 -47 1 -51Z"
MOITIE = "M9 -90L80 -90L80 80L-9 80Z"                             # moitié droite, coupée en biais comme le logo


def polaire(r: float, a: float, cx: float = 0, cy: float = 0) -> tuple:
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def p(x: float, y: float) -> str:
    return f"{x:.1f} {y:.1f}"


def etoile(x: float, y: float, r: float, couleur: str = OR_CLAIR, opacite: float = 1) -> str:
    """Étoile à quatre branches : le motif du site."""
    k = r * .16
    return (f'<path d="M{p(x, y - r)}Q{p(x + k, y - k)} {p(x + r, y)}Q{p(x + k, y + k)} {p(x, y + r)}Q{p(x - k, y + k)} {p(x - r, y)}Q{p(x - k, y - k)} {p(x, y - r)}Z" '
            f'fill="{couleur}"{"" if opacite == 1 else f" opacity=\"{opacite}\""}/>')


def regard(humeur: str, g: str, d: str) -> str:
    """Le regard seul porte l'expression : deux lueurs, une par encre. Humeurs : malin, colere, clin, doux, surpris, triste, dort, chante, fier."""
    o = []
    for cote, c in ((-1, g), (1, d)):
        x, y = 7 * cote, -27
        trait = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"'
        if humeur == "dort":
            forme = f'<path d="M{x - 4} {y + 1}q4 3 8 0" {trait}/>'
        elif humeur in ("doux", "chante") or (humeur == "clin" and cote == 1):
            forme = f'<path d="M{x - 4} {y + 1}q4 -4.5 8 0" {trait}/>'
        elif humeur == "surpris":
            forme = f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>'
        else:                                                  # amande : coin intérieur bas (colère, malice) ou haut (tristesse)
            pente = {"colere": 3.4, "malin": 1.8, "clin": 1.2, "fier": .8, "triste": -3}.get(humeur, 1)
            haut = {"colere": 2, "malin": 2.4, "fier": 2.6, "triste": 2.8}.get(humeur, 3)
            xi, xe = x - 4.6 * cote, x + 4.6 * cote
            forme = f'<path d="M{p(xi, y + pente / 2)}Q{p(x, y - haut - pente / 3)} {p(xe, y - pente / 2)}Q{p(x + cote, y + 3)} {p(xi, y + pente / 2)}Z" fill="{c}"/>'
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="8" ry="6" fill="{c}" opacity=".16"/>{forme}')
    if humeur == "chante":
        o.append(f'<ellipse cx="0" cy="-16" rx="2.6" ry="3.4" fill="{g}" opacity=".85"/>')
    if humeur == "surpris":
        o.append(f'<ellipse cx="0" cy="-15.5" rx="1.8" ry="2.2" fill="{g}" opacity=".7"/>')
    return "".join(o)


def manche(cote: int, leve: bool, teinte: str, clair: str) -> tuple:
    """Une manche évasée et sa main : (dessin, x, y de la main)."""
    c = cote
    if leve:
        d = f"M{18 * c} -13C{31 * c} -16 {41 * c} -27 {45 * c} -45L{60 * c} -37C{56 * c} -14 {42 * c} 2 {24 * c} 8Z"
        x, y, ourlet = 54 * c, -46, f"M{45 * c} -45L{60 * c} -37"
    else:
        d = f"M{19 * c} -14C{33 * c} -7 {42 * c} 8 {48 * c} 25L{33 * c} 32C{29 * c} 18 {25 * c} 8 {19 * c} 3Z"
        x, y, ourlet = 43 * c, 33, f"M{48 * c} 25L{33 * c} 32"
    return (f'<circle cx="{x}" cy="{y}" r="4.6" fill="{clair}" stroke="{NUIT}" stroke-width="1.4"/><path d="{d}" fill="{teinte}" stroke="{NUIT}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="{ourlet}" stroke="{OR}" stroke-width="2.4" stroke-linecap="round"/>', x, y)


def halo_soleil(ident: str) -> str:
    rayons = []
    for i in range(16):
        a, long = -90 + i * 22.5, i % 2 == 0
        (x1, y1), (x2, y2), (x3, y3) = polaire(39, a - 5, 0, -30), polaire(62 if long else 51, a, 0, -30), polaire(39, a + 5, 0, -30)
        rayons.append(f"M{p(x1, y1)}L{p(x2, y2)}L{p(x3, y3)}Z")
    feuilles = []
    for i in range(8):                                          # couronne de feuilles entre les rayons
        a = -78 + i * 45
        (x, y), (gx, gy), (bx, by), (dx, dy) = polaire(37, a, 0, -30), polaire(46, a - 9, 0, -30), polaire(57, a, 0, -30), polaire(46, a + 9, 0, -30)
        feuilles.append(f"M{p(x, y)}Q{p(gx, gy)} {p(bx, by)}Q{p(dx, dy)} {p(x, y)}Z")
    return (f'<circle cx="0" cy="-30" r="58" fill="url(#lu-{ident})"/><path d="{"".join(rayons)}" fill="{OR_CLAIR}" stroke="{NUIT}" stroke-width=".8" stroke-linejoin="round"/>'
            f'<path d="{"".join(feuilles)}" fill="#2c8f55" stroke="{NUIT}" stroke-width=".8"/><circle cx="0" cy="-30" r="38" fill="none" stroke="{OR}" stroke-width="2.6"/>')


def cadran(ident: str) -> str:
    marques = "".join(f"M{p(*polaire(46, a, 0, -28))}L{p(*polaire(52 if a % 90 else 41, a, 0, -28))}" for a in range(0, 360, 30))
    tours = []
    for i in range(70):                                         # spirale du temps qui recule
        tours.append(p(*polaire(38 - i * .42, 200 - i * 12, 0, -28)))
    x, y = polaire(47, -52, 0, -28)
    return (f'<circle cx="0" cy="-28" r="58" fill="url(#lu-{ident})"/><circle cx="0" cy="-28" r="54" fill="#1b1236" fill-opacity=".55" stroke="{OR}" stroke-width="2.6"/>'
            f'<path d="M{" L".join(tours)}" fill="none" stroke="#a9ecb9" stroke-width="1.3" opacity=".7"/><path d="{marques}" stroke="{OR_CLAIR}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M0 -28L{p(x, y)}" stroke="{OR_CLAIR}" stroke-width="2.6" stroke-linecap="round"/>' + etoile(0, -82, 7))


def ailes(ident: str) -> str:
    """Deux ailes de lames, acier et émeraude ; classe « aile » : elles battent dans les animations."""
    o = []
    for c in (-1, 1):
        lames = []
        for i, (a, l) in enumerate(((-58, 66), (-40, 74), (-22, 72), (-4, 62), (14, 48))):
            x0, y0 = 16 * c, -14 + i * 4
            tx, ty = x0 + l * math.cos(math.radians(a)) * c, y0 + l * math.sin(math.radians(a))
            nx, ny = -math.sin(math.radians(a)) * 6.5 * c, math.cos(math.radians(a)) * 6.5
            mx, my = x0 + (tx - x0) * .55, y0 + (ty - y0) * .55
            lames.append(f'<path d="M{p(x0, y0)}Q{p(mx - nx, my - ny)} {p(tx, ty)}Q{p(mx + nx, my + ny)} {p(x0, y0)}Z" fill="url(#{"b" if i % 2 else "a"}-{ident})" stroke="{NUIT}" stroke-width="1.1"/>'
                         f'<path d="M{p(x0, y0)}L{p(tx, ty)}" stroke="#fff" stroke-width=".7" opacity=".55"/>')
        o.append(f'<g class="aile">{"".join(reversed(lames))}</g>')
    return "".join(o)


def derriere(qui: str, ident: str) -> str:
    """Ce qui se dresse derrière le gardien : l'emblème de son deck."""
    if qui == "zenith":
        return halo_soleil(ident)
    if qui == "chronarque":
        return cadran(ident)
    if qui == "rafale":
        return ailes(ident)
    if qui == "abysse":                                         # cornes de dragon marin et nageoire dorsale
        cornes = "".join(f'<path d="M{12 * c} -52C{20 * c} -66 {40 * c} -66 {46 * c} -84C{52 * c} -92 {46 * c} -102 {40 * c} -104C{43 * c} -90 {32 * c} -82 {20 * c} -78C{8 * c} -74 {4 * c} -62 {4 * c} -56Z" '
                         f'fill="url(#{"a" if c < 0 else "b"}-{ident})" stroke="{NUIT}" stroke-width="1.5" stroke-linejoin="round"/>'
                         f'<path d="M{18 * c} -66q{5 * c} -2 {5 * c} -10M{28 * c} -71q{4 * c} -3 {3 * c} -9M{37 * c} -78q{4 * c} -4 {1 * c} -9" fill="none" stroke="{OR_CLAIR}" stroke-width="1.3" opacity=".8"/>' for c in (-1, 1))
        nageoires = "".join(f'<path d="M{20 * c} -26L{56 * c} -46Q{49 * c} -34 {58 * c} -26Q{47 * c} -20 {54 * c} -8Q{40 * c} -8 {30 * c} -2Z" fill="url(#{"b" if c < 0 else "a"}-{ident})" stroke="{NUIT}" stroke-width="1.4" stroke-linejoin="round"/>'
                            f'<path d="M{24 * c} -22L{52 * c} -42M{26 * c} -18L{54 * c} -26M{28 * c} -12L{50 * c} -11" stroke="{NUIT}" stroke-width=".9" opacity=".6"/>' for c in (-1, 1))
        return f'<circle cx="0" cy="-30" r="58" fill="url(#lu-{ident})"/>{nageoires}{cornes}'
    if qui == "augure":                                         # croissant de lune et éclats d'acier en orbite
        lune = "M-30 -62A42 42 0 1 0 32 -60A35 35 0 1 1 -30 -62Z"
        eclats = "".join(f'<path d="M{p(x, y - r)}L{p(x + r * .55, y)}L{p(x, y + r)}L{p(x - r * .55, y)}Z" fill="url(#b-{ident})" stroke="{NUIT}" stroke-width="1"/><path d="M{p(x, y - r)}L{p(x, y + r)}" stroke="#fff" stroke-width=".8" opacity=".7"/>'
                         for x, y, r in ((-52, -58, 10), (-61, -28, 7), (54, -60, 9), (62, -30, 11), (0, -100, 8)))
        return (f'<circle cx="0" cy="-34" r="58" fill="url(#lu-{ident})"/><path d="{lune}" transform="rotate(180 1 -36)" fill="{OR_CLAIR}" stroke="{NUIT}" stroke-width="1.2"/>{eclats}')
    if qui == "muse":                                           # portée d'étoiles : une constellation tenue par des fils d'or
        pts = [(-58, -34), (-48, -66), (-20, -86), (14, -94), (44, -76), (60, -44)]
        fils = "M" + "L".join(p(*q) for q in pts)
        portees = "".join(f'<path d="M{p(*polaire(r, 200, 0, -30))}A{r} {r} 0 0 1 {p(*polaire(r, 340, 0, -30))}" fill="none" stroke="{OR}" stroke-width="1" opacity=".6"/>' for r in (40, 46, 52))
        return f'<circle cx="0" cy="-36" r="62" fill="url(#lu-{ident})"/>{portees}<path d="{fils}" fill="none" stroke="{OR_CLAIR}" stroke-width="1.1" opacity=".8"/>' + "".join(etoile(x, y, 8 if i % 2 else 6, "#fff6dc" if i % 2 else "#dcb8fa") for i, (x, y) in enumerate(pts))
    if qui == "regente":                                        # grande collerette de pétales
        petales = []
        for i, a in enumerate(range(-168, 1, 24)):
            (gx, gy), (bx, by), (dx, dy) = polaire(44, a - 13, 0, -14), polaire(60, a, 0, -14), polaire(44, a + 13, 0, -14)
            petales.append(f'<path d="M0 -14Q{p(gx, gy)} {p(bx, by)}Q{p(dx, dy)} 0 -14Z" fill="url(#{"a" if i % 2 else "b"}-{ident})" stroke="{NUIT}" stroke-width="1.2"/><path d="M0 -14L{p(bx, by)}" stroke="{OR_CLAIR}" stroke-width=".8" opacity=".6"/>')
        return f'<circle cx="0" cy="-26" r="58" fill="url(#lu-{ident})"/>' + "".join(petales)
    if qui == "vigie":
        return f'<circle cx="0" cy="-30" r="56" fill="url(#lu-{ident})"/>'
    return ""


def devant(qui: str, ident: str, mains: tuple, objet: bool = True) -> str:
    """Ce qu'il porte ou tient. mains : ((x, y) gauche, (x, y) droite)."""
    (gx, gy), (dx, dy) = mains
    if qui == "vigie":                                          # chapeau d'enquête et lanterne
        chapeau = ('<path d="M-40 -48C-26 -58 -20 -56 -18 -60C-16 -80 -8 -86 2 -82C12 -88 20 -78 20 -60C22 -56 28 -58 42 -46C28 -40 14 -44 0 -44C-14 -44 -28 -40 -40 -48Z" '
                   f'fill="url(#b-{ident})" stroke="{NUIT}" stroke-width="1.7" stroke-linejoin="round"/><path d="M-19 -60C-8 -55 10 -55 20 -60L20 -53C10 -49 -8 -49 -19 -53Z" fill="{OR}"/><path d="M2 -82C0 -76 -2 -72 -8 -68" fill="none" stroke="{NUIT}" stroke-width="1.2" opacity=".6"/>')
        lx, ly = dx, dy + 14
        lanterne = (f'<circle cx="{lx}" cy="{ly + 4}" r="24" fill="url(#lu-{ident})"/><path d="M{lx} {dy + 2}v6M{lx - 7} {ly - 4}Q{lx} {ly - 13} {lx + 7} {ly - 4}Z" fill="{OR}" stroke="{OR}" stroke-width="1.6"/>'
                    f'<rect x="{lx - 7}" y="{ly - 4}" width="14" height="17" rx="2.5" fill="#fff0b8" stroke="{NUIT}" stroke-width="1.4"/><path d="M{lx} {ly - 1}q5 6 0 11q-5 -5 0 -11" fill="#e79a26"/><path d="M{lx - 8} {ly + 13}h16" stroke="{OR}" stroke-width="3" stroke-linecap="round"/>')
        return chapeau + (lanterne if objet else "")
    if qui == "abysse" and objet:                               # trident
        x, y = dx, dy
        return (f'<path d="M{x} 54L{x + 5} -56" stroke="{NUIT}" stroke-width="5.4" stroke-linecap="round"/><path d="M{x} 54L{x + 5} -56" stroke="{OR}" stroke-width="2.8" stroke-linecap="round"/>'
                f'<path d="M{x - 9} -72C{x - 11} -56 {x - 4} -52 {x + 5} -52C{x + 14} -52 {x + 20} -56 {x + 20} -72M{x + 5} -52V-82" fill="none" stroke="{NUIT}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M{x - 9} -72C{x - 11} -56 {x - 4} -52 {x + 5} -52C{x + 14} -52 {x + 20} -56 {x + 20} -72M{x + 5} -52V-82" fill="none" stroke="{OR_CLAIR}" stroke-width="3" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="5" fill="#a9ecb9" stroke="{NUIT}" stroke-width="1.4"/>')
    if qui == "augure":                                         # épaulières et troisième œil
        epaules = "".join(f'<path d="M{13 * c} -12C{20 * c} -24 {37 * c} -20 {40 * c} -3C{32 * c} -7 {24 * c} -6 {17 * c} 0Z" fill="url(#ac-{ident})" stroke="{NUIT}" stroke-width="1.5"/><path d="M{18 * c} -13q{10 * c} -5 {17 * c} 3" fill="none" stroke="#fff" stroke-width="1.3" opacity=".8"/>' for c in (-1, 1))
        return epaules + f'<path d="M0 -62L6 -54L0 -46L-6 -54Z" fill="{OR_CLAIR}" stroke="{NUIT}" stroke-width="1.2"/><ellipse cx="0" cy="-54" rx="1.6" ry="4" fill="{NUIT}"/>'
    if qui == "muse" and objet:                                 # notes de lumière au bout de la main
        x, y = gx, gy
        return (f'<g fill="{OR_CLAIR}"><path d="M{x - 6} {y - 12}v-18l13 -4v17" fill="none" stroke="{OR_CLAIR}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="{x - 9.5}" cy="{y - 12}" rx="4.4" ry="3.4"/><ellipse cx="{x + 3.5}" cy="{y - 16}" rx="4.4" ry="3.4"/></g>')
    if qui == "chronarque" and objet:                           # sablier de poche
        x, y = dx, dy + 9
        return (f'<path d="M{x - 6} {y - 7}h12L{x} {y + 1}ZM{x - 6} {y + 10}h12L{x} {y + 1}Z" fill="#dcb8fa" stroke="{NUIT}" stroke-width="1.2" stroke-linejoin="round"/><path d="M{x - 8} {y - 8}h16M{x - 8} {y + 11}h16" stroke="{OR}" stroke-width="2.6" stroke-linecap="round"/>')
    if qui == "regente":                                        # couronne et sceptre
        x = dx
        return (f'<path d="M-21 -55L-25 -76L-12 -65L1 -84L13 -65L27 -75L22 -54C8 -61 -8 -61 -21 -55Z" fill="{OR_CLAIR}" stroke="{NUIT}" stroke-width="1.6" stroke-linejoin="round"/><circle cx="1" cy="-68" r="3" fill="#2c8f55"/><circle cx="-14" cy="-63" r="2" fill="#cc6a10"/><circle cx="15" cy="-63" r="2" fill="#cc6a10"/>'
                f'<path d="M{x} 54V-8" stroke="{NUIT}" stroke-width="5" stroke-linecap="round"/><path d="M{x} 54V-8" stroke="{OR}" stroke-width="2.6" stroke-linecap="round"/>' + etoile(x, -18, 12) + f'<circle cx="{x}" cy="33" r="5" fill="#a9ecb9" stroke="{NUIT}" stroke-width="1.4"/>')
    if qui == "zenith":
        return "".join(f'<circle cx="{x}" cy="{y - 12}" r="13" fill="url(#lu-{ident})"/>' + etoile(x, y - 12, 9, c) for x, y, c in ((gx, gy, OR_CLAIR), (dx, dy, "#a9ecb9")))
    return ""


def gardien(qui: str, ident: str, visages: list | None = None, bras: tuple = (False, False), objet: bool = True) -> str:
    """Un gardien en (0, 0). visages : [(classe, humeur)], le premier visible. ident : unique dans la page (dégradés). objet=False : sans ce qu'il tient à la main."""
    _, _, encres, _, humeur, _ = GARDIENS[qui]
    (ac, ab, ao), (bc, bb, bo) = TEINTES[encres[0]], TEINTES[encres[1]]
    visages = visages or [("", humeur)]

    def degrade(nom, c, b, o):
        return f'<linearGradient id="{nom}-{ident}" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{c}"/><stop offset=".38" stop-color="{b}"/><stop offset="1" stop-color="{o}"/></linearGradient>'
    defs = (degrade("a", ac, ab, ao) + degrade("b", bc, bb, bo) + (degrade("ac", *TEINTES["Acier"]) if qui == "augure" else "")
            + f'<radialGradient id="lu-{ident}"><stop offset="0" stop-color="{ac}" stop-opacity=".75"/><stop offset="1" stop-color="{bb}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="vi-{ident}" cy=".62"><stop offset="0" stop-color="#2a1f4d"/><stop offset="1" stop-color="{NUIT}"/></radialGradient>'
            f'<clipPath id="mo-{ident}"><path d="{MOITIE}"/></clipPath><clipPath id="ca-{ident}"><path d="{CAPE}"/></clipPath>')
    mg, gx, gy = manche(-1, bras[0], f"url(#a-{ident})", ac)
    md, dx, dy = manche(1, bras[1], f"url(#b-{ident})", bc)
    plis = ('<g fill="none" stroke-linecap="round"><path d="M-14 -6C-20 14 -24 34 -26 52M-5 2C-7 20 -8 38 -9 54M13 -6C19 14 24 34 27 52M5 2C7 20 10 38 12 54" stroke="#0a0618" stroke-width="2.6" opacity=".32"/>'
            '<path d="M-18 -8C-26 12 -31 32 -34 50M-9 2C-12 20 -14 36 -16 52M9 0C12 18 16 36 19 53M18 -8C25 10 31 30 35 49" stroke="#fff" stroke-width="1.1" opacity=".38"/></g>')
    corps = (f'<path d="{CAPE}" fill="url(#a-{ident})"/><g clip-path="url(#mo-{ident})"><path d="{CAPE}" fill="url(#b-{ident})"/></g><g clip-path="url(#ca-{ident})">{plis}<path d="M-46 44C-20 60 20 60 46 44V70H-46Z" fill="{NUIT}" opacity=".35"/></g>'
             f'<path d="M1.5 -4L-5.8 55" stroke="{OR}" stroke-width="1.8"/><path d="{CAPE}" fill="none" stroke="{NUIT}" stroke-width="1.8" stroke-linejoin="round"/>')
    tete = (f'<path d="{CAPUCHE}" fill="url(#a-{ident})"/><g clip-path="url(#mo-{ident})"><path d="{CAPUCHE}" fill="url(#b-{ident})"/></g>'
            f'<path d="M5 -72C-3 -62 -20 -50 -22 -30M8 -66C16 -56 23 -46 23 -30" fill="none" stroke="#fff" stroke-width="1.2" opacity=".45" stroke-linecap="round"/><path d="{CAPUCHE}" fill="none" stroke="{NUIT}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="{OUVERTURE}" fill="url(#vi-{ident})" stroke="{OR}" stroke-width="2"/>')
    faces = "".join(f'<g class="{c}"{"" if i == 0 else " opacity=\"0\""}>{regard(h, ac, bc)}</g>' for i, (c, h) in enumerate(visages))
    fermoir = f'<path d="M0 -8L6 -1L0 7L-6 -1Z" fill="{OR_CLAIR}" stroke="{NUIT}" stroke-width="1.4"/><path d="M0 -4.6L2.8 -1L0 3L-2.8 -1Z" fill="{NUIT}" opacity=".55"/>'
    sol = f'<ellipse cx="-14" cy="56" rx="34" ry="6" fill="{ab}" opacity=".3"/><ellipse cx="16" cy="57" rx="34" ry="6" fill="{bb}" opacity=".3"/><ellipse cx="0" cy="56" rx="36" ry="5" fill="{NUIT}" opacity=".45"/>'
    return f'<defs>{defs}</defs>{sol}{derriere(qui, ident)}{corps}{mg}{md}{tete}{faces}{fermoir}{devant(qui, ident, ((gx, gy), (dx, dy)), objet)}'


def portrait(qui: str) -> str:
    """Portrait en vitrail : fond de nuit, arche d'or, le gardien devant."""
    nom, _, encres, _, humeur, pose = GARDIENS[qui]
    (_, ab, ao), (_, bb, bo) = TEINTES[encres[0]], TEINTES[encres[1]]
    i = "p-" + qui
    ciel = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x, y, r, o in ((38, 60, 1, .7), (60, 34, .8, .5), (182, 52, 1.1, .8), (160, 28, .8, .5), (30, 120, .9, .5), (192, 116, 1, .6), (110, 20, 1, .7)))
    arche = "M14 246V104C14 50 54 14 110 14C166 14 206 50 206 104V246Z"
    return (f'<svg viewBox="0 0 220 260" role="img" aria-label="{nom}, aux encres {encres[0]} et {encres[1]}"><defs><clipPath id="ar-{i}"><path d="{arche}"/></clipPath>'
            f'<radialGradient id="ci-{i}" cy=".42"><stop offset="0" stop-color="#3a2c69"/><stop offset="1" stop-color="{NUIT}"/></radialGradient></defs>'
            f'<g clip-path="url(#ar-{i})"><rect width="220" height="260" fill="url(#ci-{i})"/><path d="M0 200Q55 168 110 196V260H0Z" fill="{ao}" opacity=".75"/><path d="M110 196Q165 168 220 200V260H110Z" fill="{bo}" opacity=".75"/>'
            f'<path d="M0 226Q110 200 220 226V260H0Z" fill="{NUIT}" opacity=".65"/>{ciel}<g transform="translate(110 160) scale(1.22)">{gardien(qui, i, [("", humeur)], pose)}</g></g>'
            f'<path d="{arche}" fill="none" stroke="{OR}" stroke-width="3"/><path d="M20 241V105C20 54 58 20 110 20C162 20 200 54 200 105V241Z" fill="none" stroke="{OR_CLAIR}" stroke-width=".8" opacity=".7"/>'
            f'<path d="M14 246h96" stroke="{ab}" stroke-width="5"/><path d="M110 246h96" stroke="{bb}" stroke-width="5"/></svg>')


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
    import random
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
