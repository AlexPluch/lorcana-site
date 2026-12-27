"""Strips de « L'Atelier d'encre » : des cases dessinées en SVG à partir de assets/strips.json.

Personnages originaux (aucun personnage ni visuel Disney) : Noé le débutant, Margaux la joueuse aguerrie,
et Goutte, une goutte d'encre qui commente. Chargé par site.py (importlib) : rien à lancer à part.
Une case = 400 × 300 : bulles en haut, personnages au milieu, table en bas.
"""
from html import escape as e

# Logo 32 × 32 : un disque coupé en deux encres (comme un deck), « 1 » sur l'Ambre et « 9 » sur l'Améthyste. Chiffres en tracés : aucune police à charger.
LOGO = ('<circle cx="16" cy="16" r="15" fill="#ffc24a"/><path d="M18.1 1.15A15 15 0 1 1 12.5 30.6Z" fill="#5a2c91"/>'
        '<path d="M8 12.6 11 10v12M8 22h5.4" fill="none" stroke="#1b0f1c" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<g fill="none" stroke="#fffaf0" stroke-width="2.4" stroke-linecap="round"><circle cx="21.2" cy="13.8" r="3.9"/><path d="M25.1 13.8c.2 4.9-1.8 7.9-5.7 8.2"/></g>')


def signature(x: float, y: float, taille: float, couleur: str, sur_clair: bool = False, nom_long: bool = False) -> str:
    """Logo et adresse du site (nom_long : « 19 Lore » à la place), centrés sur x ; y = ligne de base du nom. Sert aux strips, aux vidéos et à l'image de partage.
    sur_clair : sans effet depuis que le logo porte son propre fond, gardé pour les épisodes qui le passent."""
    disque, blanc, nom = taille * 1.15, taille * .22, taille * (3.35 if nom_long else 3.75)
    g = x - (disque + blanc + nom) / 2
    return (f'<g><g transform="translate({g:.1f} {y - taille * .98:.1f}) scale({disque / 32:.4f})">{LOGO}</g>'
            f'<text x="{g + disque + blanc:.1f}" y="{y}" font-size="{taille}" font-weight="700" fill="{couleur}">{"19 Lore" if nom_long else "19lore.fr"}</text></g>')


L, H = 400, 300
TETE_Y = 150                                                   # centre de la tête des joueurs
PEAU = {"noe": "#f2c7a0", "margaux": "#c98e64"}
HAUT = {"noe": "#e2763a", "margaux": "#2f8f83"}               # couleur du pull
CHEVEUX = {"noe": "#5a3a22", "margaux": "#1f1a2e"}
NOMS = {"noe": "Noé", "margaux": "Margaux", "goutte": "Goutte"}
DECORS = {"table": ("#f6ecd9", "#e9dcc2"), "boutique": ("#e8eef6", "#d3deec"), "nuit": ("#2a2350", "#352d63"), "tournoi": ("#f3e6ef", "#e6d2e1")}
HUMEURS = {"joie", "fier", "surpris", "triste", "blase", "neutre", "decide"}
GESTES = {"repos", "brandit", "cartes", "montre", "tete", "bras"}


def bouche(x: float, y: float, humeur: str) -> str:
    trait = 'fill="none" stroke="#3a2230" stroke-width="3" stroke-linecap="round"'
    if humeur in ("joie", "fier"):
        large = 12 if humeur == "joie" else 9
        return f'<path d="M{x - large} {y - 2}q{large} {12 if humeur == "joie" else 7} {large * 2} {0 if humeur == "joie" else -5}" {trait}/>'
    if humeur == "surpris":
        return f'<ellipse cx="{x}" cy="{y + 3}" rx="6" ry="8" fill="#3a2230"/>'
    if humeur == "triste":
        return f'<path d="M{x - 10} {y + 6}q10 -9 20 0" {trait}/>'
    if humeur == "blase":
        return f'<path d="M{x - 9} {y + 3}h18" {trait}/>'
    if humeur == "decide":
        return f'<path d="M{x - 10} {y + 2}q10 4 20 -2" {trait}/>'
    return f'<path d="M{x - 8} {y + 1}q8 5 16 0" {trait}/>'


def yeux(x: float, y: float, humeur: str, regard: int, ecart: float = 13, taille: float = 1) -> str:
    sortie = []
    for c in (x - ecart, x + ecart):
        if humeur == "blase":                                   # paupières mi-closes
            sortie.append(f'<path d="M{c - 7 * taille} {y}h{14 * taille}" stroke="#3a2230" stroke-width="3" stroke-linecap="round"/>'
                          f'<circle cx="{c + 2 * regard}" cy="{y + 3}" r="{3 * taille}" fill="#3a2230"/>')
            continue
        r = 7.5 if humeur == "surpris" else 6
        sortie.append(f'<ellipse cx="{c}" cy="{y}" rx="{r * taille}" ry="{(r + 1.5) * taille}" fill="#fff" stroke="#3a2230" stroke-width="1.5"/>'
                      f'<circle cx="{c + 2.5 * regard * taille}" cy="{y + 1}" r="{3.2 * taille}" fill="#3a2230"/>')
    if humeur == "triste":
        sortie.append(f'<path d="M{x - ecart - 8} {y - 12}l12 -4M{x + ecart + 8} {y - 12}l-12 -4" stroke="#3a2230" stroke-width="2.5" stroke-linecap="round"/>')
    if humeur in ("surpris", "decide"):
        h = -16 if humeur == "surpris" else -11
        sortie.append(f'<path d="M{x - ecart - 7} {y + h}q7 -4 14 0M{x + ecart - 7} {y + h}q7 -4 14 0" fill="none" stroke="#3a2230" stroke-width="2.5" stroke-linecap="round"/>')
    return "".join(sortie)


def carte(x: float, y: float, angle: float = 0, brille: bool = False, l: float = 26, h: float = 36) -> str:
    """Un dos de carte générique (pas celui du jeu) ; brille = carte rare qui scintille."""
    fond = "url(#irise)" if brille else "#4b2a6b"
    etoiles = "".join(f'<path d="M{x + dx} {y + dy - 6}l1.6 4.4 4.4 1.6-4.4 1.6-1.6 4.4-1.6-4.4-4.4-1.6 4.4-1.6z" fill="#ffd45a"/>'
                      for dx, dy in ((-l, -6), (l + 2, 4), (-l + 6, h - 2), (l - 2, -h + 8))) if brille else ""
    return (f'<g transform="rotate({angle} {x} {y})"><rect x="{x - l / 2}" y="{y - h / 2}" width="{l}" height="{h}" rx="3" fill="{fond}" stroke="#d8b25a" stroke-width="2"/>'
            f'<path d="M{x} {y - 7}l2.5 7-2.5 7-2.5-7z" fill="#d8b25a"/></g>{etoiles}')


def joueur(qui: str, x: float, humeur: str = "neutre", geste: str = "repos", regard: int = 0) -> str:
    peau, haut, cheveux, y = PEAU[qui], HAUT[qui], CHEVEUX[qui], TETE_Y
    corps = f'<path d="M{x - 46} 300v-88q0-26 26-26h40q26 0 26 26v88z" fill="{haut}"/>'
    if qui == "noe":                                            # capuche et mèches en bataille
        corps += f'<path d="M{x - 22} 188q22 14 44 0" fill="none" stroke="#b9582a" stroke-width="5" stroke-linecap="round"/>'
        coiffe = (f'<path d="M{x - 35} {y - 6}q-2-38 35-40 38 2 35 40-8-16-14-14 4-10-10-14-6 12-14 6-8 10-14 4z" fill="{cheveux}"/>')
        lunettes = ""
    else:                                                       # chignon et lunettes
        corps += f'<path d="M{x - 16} 186l16 16 16-16" fill="none" stroke="#1f6a61" stroke-width="5" stroke-linejoin="round"/>'
        coiffe = (f'<circle cx="{x}" cy="{y - 42}" r="14" fill="{cheveux}"/>'
                  f'<path d="M{x - 36} {y + 4}q-6-44 36-42 42-2 36 42-6-24-36-26-30 2-36 26z" fill="{cheveux}"/>')
        lunettes = (f'<g fill="none" stroke="#3a2230" stroke-width="2.5"><circle cx="{x - 13}" cy="{y}" r="10"/><circle cx="{x + 13}" cy="{y}" r="10"/>'
                    f'<path d="M{x - 3} {y}h6"/></g>')
    tete = (f'<rect x="{x - 9}" y="{y + 28}" width="18" height="14" fill="{peau}"/>'
            f'<circle cx="{x}" cy="{y}" r="35" fill="{peau}"/>{coiffe}'
            f'{yeux(x, y, humeur, regard)}{lunettes}{bouche(x, y + 17, humeur)}'
            f'<circle cx="{x - 22}" cy="{y + 12}" r="5" fill="#e88" opacity=".35"/><circle cx="{x + 22}" cy="{y + 12}" r="5" fill="#e88" opacity=".35"/>')
    bras, devant = "", ""
    trait = f'stroke="{haut}" stroke-width="16" stroke-linecap="round" fill="none"'
    main = lambda mx, my: f'<circle cx="{mx}" cy="{my}" r="9" fill="{peau}"/>'
    sens = regard or 1
    if geste == "brandit":                                     # une carte brandie au-dessus de la tête
        mx, my = x + 60 * sens, y + 22                          # à hauteur du visage : les bulles restent au-dessus
        bras = f'<path d="M{x + 34 * sens} 214Q{x + 62 * sens} 214 {mx} {my + 10}" {trait}/>'
        devant = carte(mx, my - 20, 8 * sens, brille=True, l=32, h=44) + main(mx, my + 6)
    elif geste == "cartes":                                    # une main de cartes en éventail
        devant = "".join(carte(x - 18 + 12 * i, 222, -24 + 16 * i, l=22, h=32) for i in range(4))
        devant += main(x - 20, 238) + main(x + 20, 238)
        bras = f'<path d="M{x - 40} 214Q{x - 36} 240 {x - 20} 240M{x + 40} 214Q{x + 36} 240 {x + 20} 240" {trait}/>'
    elif geste == "montre":                                    # désigne quelque chose sur le côté
        mx = x + 66 * sens
        bras = f'<path d="M{x + 36 * sens} 210Q{x + 50 * sens} 200 {mx} 196" {trait}/>'
        devant = main(mx, 196) + f'<path d="M{mx + 6 * sens} 194h14" stroke="{peau}" stroke-width="7" stroke-linecap="round"/>'
    elif geste == "tete":                                      # mains sur la tête
        bras = f'<path d="M{x - 40} 214Q{x - 62} 170 {x - 30} {y - 26}M{x + 40} 214Q{x + 62} 170 {x + 30} {y - 26}" {trait}/>'
        devant = main(x - 30, y - 28) + main(x + 30, y - 28)
    elif geste == "bras":                                      # bras levés de joie
        bras = f'<path d="M{x - 40} 212Q{x - 70} 180 {x - 64} {y - 40}M{x + 40} 212Q{x + 70} 180 {x + 64} {y - 40}" {trait}/>'
        devant = main(x - 64, y - 44) + main(x + 64, y - 44)
    return f'<g>{bras}{corps}{tete}{devant}</g>'


def goutte(x: float, y: float, humeur: str = "neutre", regard: int = 0, taille: float = 1) -> str:
    """Goutte, la goutte d'encre qui commente : la forme du logo du site, avec un visage."""
    s = taille
    forme = (f'<path d="M{x} {y - 40 * s}C{x - 14 * s} {y - 18 * s} {x - 28 * s} {y - 6 * s} {x - 28 * s} {y + 10 * s}'
             f'a{28 * s} {26 * s} 0 0 0 {56 * s} 0C{x + 28 * s} {y - 6 * s} {x + 14 * s} {y - 18 * s} {x} {y - 40 * s}z" fill="url(#encre)" stroke="#2a1440" stroke-width="2"/>')
    reflet = f'<path d="M{x - 16 * s} {y}q2-12 10-20" fill="none" stroke="#fff" stroke-width="{3 * s}" stroke-linecap="round" opacity=".6"/>'
    etoile = f'<path d="M{x + 18 * s} {y - 30 * s}l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#ffd45a"/>'
    visage = yeux(x, y + 8 * s, humeur, regard, ecart=9 * s, taille=.8 * s) + bouche(x, y + 24 * s, humeur).replace('stroke="#3a2230"', 'stroke="#fff"').replace('fill="#3a2230"', 'fill="#fff"')
    return f'<g>{forme}{reflet}{etoile}{visage}</g>'


def lignes(texte: str, largeur: int) -> list:
    """Coupe le texte d'une bulle en lignes d'environ `largeur` caractères (la police de 17 px fait ~8,4 px par caractère)."""
    sortie, ligne = [], ""
    for mot in texte.split():
        if ligne and len(ligne) + 1 + len(mot) > largeur:
            sortie.append(ligne)
            ligne = mot
        else:
            ligne = f"{ligne} {mot}".strip()
    return sortie + [ligne] if ligne else sortie


def mesurer(texte: str, largeur_max: int) -> tuple:
    """(lignes, largeur, hauteur) d'une bulle."""
    rangs = lignes(texte, largeur_max)
    return rangs, min(L - 16, max(70, max(len(r) for r in rangs) * 8.4 + 26)), len(rangs) * 21 + 16


def bulle(texte: str, cx: float, haut: float, vers: tuple | None, criee: bool = False, largeur_max: int = 40) -> tuple:
    """Bulle centrée sur cx, en haut à `haut` ; la pointe va vers `vers` (x, y). Renvoie (svg, (x, y, largeur, hauteur))."""
    rangs, w, h = mesurer(texte, largeur_max)
    x = min(max(cx - w / 2, 8), L - 8 - w)
    queue = ""
    if vers:
        bx = min(max(vers[0], x + 18), x + w - 18)
        queue = f'<path d="M{bx - 9} {haut + h - 2}L{vers[0]} {vers[1]}L{bx + 9} {haut + h - 2}z" fill="#fff" stroke="#2a1d3a" stroke-width="2" stroke-linejoin="round"/>'
        queue += f'<path d="M{bx - 8} {haut + h - 1.5}h16" stroke="#fff" stroke-width="3"/>'
    cadre = (f'<rect x="{x}" y="{haut}" width="{w}" height="{h}" rx="{6 if criee else 16}" fill="#fff" stroke="#2a1d3a" stroke-width="{3 if criee else 2}"/>')
    txt = "".join(f'<tspan x="{x + w / 2}" dy="{0 if i == 0 else 21}">{e(r)}</tspan>' for i, r in enumerate(rangs))
    poids = ' font-weight="700"' if criee else ""
    return (f'<g>{cadre}{queue}<text x="{x + w / 2}" y="{haut + 23}" text-anchor="middle" font-size="17"{poids} fill="#221c35">{txt}</text></g>', (x, haut, w, h))


DEFS = ('<defs><linearGradient id="encre" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7b3fb0"/><stop offset="1" stop-color="#3b1c5e"/></linearGradient>'
        '<linearGradient id="irise" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".5" stop-color="#b98bff"/><stop offset="1" stop-color="#7fe0ff"/></linearGradient></defs>')


def case(c: dict, n: int, total: int, ep: str) -> str:
    """Une case : décor, table, personnages, Goutte, bulles et légende. Les identifiants de dégradé sont propres à la case."""
    fond, motif = DECORS[c.get("decor", "table")]
    corps = [f'<rect width="{L}" height="{H}" fill="{fond}"/>']
    if c.get("decor") == "boutique":
        corps += [f'<rect x="{x}" y="40" width="70" height="120" rx="4" fill="{motif}"/>' for x in (20, 310)]
    elif c.get("decor") == "nuit":
        corps += [f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff" opacity=".7"/>' for x, y in ((40, 30), (120, 70), (300, 40), (360, 90), (220, 20), (80, 110))]
    elif c.get("decor") == "tournoi":
        corps += [f'<path d="M0 {y}h{L}" stroke="{motif}" stroke-width="10"/>' for y in (60, 120)]
    acteurs, tetes = [], {}
    for a in c.get("acteurs", []):
        qui, x = a["qui"], a["x"]
        if qui == "goutte":
            y = a.get("y", 200)
            acteurs.append(goutte(x, y, a.get("humeur", "neutre"), a.get("regard", 0), a.get("taille", 1)))
            tetes[qui] = (x, y - 44 * a.get("taille", 1))
        else:
            acteurs.append(joueur(qui, x, a.get("humeur", "neutre"), a.get("geste", "repos"), a.get("regard", 0)))
            tetes[qui] = (x, TETE_Y - 40)
    goutte_devant = [s for a, s in zip(c.get("acteurs", []), acteurs) if a["qui"] == "goutte"]
    corps += [s for a, s in zip(c.get("acteurs", []), acteurs) if a["qui"] != "goutte"]
    corps.append(f'<rect y="258" width="{L}" height="42" fill="#8a5a3b"/><rect y="258" width="{L}" height="6" fill="#a87250"/>')
    corps += [carte(x, 280, a, l=22, h=30) for x, a in c.get("table", [])]
    corps += goutte_devant
    haut, texte_alt = 8, []
    if c.get("legende"):
        corps.append(f'<rect x="8" y="8" width="{len(c["legende"]) * 7.2 + 20}" height="26" rx="4" fill="#ffd45a" stroke="#2a1d3a" stroke-width="1.5"/>'
                     f'<text x="18" y="26" font-size="14" font-weight="700" fill="#221c35">{e(c["legende"])}</text>')
        haut = 42
        texte_alt.append(c["legende"])
    # Placement : plusieurs personnages parlent → bulles plus étroites, chacune au-dessus de celui qui parle,
    # posée le plus haut possible sans chevaucher les précédentes, et toujours un peu plus bas que la précédente (ordre de lecture).
    bulles = c.get("bulles", [])
    parleurs = {b["qui"] for b in bulles}
    largeur = 40 if len(parleurs) < 2 else 18
    posees, precedent, bas_max = [], haut - 30, 0
    for b in bulles:
        qui = b["qui"]
        cible = tetes.get(qui)
        if qui not in NOMS or cible is None:
            raise SystemExit(f"strips.json, {ep}, case {n} : bulle d'un personnage absent : {qui}")
        _, w, h = mesurer(b["texte"], largeur)
        cx = b.get("x", cible[0])
        x = min(max(cx - w / 2, 8), L - 8 - w)
        y = max(haut, precedent + 30)                           # nettement plus bas que la précédente : on la lit après
        for (px, py, pw, ph) in posees:                         # descend sous toute bulle déjà posée qu'elle chevaucherait
            if x < px + pw + 2 and px < x + w + 2 and y < py + ph + 8:
                y = max(y, py + ph + 8)
        svg, rect = bulle(b["texte"], cx, y, (cible[0], cible[1] - 4), b.get("criee", False), largeur)
        corps.append(svg)
        posees.append(rect)
        precedent, bas_max = y, max(bas_max, y + h)
        texte_alt.append(f'{NOMS[qui]} : {b["texte"]}')
    for a in c.get("acteurs", []):
        if a["qui"] != "goutte" and (a.get("humeur", "neutre") not in HUMEURS or a.get("geste", "repos") not in GESTES):
            raise SystemExit(f"strips.json, {ep}, case {n} : humeur ou geste inconnu pour {a['qui']}")
    if bas_max > 126:                                           # bas des bulles : au-dessus des têtes
        raise SystemExit(f"strips.json, {ep}, case {n} : trop de texte, les bulles descendent sur les visages")
    alt = f"Case {n} sur {total}. " + " ".join(texte_alt)
    svg = f'<svg viewBox="0 0 {L} {H}" role="img" aria-label="{e(alt)}" xmlns="http://www.w3.org/2000/svg" font-family="Trebuchet MS, system-ui, sans-serif">{DEFS}{"".join(corps)}{signature(178, H - 14, 13, "#fffaf0") if n == total else ""}</svg>'
    return svg.replace('id="encre"', f'id="encre-{ep}-{n}"').replace("url(#encre)", f"url(#encre-{ep}-{n})").replace('id="irise"', f'id="irise-{ep}-{n}"').replace("url(#irise)", f"url(#irise-{ep}-{n})")


def episode(ep: dict) -> list:
    """Les cases d'un épisode, en SVG."""
    return [case(c, i, len(ep["cases"]), ep["id"]) for i, c in enumerate(ep["cases"], 1)]


# ---------- Les esprits d'encre : un esprit par encre, dessinés à la plume et à l'aquarelle ----------
# Inspiration (sans rien recopier) : les esprits élémentaires dessinés à la main des RPG des années 90 (trait d'encre,
# aquarelle, spirales) et l'identité de couleur des jeux de cartes (chaque encre a son caractère).
import math

T = "#3b2416"                                                   # encre du trait
ESPRITS = {   # id : nom, encre, clair, base, ombre, iris, caractère
    "aurore": ("Aurore", "Ambre", "#ffe6a8", "#f2aa3d", "#b86e16", "#a8620f", "Douce et chanteuse, elle soigne ses amis et porte la lumière. Elle déteste qu'on la presse."),
    "mirage": ("Mirage", "Améthyste", "#e3cdf7", "#9b66d6", "#5a2c91", "#6b3aa8", "Elle voit trois tours à l'avance et ne le dit jamais. Son troisième œil ne dort pas."),
    "zephyrine": ("Zéphyrine", "Émeraude", "#c3f0b6", "#4caf6e", "#1f6e45", "#2f8a4a", "Rapide et farceuse, toujours là où on ne l'attend pas. Personne ne l'a jamais attrapée."),
    "flammeche": ("Flammèche", "Rubis", "#ffc8a3", "#f07a4a", "#b8361f", "#c43d24", "Fonce d'abord, réfléchit ensuite. Défie tout ce qui bouge, et parfois ce qui vole."),
    "ondin": ("Ondin", "Saphir", "#c4e5fb", "#4f9ee0", "#1f5a99", "#1c4f86", "Compte tout, prévoit tout, range ses objets par ordre de coût. Il a toujours une encre d'avance."),
    "boulon": ("Boulon", "Acier", "#e2e7ec", "#9ba7b3", "#55616d", "#3e4a56", "Solide, têtu, increvable. Il ne recule jamais, il attend que l'autre s'use."),
}
FILTRES = ('<filter id="tremble"><feTurbulence type="fractalNoise" baseFrequency=".06" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="2.2"/></filter>'
           '<filter id="aqua" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="9" result="n"/>'
           '<feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter>'
           '<filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="2"/>'
           '<feColorMatrix values="0 0 0 0 .23 0 0 0 0 .14 0 0 0 0 .08 0 0 0 .55 -.1"/></filter>')


def spirale(cx: float, cy: float, r: float, tours: float = 1.6, sens: int = 1) -> str:
    pts = []
    for i in range(61):
        a = i / 60 * tours * 2 * math.pi
        rr = r * (1 - i / 66)
        pts.append((cx + sens * rr * math.cos(a), cy + rr * math.sin(a)))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def trait(d: str, w: float = 3.2, fill: str = "none") -> str:
    return f'<path d="{d}" fill="{fill}" stroke="{T}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" filter="url(#tremble)"/>'


def rond(x: float, y: float, r: float) -> str:
    return f"M{x - r:.1f} {y:.1f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0"


GOUTTE = "M0 -44C-12 -22 -34 -6 -34 16C-34 38 -18 48 0 48C18 48 34 38 34 16C34 -6 12 -22 0 -44z"


def corps_esprit(ident: str, clair: str, base: str, ombre: str) -> str:
    hach = "".join(f'<path d="M{-10 + i * 6} 60l34 -34" stroke="{T}" stroke-width="1.2" opacity=".35"/>' for i in range(-4, 9))
    return (f'<clipPath id="cb-{ident}"><path d="{GOUTTE}"/></clipPath><clipPath id="co-{ident}"><ellipse cx="26" cy="28" rx="30" ry="40"/></clipPath>'
            f'<path d="{GOUTTE}" fill="{base}" filter="url(#aqua)"/>'
            f'<g clip-path="url(#cb-{ident})"><ellipse cx="26" cy="28" rx="30" ry="40" fill="{ombre}" opacity=".75" filter="url(#aqua)"/>'
            f'<g clip-path="url(#co-{ident})">{hach}</g><ellipse cx="-12" cy="-2" rx="15" ry="22" fill="{clair}" opacity=".8" filter="url(#aqua)"/>'
            f'<rect x="-40" y="-50" width="80" height="100" filter="url(#grain)" opacity=".45"/></g>' + trait(GOUTTE, 3.4)
            + '<path d="M-21 4q2 -14 10 -24" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" opacity=".8"/>')


def visage_esprit(humeur: str, iris: str) -> str:
    """Yeux, sourcils et bouche. Humeurs : malin, colere, clin, doux, surpris, triste, dort, chante, fier."""
    o = []
    for dx in (-12, 12):
        if humeur in ("doux", "dort") or (humeur == "clin" and dx == 12):
            o.append(trait(f"M{dx - 7} 6q7 {6 if humeur == 'dort' else -6} 14 0", 2.6))
            continue
        r = 1.18 if humeur == "surpris" else 1
        o.append(f'<ellipse cx="{dx}" cy="6" rx="{7.5 * r}" ry="{9 * r}" fill="#fffaf0"/><ellipse cx="{dx + 1.5}" cy="8" rx="4.8" ry="6.4" fill="{iris}"/>'
                 f'<ellipse cx="{dx + 1.8}" cy="9" rx="2.4" ry="3.4" fill="{T}"/><circle cx="{dx + 3.5}" cy="5" r="1.8" fill="#fff"/>')
        if humeur == "malin":
            o.append(trait(f"M{dx - 7} 1q7 -4 14 0", 2.2))
    sourcils = {"colere": "M-21 -6l12 5M21 -6l-12 5", "triste": "M-21 -3l12 -5M21 -3l-12 -5", "surpris": "M-20 -10q8 -6 16 0M4 -10q8 -6 16 0",
                "fier": "M-20 -6q8 -4 14 0M6 -6q8 -4 14 0"}
    if humeur in sourcils:
        o.append(trait(sourcils[humeur], 3))
    bouches = {"colere": "M-7 24q7 -3 14 0", "triste": "M-8 27q8 -7 16 0", "dort": "M-4 25q4 2 8 0", "fier": "M-8 22q8 6 16 -2",
               "malin": "M-8 22q8 8 16 -1", "clin": "M-8 22q8 8 16 -1"}
    if humeur in ("doux", "chante", "surpris"):
        o.append(f'<path d="{"M-9 21q9 12 18 0z" if humeur == "doux" else rond(0, 25, 5 if humeur == "chante" else 4)}" fill="{T}"/>')
        if humeur == "doux":
            o.append('<path d="M-4 26q4 4 8 0" fill="#ff8aa8"/>')
    else:
        o.append(trait(bouches.get(humeur, "M-8 22q8 8 16 -1"), 2.6))
    o.append('<ellipse cx="-22" cy="22" rx="6" ry="3.5" fill="#ff7f8f" opacity=".45"/><ellipse cx="22" cy="22" rx="6" ry="3.5" fill="#ff7f8f" opacity=".45"/>')
    return "".join(o)


def pieds(base: str, ombre: str) -> str:
    return "".join(f'<ellipse cx="{dx}" cy="49" rx="11" ry="6" fill="{ombre}"/>' + trait(f"M{dx - 11} 49a11 6 0 1 0 22 0a11 6 0 1 0 -22 0", 2.6) for dx in (-14, 14))


def bras(base: str, clair: str, cote: int, leve: bool) -> str:
    d = f"M{30 * cote} 14q{16 * cote} -6 {22 * cote} -26" if leve else f"M{30 * cote} 16q{16 * cote} 6 {20 * cote} 20"
    mx, my = (52 * cote, -14) if leve else (50 * cote, 37)
    return (f'<path d="{d}" fill="none" stroke="{T}" stroke-width="7.5" stroke-linecap="round" filter="url(#tremble)"/>'
            f'<path d="{d}" fill="none" stroke="{base}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<circle cx="{mx}" cy="{my}" r="6.5" fill="{clair}"/>' + trait(rond(mx, my, 6.5), 2.6))


def flammes() -> str:
    o = []
    for dx, h, c, pen in ((-20, 44, "#ffb347", -12), (20, 40, "#ffb347", 12), (-6, 64, "#ff6a3d", -8), (9, 56, "#ff8a3d", 10)):
        bx, by = dx, -22
        tx, ty = bx + pen, by - h
        d = (f"M{bx - 13} {by}C{bx - 26} {by - h * .35} {bx + 6} {by - h * .5} {bx - 6} {by - h * .72}C{bx - 10} {by - h * .85} {tx - 10} {ty + 6} {tx} {ty}"
             f"C{tx + 4} {ty + 12} {bx + 20} {by - h * .5} {bx + 12} {by - h * .3}C{bx + 20} {by - h * .2} {bx + 16} {by - 6} {bx + 13} {by}z")
        coeur = f"M{bx - 5} {by}C{bx - 9} {by - h * .25} {bx + 4} {by - h * .3} {bx} {by - h * .45}C{bx + 8} {by - h * .3} {bx + 8} {by - 8} {bx + 5} {by}z"
        o.append(f'<path d="{d}" fill="{c}" filter="url(#aqua)"/><path d="{coeur}" fill="#ffe08a" opacity=".85"/>' + trait(d, 2.6)
                 + trait(spirale(tx + (4 if pen > 0 else -4), ty + 7, 4.5, 1.3, 1 if pen > 0 else -1), 1.8))
    return "".join(o)


def feuilles(ailes: bool = False) -> str:
    o = []
    for a in (-70, -40, -12, 16, 44):
        r = math.radians(a - 90)
        ex, ey = 52 * math.cos(r), -30 + 52 * math.sin(r)
        d = (f"M0 -34Q{ex / 2 - 14 * math.sin(r):.1f} {(-34 + ey) / 2 + 14 * math.cos(r):.1f} {ex:.1f} {ey:.1f}"
             f"Q{ex / 2 + 10 * math.sin(r):.1f} {(-34 + ey) / 2 - 10 * math.cos(r):.1f} 0 -34z")
        o.append(f'<path d="{d}" fill="#5fbf6a" filter="url(#aqua)"/>' + trait(d, 2.4) + f'<path d="M0 -34L{ex:.1f} {ey:.1f}" stroke="{T}" stroke-width="1" opacity=".5"/>')
    if ailes:
        for c in (-1, 1):
            d = f"M{24 * c} -2C{54 * c} -30 {78 * c} -20 {80 * c} -6C{70 * c} -4 {60 * c} 2 {50 * c} 6C{60 * c} 8 {66 * c} 14 {62 * c} 20C{48 * c} 22 {34 * c} 14 {24 * c} 8z"
            o.append(f'<g class="aile"><path d="{d}" fill="#d9f5c9" opacity=".95" filter="url(#aqua)"/>' + trait(d, 2.4)
                     + trait(f"M{28 * c} 2Q{52 * c} -10 {74 * c} -8M{30 * c} 6Q{46 * c} 8 {58 * c} 16", 1.2) + "</g>")
    return "".join(o)


def accessoires(qui: str, devant: bool) -> str:
    """Ce qui va derrière le corps (devant=False) ou devant (devant=True)."""
    if qui == "flammeche":
        if not devant:
            return flammes()
        return (trait("M38 52L60 -40", 4.5) + '<path d="M38 52L60 -40" stroke="#c98a4b" stroke-width="2"/>' + trait(spirale(64, -50, 12, 1.7), 3)
                + '<circle cx="64" cy="-50" r="4" fill="#ff6a3d"/>' + "".join(trait(spirale(px, py, r, 1.3), 1.8) for px, py, r in ((-52, -20, 7), (-46, 30, 5))))
    if qui == "zephyrine":
        return "" if devant else feuilles()
    if qui == "ondin":
        if not devant:
            v = "M-28 -18C-30 -44 -8 -62 14 -58C30 -54 34 -36 22 -30C14 -26 8 -36 14 -40"
            return f'<path d="{v}" fill="none" stroke="#7cc4f5" stroke-width="12" stroke-linecap="round" filter="url(#aqua)"/>' + trait(v, 2.6)
        return (trait(f"{rond(-12, 6, 9)}{rond(12, 6, 9)}M-3 5h6", 2.4)
                + "".join(trait(rond(bx, by, r), 1.8) + f'<circle cx="{bx - r / 3:.1f}" cy="{by - r / 3:.1f}" r="{r / 4}" fill="#fff"/>' for bx, by, r in ((48, -30, 6), (58, -50, 4), (44, -62, 3))))
    if qui == "aurore":
        if not devant:
            rayons = []
            for a in range(-170, 11, 30):
                g, c, d_ = (math.radians(a - 11), math.radians(a), math.radians(a + 11))
                d = (f"M{32 * math.cos(g):.1f} {-26 + 32 * math.sin(g):.1f}Q{50 * math.cos(c - .1):.1f} {-26 + 50 * math.sin(c - .1):.1f} {60 * math.cos(c):.1f} {-26 + 60 * math.sin(c):.1f}"
                     f"Q{50 * math.cos(c + .1):.1f} {-26 + 50 * math.sin(c + .1):.1f} {32 * math.cos(d_):.1f} {-26 + 32 * math.sin(d_):.1f}z")
                rayons.append(f'<path d="{d}" fill="#ffd36b" filter="url(#aqua)"/>' + trait(d, 2.2))
            rayons = "".join(rayons)
            return f'<circle cx="0" cy="-30" r="40" fill="#ffe08a" opacity=".55" filter="url(#aqua)"/>' + rayons
        fleur = "".join(f'<ellipse cx="{6 * math.cos(math.radians(a)):.1f}" cy="{-46 + 6 * math.sin(math.radians(a)):.1f}" rx="5" ry="4" fill="#fff4d6" stroke="{T}" stroke-width="1.6"/>' for a in range(0, 360, 72))
        return fleur + '<circle cx="0" cy="-46" r="3.5" fill="#f2aa3d"/>'
    if qui == "mirage":
        if not devant:
            lune = "M-26 -44A30 30 0 1 1 26 -74A23 23 0 1 0 -26 -44z"
            fumee = "".join(trait(f"M{px} {py}q-10 -12 0 -22" + spirale(px + 2, py - 26, 5, 1.3).replace("M", "L", 1), 1.8) for px, py in ((-50, 30), (50, 20)))
            return f'<path d="{lune}" fill="#f6edff" filter="url(#aqua)"/>' + trait(lune, 2.6) + fumee
        return (f'<path d="M0 -22l7 8l-7 8l-7 -8z" fill="#c8a6ff"/>' + trait("M0 -22l7 8l-7 8l-7 -8z", 2) + '<ellipse cx="0" cy="-14" rx="2.2" ry="3.5" fill="#3b2416"/>'
                + "".join(f'<path d="M{sx} {sy - 5}Q{sx} {sy} {sx + 5} {sy}Q{sx} {sy} {sx} {sy + 5}Q{sx} {sy} {sx - 5} {sy}Q{sx} {sy} {sx} {sy - 5}z" fill="#ffe9a8"/>' for sx, sy in ((-46, -40), (44, -58))))
    if qui == "boulon":
        if not devant:
            return ""
        casque = "M-30 -6C-30 -40 30 -40 30 -6C18 -12 -18 -12 -30 -6z"
        return (f'<path d="{casque}" fill="#c9d0d8" filter="url(#aqua)"/>' + trait(casque, 3) + trait("M0 -34v22", 1.6)
                + "".join(f'<circle cx="{rx}" cy="{ry}" r="2.4" fill="#55616d"/>' for rx, ry in ((-20, -14), (-8, -20), (8, -20), (20, -14)))
                + trait("M-46 54L-60 -8", 4.5) + '<path d="M-46 54L-60 -8" stroke="#c98a4b" stroke-width="2"/>'
                + '<rect x="-76" y="-24" width="32" height="18" rx="4" fill="#9ba7b3" transform="rotate(-14 -60 -15)"/>'
                + trait("M-76 -24h32v18h-32z", 2.6).replace("/>", ' transform="rotate(-14 -60 -15)"/>') + trait(spirale(56, 34, 8, 1.4), 1.8))
    return ""


def esprit(qui: str, ident: str, visages: list | None = None, bras_leve: tuple = (False, False), ailes: bool = False) -> str:
    """Un esprit dessiné en (0, 0) (corps de -44 à 48, pieds à 55). visages : [(classe, humeur)], le premier visible."""
    _, _, clair, base, ombre, iris, _ = ESPRITS[qui]
    visages = visages or [("", "malin")]
    faces = "".join(f'<g class="{c}"{"" if i == 0 else " opacity=\"0\""}>{visage_esprit(h, iris)}</g>' for i, (c, h) in enumerate(visages))
    derriere = feuilles(ailes) if qui == "zephyrine" else accessoires(qui, False)
    return ('<ellipse cx="0" cy="55" rx="36" ry="7" fill="#3b2416" opacity=".18"/>' + derriere + pieds(base, ombre)
            + corps_esprit(ident, clair, base, ombre) + bras(base, clair, -1, bras_leve[0]) + bras(base, clair, 1, bras_leve[1])
            + faces + accessoires(qui, True))


def portrait_esprit(qui: str) -> str:
    """Portrait pour la galerie : l'esprit dans un cadre de papier."""
    pose = {"aurore": (True, False), "zephyrine": (False, True), "flammeche": (False, False), "ondin": (False, False), "mirage": (False, False), "boulon": (False, False)}[qui]
    humeur = {"aurore": "doux", "mirage": "malin", "zephyrine": "clin", "flammeche": "colere", "ondin": "fier", "boulon": "fier"}[qui]
    return (f'<svg viewBox="0 0 220 220" role="img" aria-label="{e(ESPRITS[qui][0])}, esprit d\'encre {e(ESPRITS[qui][1])}"><defs>{FILTRES}</defs>'
            f'<rect width="220" height="220" rx="14" fill="#fbf5e6"/><rect width="220" height="220" rx="14" filter="url(#grain)" opacity=".5"/>'
            f'<g transform="translate(110 138) scale(1.1)">{esprit(qui, "p-" + qui, [("", humeur)], pose)}</g></svg>')


def decor() -> str:
    """Ciel lavé à l'aquarelle, collines, sol, nuages en spirale : le décor commun des épisodes (640 × 360)."""
    nuages = "".join(trait(f"M{x} {y}q14 -16 30 -4q12 -14 28 0q14 -4 16 8" + spirale(x + 76, y + 2, 5, 1.2).replace("M", "M", 1), 2) for x, y in ((60, 70), (250, 46)))
    return ('<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbeed3"/><stop offset="1" stop-color="#f1dcb2"/></linearGradient>'
            '<rect width="640" height="360" fill="url(#ciel)"/>'
            '<path d="M0 250Q120 196 250 236T470 222T640 232V360H0z" fill="#d5c48f" opacity=".75" filter="url(#aqua)"/>'
            '<path d="M0 292Q160 280 320 292T640 288V360H0z" fill="#c4a96d" filter="url(#aqua)"/>' + trait("M0 292Q160 280 320 292T640 288", 2.4)
            + nuages + '<rect width="640" height="360" filter="url(#grain)" opacity=".5"/>')


def bulle_anim(ident: str, texte: str, cx: float, haut: float, pointe: tuple) -> str:
    lignes_ = texte.split("|")
    l = max(len(x) for x in lignes_) * 10 + 34
    h = 24 * len(lignes_) + 18
    px, py = pointe
    tspans = "".join(f'<tspan x="{cx}" dy="{0 if i == 0 else 24}">{e(t)}</tspan>' for i, t in enumerate(lignes_))
    return (f'<g class="{ident}"><path d="M{cx - 10} {haut + h - 3}L{px} {py}L{cx + 10} {haut + h - 3}z" fill="#fffaf0" stroke="{T}" stroke-width="2.2"/>'
            f'<rect x="{cx - l / 2}" y="{haut}" width="{l}" height="{h}" rx="16" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<rect x="{cx - 9}" y="{haut + h - 5}" width="18" height="6" fill="#fffaf0"/>'
            f'<text x="{cx}" y="{haut + 28}" text-anchor="middle" font-size="19" font-weight="700" fill="{T}" font-family="Georgia, serif">{tspans}</text></g>')


def cles(nom: str, duree: float, points: list) -> str:
    """@keyframes à partir de (seconde, déclarations CSS) : l'état tient jusqu'au point suivant."""
    return f"@keyframes {nom}{{" + "".join(f"{round(t / duree * 100, 2)}%{{{v}}}" for t, v in points) + "}"


def portee(css: str, ident: str) -> str:
    """Isole le CSS d'un épisode : sélecteurs sous #anim-<ident>, animations préfixées par <ident>-."""
    return css.replace(".anime", f"#anim-{ident}").replace("@keyframes ", f"@keyframes {ident}-").replace("animation:", f"animation:{ident}-")


def fondu(classe: str, d: float, apparait: float, disparait: float | None = None) -> str:
    """Images clés d'apparition (et de disparition) en fondu de 0,2 s."""
    pts = [(0, "opacity:1")] if apparait < 0 else [(0, "opacity:0"), (apparait, "opacity:0"), (apparait + .2, "opacity:1")]
    pts += [(disparait, "opacity:1"), (disparait + .2, "opacity:0"), (d, "opacity:0")] if disparait else [(d, "opacity:1")]
    return cles(classe, d, pts)


def compteur(x: float, y: float, avant: int, apres: int) -> str:
    return (f'<g transform="translate({x} {y})"><rect width="110" height="42" rx="12" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<path d="M20 9l9 12l-9 12l-9 -12z" fill="#f1cf7a" stroke="{T}" stroke-width="1.8"/>'
            f'<text x="38" y="28" font-size="15" fill="{T}" font-weight="700" font-family="Georgia, serif">Lore</text>'
            f'<text class="lore-a" x="96" y="29" text-anchor="end" font-size="21" fill="{T}" font-weight="700">{avant}</text>'
            f'<text class="lore-b" x="96" y="29" text-anchor="end" font-size="21" fill="{T}" font-weight="700" opacity="0">{apres}</text></g>')


def legende(l1: str, l2: str) -> str:
    return (f'<g class="legende" opacity="0"><rect x="16" y="14" width="608" height="54" rx="14" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<text x="320" y="37" text-anchor="middle" font-size="16.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(l1)}</text>'
            f'<text x="320" y="58" text-anchor="middle" font-size="16.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(l2)}</text></g>')


def scene(texte: list, contenu: str) -> str:
    return f'<svg viewBox="0 0 640 360" role="img" aria-label="{e(" ".join(texte))}" class="scene"><defs>{FILTRES}</defs>{decor()}{contenu}{signature(588, 348, 15, T, sur_clair=True)}</svg>'


def anime_insaisissable() -> tuple:
    """« Insaisissable » : Flammèche défie Zéphyrine, épuisée mais en l'air. (titre, svg, css, texte) ; 14 s."""
    D = 14
    texte = ["Zéphyrine, l'esprit d'Émeraude, est Insaisissable. Elle part à l'aventure : 2 points de Lore. Elle s'épuise et s'endort, en l'air.",
             "Flammèche, l'esprit de Rubis : « Elle est épuisée. Je la défie ! » Il fonce, saute… et passe dessous. Splotch.",
             "Zéphyrine, en dormant : « Insaisissable… zzz »",
             "Flammèche : « Il me faut des ailes. »",
             "Insaisissable : seul un personnage Insaisissable peut le défier. Même quand il est épuisé."]
    zeph = esprit("zephyrine", "a-z", [("z-eveil", "clin"), ("z-dort", "dort")], (False, True), ailes=True)
    flam = esprit("flammeche", "a-f", [("f-a", "colere"), ("f-b", "surpris"), ("f-c", "triste")])
    contenu = (compteur(512, 16, 16, 18)
               + f'<g transform="translate(450 238)"><g class="z-vol"><g class="z-bascule">{zeph}</g></g></g>'
               + '<g class="gemme" opacity="0"><path d="M340 66l12 14l-12 14l-12 -14z" fill="#f1cf7a"/>' + trait("M340 66l12 14l-12 14l-12 -14z", 2) + f'<text x="358" y="88" font-size="22" font-weight="700" fill="{T}">+2</text></g>'
               + f'<text class="zzz" x="536" y="100" font-size="20" font-weight="700" fill="{T}" font-family="Georgia, serif" opacity="0">z z z</text>'
               + f'<g transform="translate(150 238)"><g class="f-course"><g class="f-saut"><g class="f-ecrase">{flam}</g></g></g></g>'
               + f'<text class="paf" x="300" y="150" text-anchor="middle" font-size="24" font-weight="800" fill="#b8361f" font-family="Georgia, serif" opacity="0">splotch !</text>'
               + bulle_anim("b1", "Je pars à l'aventure !", 330, 70, (420, 150))
               + bulle_anim("b2", "Elle est épuisée.|Je la défie !", 200, 50, (165, 140))
               + bulle_anim("b3", "Insaisissable… zzz", 250, 70, (380, 104))
               + bulle_anim("b4", "Il me faut des ailes.", 170, 90, (270, 160))
               + legende("Insaisissable : seul un personnage Insaisissable", "peut le défier. Même quand il est épuisé."))
    k = [cles("z-vol", D, [(0, "transform:translateY(0)"), (.8, "transform:translateY(0)"), (1.8, "transform:translateY(-130px)"), (D, "transform:translateY(-130px)")]),
         cles("z-bascule", D, [(0, "transform:rotate(0)"), (2.6, "transform:rotate(0)"), (3.2, "transform:rotate(24deg)"), (D, "transform:rotate(24deg)")]),
         fondu("z-eveil", D, -1, 2.7), fondu("z-dort", D, 2.7),
         cles("aile", .4, [(0, "transform:scaleY(1)"), (.2, "transform:scaleY(.6)"), (.4, "transform:scaleY(1)")]),
         cles("gemme", D, [(0, "opacity:0;transform:translateY(0)"), (1.9, "opacity:0;transform:translateY(0)"), (2.2, "opacity:1;transform:translateY(-6px)"), (3, "opacity:1;transform:translateY(-18px)"), (3.4, "opacity:0"), (D, "opacity:0")]),
         fondu("lore-a", D, -1, 2.2), fondu("lore-b", D, 2.2),
         cles("zzz", D, [(0, "opacity:0;transform:translateY(0)"), (3.2, "opacity:0;transform:translateY(0)"), (3.6, "opacity:1"), (D, "opacity:1;transform:translateY(-12px)")]),
         cles("f-course", D, [(0, "transform:translateX(0)"), (5.2, "transform:translateX(0)"), (6.3, "transform:translateX(150px)"), (D, "transform:translateX(150px)")]),
         cles("f-saut", D, [(0, "transform:translateY(0)"), (5.9, "transform:translateY(0)"), (6.4, "transform:translateY(-20px)"), (6.9, "transform:translateY(0)"), (D, "transform:translateY(0)")]),
         cles("f-ecrase", D, [(0, "transform:scale(1,1)"), (6.9, "transform:scale(1,1)"), (7.05, "transform:scale(1.3,.6)"), (7.6, "transform:scale(1.12,.82)"), (8.2, "transform:scale(1,1)"), (D, "transform:scale(1,1)")]),
         fondu("f-a", D, -1, 5.8), cles("f-b", D, [(0, "opacity:0"), (5.8, "opacity:0"), (5.9, "opacity:1"), (7.6, "opacity:1"), (7.7, "opacity:0"), (D, "opacity:0")]), fondu("f-c", D, 7.6),
         cles("paf", D, [(0, "opacity:0"), (6.9, "opacity:0"), (7, "opacity:1"), (7.9, "opacity:1"), (8.2, "opacity:0"), (D, "opacity:0")]),
         fondu("b1", D, .2, 1.7), fondu("b2", D, 3.4, 5.1), fondu("b3", D, 8.3, 10.1), fondu("b4", D, 10.4, 12.2), fondu("legende", D, 12.4)]
    anim = {"z-vol": "linear", "z-bascule": "ease-in-out", "z-eveil": "", "z-dort": "", "gemme": "", "lore-a": "", "lore-b": "", "zzz": "linear",
            "f-course": "ease-in", "f-saut": "ease-out", "f-ecrase": "", "f-a": "", "f-b": "", "f-c": "", "paf": "", "b1": "", "b2": "", "b3": "", "b4": "", "legende": ""}
    regles = [f".anime.joue .{c}{{animation:{c} {D}s {f} forwards}}" for c, f in anim.items()]
    regles += [".anime.joue .aile{animation:aile .4s linear infinite}",
               ".anime .b1,.anime .b2,.anime .b3,.anime .b4,.anime .z-dort,.anime .f-b,.anime .f-c{opacity:0}",
               ".anime .z-bascule,.anime .aile{transform-box:fill-box;transform-origin:center}.anime .f-ecrase{transform-box:fill-box;transform-origin:center bottom}",
               ".anime.fini .z-vol{transform:translateY(-130px)}.anime.fini .z-bascule{transform:rotate(24deg)}.anime.fini .z-eveil,.anime.fini .lore-a,.anime.fini .f-a{opacity:0}",
               ".anime.fini .z-dort,.anime.fini .lore-b,.anime.fini .zzz,.anime.fini .f-c,.anime.fini .legende{opacity:1}.anime.fini .f-course{transform:translateX(150px)}"]
    return "Insaisissable", scene(texte, contenu), portee("".join(k) + "".join(regles), "insaisissable"), texte


def anime_chanter() -> tuple:
    """« Chanter » : Aurore (coût 3) rate une chanson de coût 5, Ondin (Chanteur 5) la chante gratuitement. (titre, svg, css, texte) ; 15 s."""
    D = 15
    texte = ["Une chanson de coût 5 est sur la table. Aurore, l'esprit d'Ambre, un personnage de coût 3 : « Je la chante ! » Elle chante… couac.",
             "Ondin, l'esprit de Saphir : « Coût 3. Il en faut 5. » Puis : « Moi, j'ai Chanteur 5. »",
             "Ondin s'épuise et chante : la chanson se joue sans dépenser d'encre.",
             "Aurore : « Gratuit ?! »",
             "Chanter : un personnage de coût 5 ou plus (ou avec Chanteur 5) peut s'épuiser pour jouer gratuitement une chanson de coût 5."]
    aurore = esprit("aurore", "a-a", [("a-a", "chante"), ("a-b", "triste"), ("a-c", "surpris")], (True, False))
    ondin = esprit("ondin", "a-o", [("o-a", "malin"), ("o-b", "fier"), ("o-c", "chante")])
    chanson = (f'<g class="chanson"><rect x="230" y="88" width="140" height="62" rx="8" fill="#fffaf0" stroke="{T}" stroke-width="2.4" filter="url(#tremble)"/>'
               f'<text x="300" y="112" text-anchor="middle" font-size="15" font-weight="700" fill="{T}" font-family="Georgia, serif">Chanson</text>'
               f'<text x="300" y="135" text-anchor="middle" font-size="15" fill="{T}" font-family="Georgia, serif">coût 5</text>'
               f'<path d="M346 96l8 5v9l-8 5l-8 -5v-9z" fill="#f1cf7a" stroke="{T}" stroke-width="1.6"/><text x="346" y="110" text-anchor="middle" font-size="11" font-weight="700" fill="{T}">5</text></g>')
    halo = '<g class="halo" opacity="0"><rect x="220" y="78" width="160" height="82" rx="14" fill="#ffe08a" opacity=".6" filter="url(#aqua)"/></g>'

    def note(cl, x, y, c="#3b2416"):
        return f'<g class="{cl}" opacity="0"><path d="M{x} {y}v-24l14 -4v22" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/><ellipse cx="{x - 4}" cy="{y}" rx="6" ry="4.5" fill="{c}"/><ellipse cx="{x + 10}" cy="{y - 2}" rx="6" ry="4.5" fill="{c}"/></g>'
    notes = note("na1", 170, 170) + note("na2", 196, 150) + note("na3", 150, 140) + note("no1", 470, 170, "#1f5a99") + note("no2", 446, 146, "#1f5a99") + note("no3", 494, 140, "#1f5a99")
    etiquettes = (f'<g><rect x="104" y="306" width="92" height="28" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/><text x="150" y="325" text-anchor="middle" font-size="14.5" font-weight="700" fill="{T}" font-family="Georgia, serif">coût 3</text></g>'
                  f'<g><rect x="414" y="306" width="112" height="28" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/><text x="470" y="325" text-anchor="middle" font-size="14.5" font-weight="700" fill="{T}" font-family="Georgia, serif">Chanteur 5</text></g>')
    contenu = (halo + chanson + etiquettes
               + f'<g transform="translate(150 238)"><g class="a-tremble">{aurore}</g></g>'
               + f'<g transform="translate(470 238)"><g class="o-epuise">{ondin}</g></g>'
               + notes + f'<text class="couac" x="196" y="206" font-size="24" font-weight="800" fill="#b86e16" font-family="Georgia, serif" opacity="0">couac !</text>'
               + f'<text class="gratuit" x="300" y="186" text-anchor="middle" font-size="22" font-weight="800" fill="#1f5a99" font-family="Georgia, serif" opacity="0">0 encre dépensée</text>'
               + bulle_anim("b1", "Je la chante !", 150, 66, (150, 140))
               + bulle_anim("b2", "Coût 3.|Il en faut 5.", 470, 40, (470, 140))
               + bulle_anim("b3", "Moi, j'ai Chanteur 5.", 506, 66, (480, 140))
               + bulle_anim("b4", "Gratuit ?!", 150, 66, (150, 140))
               + legende("Une chanson de coût 5 se joue gratuitement en épuisant", "un personnage de coût 5 ou plus, ou avec Chanteur 5."))

    def vol(cl, debut, dx, dy):
        return cles(cl, D, [(0, "opacity:0;transform:translate(0,0)"), (debut, "opacity:0;transform:translate(0,0)"), (debut + .2, "opacity:1;transform:translate(0,0)"),
                            (debut + 1.3, f"opacity:1;transform:translate({dx}px,{dy}px)"), (debut + 1.6, f"opacity:0;transform:translate({dx}px,{dy}px)"), (D, "opacity:0")])

    def chute(cl, debut):
        return cles(cl, D, [(0, "opacity:0;transform:translate(0,0)"), (debut, "opacity:0;transform:translate(0,0)"), (debut + .2, "opacity:1;transform:translate(0,-20px)"),
                            (1.1 + debut, "opacity:1;transform:translate(0,-34px)"), (1.6 + debut, "opacity:0;transform:translate(6px,40px) rotate(40deg)"), (D, "opacity:0")])
    k = [fondu("b1", D, .2, 1.7), chute("na1", 1.9), chute("na2", 2.1), chute("na3", 2.3),
         cles("couac", D, [(0, "opacity:0"), (3.3, "opacity:0"), (3.4, "opacity:1"), (4.4, "opacity:1"), (4.6, "opacity:0"), (D, "opacity:0")]),
         fondu("a-a", D, -1, 3.3), cles("a-b", D, [(0, "opacity:0"), (3.3, "opacity:0"), (3.4, "opacity:1"), (11.6, "opacity:1"), (11.7, "opacity:0"), (D, "opacity:0")]), fondu("a-c", D, 11.6),
         cles("a-tremble", D, [(0, "transform:translateX(0)"), (3.4, "transform:translateX(0)"), (3.5, "transform:translateX(-3px)"), (3.6, "transform:translateX(3px)"), (3.7, "transform:translateX(-3px)"), (3.8, "transform:translateX(0)"), (D, "transform:translateX(0)")]),
         fondu("b2", D, 4.8, 6.4), fondu("b3", D, 6.6, 8.2),
         fondu("o-a", D, -1, 6.5), cles("o-b", D, [(0, "opacity:0"), (6.5, "opacity:0"), (6.6, "opacity:1"), (8.6, "opacity:1"), (8.7, "opacity:0"), (D, "opacity:0")]), fondu("o-c", D, 8.6),
         cles("o-epuise", D, [(0, "transform:rotate(0)"), (8.5, "transform:rotate(0)"), (9.1, "transform:rotate(-20deg)"), (D, "transform:rotate(-20deg)")]),
         vol("no1", 9.2, -150, -40), vol("no2", 9.4, -126, -20), vol("no3", 9.6, -174, -20),
         cles("halo", D, [(0, "opacity:0"), (10.4, "opacity:0"), (10.7, "opacity:1"), (12.4, "opacity:1"), (12.7, "opacity:0"), (D, "opacity:0")]),
         fondu("gratuit", D, 10.6, 12.2), fondu("b4", D, 11.7, 12.6), fondu("legende", D, 12.8)]
    anim = ["b1", "na1", "na2", "na3", "couac", "a-a", "a-b", "a-c", "a-tremble", "b2", "b3", "o-a", "o-b", "o-c", "o-epuise", "no1", "no2", "no3", "halo", "gratuit", "b4", "legende"]
    regles = [f".anime.joue .{c}{{animation:{c} {D}s {'ease-in-out' if c == 'o-epuise' else 'linear'} forwards}}" for c in anim]
    regles += [".anime .b1,.anime .b2,.anime .b3,.anime .b4,.anime .a-b,.anime .a-c,.anime .o-b,.anime .o-c{opacity:0}",
               ".anime .o-epuise{transform-box:fill-box;transform-origin:center bottom}",
               ".anime.fini .o-epuise{transform:rotate(-20deg)}.anime.fini .a-a,.anime.fini .o-a{opacity:0}.anime.fini .a-c,.anime.fini .o-c,.anime.fini .legende{opacity:1}"]
    return "Chanter", scene(texte, contenu), portee("".join(k) + "".join(regles), "chanter"), texte


def anime_leviathan() -> tuple:
    """« Le Léviathan » : deux cartes à la défausse, puis 10 de force bannis d'un coup. (titre, svg, css, texte) ; 16 s."""
    D = 16
    texte = ["Flammèche, l'esprit de Rubis, défausse deux cartes : deux cartes sont allées dans sa défausse ce tour-ci.",
             "Flammèche : « Deux dans la défausse. À toi, Léviathan ! » Il joue la carte Le Léviathan.",
             "Il choisit Mirage (force 2), Ondin (force 3) et Boulon (force 5) : 2 + 3 + 5 = 10. Une vague d'encre rouge les bannit tous les trois.",
             "Zéphyrine, seule rescapée : « Et moi ? » Flammèche : « Toi, tu fais 4. Avec toi, ça ferait 14. »",
             "Le Léviathan : quand on le joue, si 2 cartes ou plus sont allées dans ta défausse ce tour-ci, il bannit autant de personnages adverses que tu veux, d'une force totale de 10 ou moins."]
    flam = esprit("flammeche", "l-f", [("f-a", "malin"), ("f-b", "fier")], (False, True))
    victimes = [("mirage", 300, 2), ("ondin", 385, 3), ("boulon", 470, 5)]
    groupe = ""
    for qui, x, force in victimes:
        groupe += (f'<g class="banni"><g transform="translate({x} 250) scale(.72)">{esprit(qui, "l-" + qui, [("v-a", "malin"), ("v-b", "surpris")])}</g>'
                   f'<rect x="{x - 32}" y="300" width="64" height="26" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/>'
                   f'<text x="{x}" y="318" text-anchor="middle" font-size="14" font-weight="700" fill="{T}" font-family="Georgia, serif">force {force}</text></g>')
    zeph = (f'<g transform="translate(565 250) scale(.72)">{esprit("zephyrine", "l-z", [("z-a", "malin"), ("z-b", "surpris")])}</g>'
            f'<rect x="533" y="300" width="64" height="26" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/>'
            f'<text x="565" y="318" text-anchor="middle" font-size="14" font-weight="700" fill="{T}" font-family="Georgia, serif">force 4</text>')
    defausse = (f'<g transform="translate(16 16)"><rect width="176" height="42" rx="12" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
                f'<text x="14" y="27" font-size="15" font-weight="700" fill="{T}" font-family="Georgia, serif">Défausse ce tour</text>'
                + "".join(f'<text class="d{n}" x="160" y="29" text-anchor="end" font-size="21" font-weight="700" fill="{T}"{"" if n == 0 else " opacity=\"0\""}>{n}</text>' for n in range(3))
                + '</g>')
    vol_carte = "".join(f'<g class="c{n}" opacity="0"><rect x="150" y="196" width="22" height="30" rx="3" fill="#f6edde" stroke="{T}" stroke-width="2"/>'
                        f'<path d="M156 204h10M156 211h10M156 218h6" stroke="{T}" stroke-width="1.4"/></g>' for n in (1, 2))
    carte = (f'<g class="carte-l" opacity="0"><rect x="170" y="70" width="112" height="150" rx="10" fill="#fffaf0" stroke="{T}" stroke-width="3" filter="url(#tremble)"/>'
             f'<rect x="180" y="80" width="92" height="66" rx="6" fill="#e2574c" opacity=".85" filter="url(#aqua)"/>'
             + trait(spirale(226, 113, 22, 2.2), 2.4)
             + f'<text x="226" y="170" text-anchor="middle" font-size="14" font-weight="700" fill="{T}" font-family="Georgia, serif">Le Léviathan</text>'
             f'<text x="226" y="192" text-anchor="middle" font-size="12.5" fill="{T}" font-family="Georgia, serif">force totale ≤ 10</text>'
             f'<path d="M264 196l9 5v10l-9 5l-9 -5v-10z" fill="#e2574c" stroke="{T}" stroke-width="1.6"/></g>')
    vague_d = "M-150 300C-90 296 -30 260 0 170C30 120 70 92 120 100C170 108 190 150 170 170C156 184 136 170 146 156C160 140 210 150 230 200C250 250 270 270 300 300z"
    vague = (f'<g class="vague"><path d="{vague_d}" fill="#e2574c" opacity=".92"/><path d="{vague_d}" fill="none" stroke="{T}" stroke-width="3"/>'
             f'<path d="M-60 270q40 -30 80 0t80 0t80 0" fill="none" stroke="#ffc8a3" stroke-width="5" stroke-linecap="round"/></g>')
    total = f'<text class="total" x="385" y="160" text-anchor="middle" font-size="24" font-weight="800" fill="#b8361f" font-family="Georgia, serif" opacity="0">2 + 3 + 5 = 10</text>'
    contenu = (defausse + groupe + vague + zeph + f'<g transform="translate(100 238)">{flam}</g>' + vol_carte + carte + total
               + bulle_anim("b1", "Je défausse deux cartes.", 200, 70, (120, 150))
               + bulle_anim("b2", "Deux dans la défausse.|À toi, Léviathan !", 330, 66, (160, 160))
               + bulle_anim("b3", "Et moi ?", 520, 110, (560, 196))
               + bulle_anim("b4", "Toi, tu fais 4.|Avec toi, ça ferait 14.", 300, 76, (150, 160))
               + legende("Le Léviathan bannit des personnages adverses d'une force", "totale de 10 ou moins, si 2 cartes sont allées à ta défausse."))

    def vole(cl, debut):
        return cles(cl, D, [(0, "opacity:0;transform:translate(0,0) rotate(0)"), (debut, "opacity:0;transform:translate(0,0) rotate(0)"),
                            (debut + .1, "opacity:1;transform:translate(0,0) rotate(0)"), (debut + .6, "opacity:1;transform:translate(-110px,-170px) rotate(-200deg)"),
                            (debut + .7, "opacity:0;transform:translate(-110px,-170px) rotate(-200deg)"), (D, "opacity:0")])
    k = [fondu("b1", D, .2, 1.9), vole("c1", 1.0), vole("c2", 1.5),
         fondu("d0", D, -1, 1.6), cles("d1", D, [(0, "opacity:0"), (1.6, "opacity:0"), (1.7, "opacity:1"), (2.1, "opacity:1"), (2.2, "opacity:0"), (D, "opacity:0")]), fondu("d2", D, 2.1),
         fondu("b2", D, 2.4, 4.0), fondu("f-a", D, -1, 2.4), fondu("f-b", D, 2.4),
         cles("carte-l", D, [(0, "opacity:0;transform:scale(1.7)"), (4.1, "opacity:0;transform:scale(1.7)"), (4.4, "opacity:1;transform:scale(1)"),
                             (5.7, "opacity:1;transform:scale(1)"), (5.95, "opacity:0;transform:scale(1)"), (D, "opacity:0")]),
         fondu("v-a", D, -1, 4.3), fondu("v-b", D, 4.3), fondu("z-a", D, -1, 7.6), fondu("z-b", D, 7.6),
         fondu("total", D, 4.8, 6.3),
         cles("vague", D, [(0, "opacity:0;transform:translateX(-170px)"), (5.9, "opacity:0;transform:translateX(-170px)"), (6.0, "opacity:1;transform:translateX(-150px)"), (7.3, "opacity:1;transform:translateX(780px)"), (D, "opacity:1;transform:translateX(780px)")]),
         cles("banni", D, [(0, "opacity:1;transform:translateY(0)"), (6.45, "opacity:1;transform:translateY(0)"), (6.6, "opacity:0;transform:translateY(30px)"), (D, "opacity:0;transform:translateY(30px)")]),
         fondu("b3", D, 7.7, 9.2), fondu("b4", D, 9.4, 11.8), fondu("legende", D, 12.0)]
    anim = ["b1", "c1", "c2", "d0", "d1", "d2", "b2", "f-a", "f-b", "carte-l", "v-a", "v-b", "z-a", "z-b", "total", "vague", "banni", "b3", "b4", "legende"]
    regles = [f".anime.joue .{c}{{animation:{c} {D}s {'ease-out' if c == 'carte-l' else 'linear'} forwards}}" for c in anim]
    regles += [".anime .b1,.anime .b2,.anime .b3,.anime .b4,.anime .f-b,.anime .v-b,.anime .z-b{opacity:0}",
               ".anime .carte-l{transform-box:fill-box;transform-origin:center}.anime .vague{opacity:0}",
               ".anime.fini .banni,.anime.fini .d0,.anime.fini .f-a,.anime.fini .z-a{opacity:0}.anime.fini .d2,.anime.fini .f-b,.anime.fini .z-b,.anime.fini .legende{opacity:1}"]
    return "Le Léviathan", scene(texte, contenu), portee("".join(k) + "".join(regles), "leviathan"), texte


def anime_course() -> tuple:
    """« La course au 20ᵉ point » : Flammèche défie, Ondin part à l'aventure et gagne. (titre, svg, css, texte) ; 15 s."""
    D = 15
    texte = ["Flammèche, l'esprit de Rubis, a 17 points de Lore. En face, Ondin, l'esprit de Saphir, en a 18. Boulon, l'esprit d'Acier, est épuisé : il est parti à l'aventure au tour d'avant.",
             "Flammèche : « Je vais tous vous bannir ! » Il défie Boulon, épuisé, qui encaisse sans broncher. Bong.",
             "Ondin : « Pendant ce temps, je pars à l'aventure. » Il s'épuise et gagne 2 points de Lore : 18 + 2 = 20. Il gagne la partie.",
             "Flammèche : « Attends, j'avais pas fini ! »",
             "On gagne dès qu'on atteint 20 points de Lore, tout de suite, même au milieu du tour. Bannir des personnages ne rapporte pas de Lore."]
    flam = esprit("flammeche", "c-f", [("f-a", "colere"), ("f-b", "surpris"), ("f-c", "triste")])
    boulon = esprit("boulon", "c-b", [("", "fier")])
    ondin = esprit("ondin", "c-o", [("o-a", "malin"), ("o-b", "doux")])

    def tableau(x, nom, avant, apres=None):
        b = "" if apres is None else f'<text class="lore-b" x="{x + 176}" y="42" text-anchor="end" font-size="22" font-weight="700" fill="{T}" opacity="0">{apres}</text>'
        a = f'<text{"" if apres is None else " class=\"lore-a\""} x="{x + 176}" y="42" text-anchor="end" font-size="22" font-weight="700" fill="{T}">{avant}</text>'
        return (f'<rect x="{x}" y="16" width="190" height="42" rx="12" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
                f'<path d="M{x + 18} 25l9 12l-9 12l-9 -12z" fill="#f1cf7a" stroke="{T}" stroke-width="1.8"/>'
                f'<text x="{x + 34}" y="42" font-size="15.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(nom)}</text>{a}{b}')
    victoire = (f'<g class="victoire" opacity="0"><rect x="190" y="96" width="260" height="58" rx="16" fill="#f1cf7a" stroke="{T}" stroke-width="3" filter="url(#tremble)"/>'
                f'<text x="320" y="133" text-anchor="middle" font-size="24" font-weight="800" fill="{T}" font-family="Georgia, serif">20 : Ondin gagne !</text>'
                + "".join(trait(spirale(x, y, 7, 1.4), 2) for x, y in ((176, 108), (466, 112), (210, 172), (430, 172))) + '</g>')
    contenu = (tableau(16, "Flammèche", 17) + tableau(434, "Ondin", 18, 20)
               + f'<g transform="translate(360 238)"><g class="b-epuise">{boulon}</g></g>'
               + f'<g transform="translate(530 238)"><g class="o-quete">{ondin}</g></g>'
               + f'<g transform="translate(120 238)"><g class="f-course"><g class="f-ecrase">{flam}</g></g></g>'
               + f'<text class="bong" x="420" y="176" text-anchor="middle" font-size="26" font-weight="800" fill="#55616d" font-family="Georgia, serif" opacity="0">bong !</text>'
               + '<g class="gemme" opacity="0"><path d="M530 120l12 14l-12 14l-12 -14z" fill="#f1cf7a"/>' + trait("M530 120l12 14l-12 14l-12 -14z", 2)
               + f'<text x="550" y="142" font-size="22" font-weight="700" fill="{T}">+2</text></g>'
               + victoire
               + bulle_anim("b1", "Je vais tous vous bannir !", 230, 76, (140, 160))
               + bulle_anim("b2", "Pendant ce temps,|je pars à l'aventure.", 410, 70, (510, 160))
               + bulle_anim("b3", "Attends, j'avais pas fini !", 250, 186, (210, 196))
               + legende("On gagne dès 20 points de Lore, tout de suite.", "Bannir des personnages ne rapporte pas de Lore."))
    k = [fondu("b1", D, .2, 1.9),
         cles("f-course", D, [(0, "transform:translateX(0)"), (2.0, "transform:translateX(0)"), (2.8, "transform:translateX(150px)"), (3.2, "transform:translateX(60px)"), (D, "transform:translateX(60px)")]),
         cles("f-ecrase", D, [(0, "transform:scale(1,1)"), (2.8, "transform:scale(1,1)"), (2.95, "transform:scale(.7,1.2)"), (3.4, "transform:scale(1.1,.9)"), (3.8, "transform:scale(1,1)"), (D, "transform:scale(1,1)")]),
         cles("bong", D, [(0, "opacity:0"), (2.8, "opacity:0"), (2.9, "opacity:1"), (3.9, "opacity:1"), (4.2, "opacity:0"), (D, "opacity:0")]),
         fondu("f-a", D, -1, 2.85), cles("f-b", D, [(0, "opacity:0"), (2.85, "opacity:0"), (2.9, "opacity:1"), (10.3, "opacity:1"), (10.4, "opacity:0"), (D, "opacity:0")]), fondu("f-c", D, 10.3),
         fondu("b2", D, 4.4, 6.2),
         cles("o-quete", D, [(0, "transform:rotate(0)"), (6.4, "transform:rotate(0)"), (6.9, "transform:rotate(-20deg)"), (D, "transform:rotate(-20deg)")]),
         fondu("o-a", D, -1, 7.6), fondu("o-b", D, 7.6),
         cles("gemme", D, [(0, "opacity:0;transform:translateY(0)"), (6.9, "opacity:0;transform:translateY(0)"), (7.1, "opacity:1;transform:translateY(-6px)"), (7.9, "opacity:1;transform:translateY(-40px)"), (8.2, "opacity:0;transform:translateY(-50px)"), (D, "opacity:0")]),
         fondu("lore-a", D, -1, 7.8), fondu("lore-b", D, 7.8),
         cles("victoire", D, [(0, "opacity:0;transform:scale(.4)"), (8.0, "opacity:0;transform:scale(.4)"), (8.3, "opacity:1;transform:scale(1.08)"), (8.5, "opacity:1;transform:scale(1)"), (12.0, "opacity:1;transform:scale(1)"), (12.3, "opacity:0;transform:scale(1)"), (D, "opacity:0")]),
         fondu("b3", D, 10.4, 12.0), fondu("legende", D, 12.4)]
    anim = ["b1", "f-course", "f-ecrase", "bong", "f-a", "f-b", "f-c", "b2", "o-quete", "o-a", "o-b", "gemme", "lore-a", "lore-b", "victoire", "b3", "legende"]
    regles = [f".anime.joue .{c}{{animation:{c} {D}s {'ease-in' if c == 'f-course' else 'linear'} forwards}}" for c in anim]
    regles += [".anime .b1,.anime .b2,.anime .b3,.anime .f-b,.anime .f-c,.anime .o-b{opacity:0}",
               ".anime .o-quete{transform-box:fill-box;transform-origin:center bottom}.anime .f-ecrase{transform-box:fill-box;transform-origin:center bottom}",
               ".anime .victoire{transform-box:fill-box;transform-origin:center}.anime .b-epuise{transform:rotate(20deg);transform-box:fill-box;transform-origin:center bottom}",
               ".anime.fini .f-course{transform:translateX(60px)}.anime.fini .o-quete{transform:rotate(-20deg)}",
               ".anime.fini .f-a,.anime.fini .o-a,.anime.fini .lore-a{opacity:0}.anime.fini .f-c,.anime.fini .o-b,.anime.fini .lore-b,.anime.fini .legende{opacity:1}"]
    return "La course au 20ᵉ point", scene(texte, contenu), portee("".join(k) + "".join(regles), "course"), texte


ANIMES = [anime_course, anime_leviathan, anime_chanter, anime_insaisissable]                   # le plus récent en tête
