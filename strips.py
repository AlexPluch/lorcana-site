"""Strips de « L'Atelier d'encre » : des cases dessinées en SVG à partir de assets/strips.json.

Personnages originaux (aucun personnage ni visuel Disney) : les gardiens d'encre de gardiens.py. Chargé par site.py (importlib) : rien à lancer à part.
Une case = 400 × 300 : bulles en haut, personnages au milieu, table en bas.
"""
import importlib.util
import math
from html import escape as e
from pathlib import Path

_spec = importlib.util.spec_from_file_location("gardiens", Path(__file__).resolve().parent / "gardiens.py")   # python -I n'ajoute pas ce dossier au chemin d'import
gardiens = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gardiens)
_spec = importlib.util.spec_from_file_location("emblemes", Path(__file__).resolve().parent / "emblemes.py")
emblemes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(emblemes)

# Logo 32 × 32 : un disque coupé en deux, la nuit et le parchemin, cerclé d'or. Aucune des six encres : le site ne porte les couleurs d'aucun deck (28/12/2026).
# Chiffres en tracés : aucune police à charger.
def dessin_logo() -> str:
    """« 19 » sur un hexagone de nuit, un côté par encre : la forme des emblèmes de decks, et tous les decks à la fois (choix d'Alexandre, 28/12/2026). 32 × 32."""
    hexa = "M110 10L197 60V160L110 210L23 160V60Z"
    pts = ((110, 10), (197, 60), (197, 160), (110, 210), (23, 160), (23, 60))
    encres = ("Ambre", "Améthyste", "Émeraude", "Rubis", "Saphir", "Acier")
    cotes = "".join(f'<path d="M{x} {y}L{pts[(i + 1) % 6][0]} {pts[(i + 1) % 6][1]}" stroke="{gardiens.TEINTES[q][1]}" stroke-width="16"/>' for i, (q, (x, y)) in enumerate(zip(encres, pts)))
    coins = "".join(f'<circle cx="{x}" cy="{y}" r="8"/>' for x, y in pts)
    return (f'<g transform="scale(.14545)"><path d="{hexa}" fill="#17112e" stroke="#17112e" stroke-width="20" stroke-linejoin="round"/>{cotes}<g fill="#c9a35a">{coins}</g>'
            '<path d="M51 93L73 76V146M50 146H94M172 96A24 24 0 1 0 124 96A24 24 0 1 0 172 96C173 128 161 146 134 147" fill="none" stroke="#fff1d2" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></g>')


LOGO = dessin_logo()


def signature(x: float, y: float, taille: float, couleur: str, sur_clair: bool = False, nom_long: bool = False) -> str:
    """Logo et adresse du site (nom_long : « 19 Lore » à la place), centrés sur x ; y = ligne de base du nom. Sert aux strips, aux vidéos et à l'image de partage.
    sur_clair : sans effet depuis que le logo porte son propre fond, gardé pour les épisodes qui le passent."""
    disque, blanc, nom = taille * 1.15, taille * .22, taille * (3.35 if nom_long else 3.75)
    g = x - (disque + blanc + nom) / 2
    return (f'<g><g transform="translate({g:.1f} {y - taille * .98:.1f}) scale({disque / 32:.4f})">{LOGO}</g>'
            f'<text x="{g + disque + blanc:.1f}" y="{y}" font-size="{taille}" font-weight="700" fill="{couleur}">{"19 Lore" if nom_long else "19lore.fr"}</text></g>')


L, H = 400, 300
PIEDS, TETE = 196, 78                                          # hauteur des gardiens dans une case, et distance jusqu'au sommet de la tête
NOMS = {q: v[0] for q, v in gardiens.GARDIENS.items()}
HUMEURS = {"malin", "colere", "clin", "doux", "surpris", "triste", "dort", "chante", "fier"}
GESTES = {"repos": (False, False), "gauche": (True, False), "droite": (False, True), "bras": (True, True)}


def carte(x: float, y: float, angle: float = 0, brille: bool = False, l: float = 26, h: float = 36) -> str:
    """Un dos de carte générique (pas celui du jeu) ; brille = carte rare qui scintille."""
    fond = "url(#irise)" if brille else "#4b2a6b"
    etoiles = "".join(f'<path d="M{x + dx} {y + dy - 6}l1.6 4.4 4.4 1.6-4.4 1.6-1.6 4.4-1.6-4.4-4.4-1.6 4.4-1.6z" fill="#ffd45a"/>'
                      for dx, dy in ((-l, -6), (l + 2, 4), (-l + 6, h - 2), (l - 2, -h + 8))) if brille else ""
    return (f'<g transform="rotate({angle} {x} {y})"><rect x="{x - l / 2}" y="{y - h / 2}" width="{l}" height="{h}" rx="3" fill="{fond}" stroke="#d8b25a" stroke-width="2"/>'
            f'<path d="M{x} {y - 7}l2.5 7-2.5 7-2.5-7z" fill="#d8b25a"/></g>{etoiles}')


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


DEFS = ('<defs><linearGradient id="irise" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".5" stop-color="#b98bff"/><stop offset="1" stop-color="#7fe0ff"/></linearGradient></defs>')


def case(c: dict, n: int, total: int, ep: str) -> str:
    """Une case : le décor de nuit, les gardiens, la table, les bulles et la légende. Les identifiants de dégradé sont propres à la case."""
    ident = f"{ep}-{n}"
    corps = [gardiens.nuit(ident, L, H, 214, (c.get("tour", 205), .62))]
    acteurs, tetes = [], {}
    for a in c.get("acteurs", []):
        qui, x, k = a["qui"], a["x"], a.get("taille", 1)
        if a.get("humeur", "fier") not in HUMEURS or a.get("geste", "repos") not in GESTES:
            raise SystemExit(f"strips.json, {ep}, case {n} : humeur ou geste inconnu pour {qui}")
        acteurs.append(f'<g transform="translate({x} {PIEDS + 55 * (1 - k):.0f}) scale({k})">{gardiens.gardien(qui, f"{ident}-{qui}", [("", a.get("humeur", "fier"))], GESTES[a.get("geste", "repos")])}</g>')
        tetes[qui] = (x, PIEDS + 55 * (1 - k) - TETE * k)
    corps += acteurs + [carte(x, 276, a, l=22, h=30) for x, a in c.get("table", [])]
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
    if bas_max > 118:                                           # bas des bulles : au-dessus des têtes
        raise SystemExit(f"strips.json, {ep}, case {n} : trop de texte, les bulles descendent sur les visages")
    alt = f"Case {n} sur {total}. " + " ".join(texte_alt)
    svg = f'<svg viewBox="0 0 {L} {H}" role="img" aria-label="{e(alt)}" xmlns="http://www.w3.org/2000/svg" font-family="Trebuchet MS, system-ui, sans-serif">{DEFS}{"".join(corps)}{signature(178, H - 14, 13, "#fffaf0") if n == total else ""}</svg>'
    return svg.replace('id="irise"', f'id="irise-{ep}-{n}"').replace("url(#irise)", f"url(#irise-{ep}-{n})")


def episode(ep: dict) -> list:
    """Les cases d'un épisode, en SVG."""
    return [case(c, i, len(ep["cases"]), ep["id"]) for i, c in enumerate(ep["cases"], 1)]


# ---------- Les gardiens d'encre : dessinés par gardiens.py, ils jouent les règles dans les scènes ci-dessous ----------
T = "#241a3d"                                                   # encre du trait
CLAIR = "#fff1d2"                                               # textes posés sur la nuit
GARDIENS, esprit, portrait_esprit = gardiens.GARDIENS, gardiens.gardien, gardiens.portrait
SANS_GARDIEN = {"amber-steel": ("Ambre", "Acier")}              # decks avec un guide et un emblème, mais sans personnage dans l'Atelier
EMBLEMES = {v[1]: v[2] for v in GARDIENS.values()} | SANS_GARDIEN   # archétype : ses deux encres


def embleme(archetype: str) -> str:
    return emblemes.embleme(archetype, *(gardiens.TEINTES[x] for x in EMBLEMES[archetype]))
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


def decor() -> str:
    """La nuit d'encre et son observatoire : le décor commun des épisodes (640 × 360)."""
    return gardiens.nuit("decor", 640, 360, 262, (250, .8))


def bulle_anim(ident: str, texte: str, cx: float, haut: float, pointe: tuple) -> str:
    lignes_ = texte.split("|")
    l = max(len(x) for x in lignes_) * 10 + 34
    h = 24 * len(lignes_) + 18
    px, py = pointe
    tspans = "".join(f'<tspan x="{cx}" dy="{0 if i == 0 else 24}">{e(t)}</tspan>' for i, t in enumerate(lignes_))
    bord, joint = (haut + 3, haut - 1) if py < haut else (haut + h - 3, haut + h - 5)      # la pointe sort par le haut ou par le bas
    return (f'<g class="{ident}"><path d="M{cx - 10} {bord}L{px} {py}L{cx + 10} {bord}z" fill="#fffaf0" stroke="{T}" stroke-width="2.2"/>'
            f'<rect x="{cx - l / 2}" y="{haut}" width="{l}" height="{h}" rx="16" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<rect x="{cx - 9}" y="{joint}" width="18" height="6" fill="#fffaf0"/>'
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
    return (f'<g transform="translate({x} {y})"><rect width="124" height="42" rx="12" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<path d="M20 9l9 12l-9 12l-9 -12z" fill="#f1cf7a" stroke="{T}" stroke-width="1.8"/>'
            f'<text x="38" y="28" font-size="15" fill="{T}" font-weight="700" font-family="Georgia, serif">Lore</text>'
            f'<text class="lore-a" x="110" y="29" text-anchor="end" font-size="21" fill="{T}" font-weight="700">{avant}</text>'
            f'<text class="lore-b" x="110" y="29" text-anchor="end" font-size="21" fill="{T}" font-weight="700" opacity="0">{apres}</text></g>')


def legende(l1: str, l2: str) -> str:
    return (f'<g class="legende" opacity="0"><rect x="16" y="14" width="608" height="54" rx="14" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
            f'<text x="320" y="37" text-anchor="middle" font-size="16.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(l1)}</text>'
            f'<text x="320" y="58" text-anchor="middle" font-size="16.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(l2)}</text></g>')


def scene(texte: list, contenu: str) -> str:
    return f'<svg viewBox="0 0 640 360" role="img" aria-label="{e(" ".join(texte))}" class="scene"><defs>{FILTRES}</defs>{decor()}{contenu}{signature(580, 346, 17, CLAIR)}</svg>'


def anime_insaisissable() -> tuple:
    """« Insaisissable » : L'Abysse défie La Rafale, épuisée mais en l'air. (titre, svg, css, texte) ; 14 s."""
    D = 14
    texte = ["La Rafale est Insaisissable. Elle part à l'aventure : 2 points de Lore. Elle s'épuise et s'endort, en l'air.",
             "L'Abysse : « Elle est épuisée. Je la défie ! » Il fonce, saute… et passe dessous. Splotch.",
             "La Rafale, en dormant : « Insaisissable… zzz »",
             "L'Abysse : « Il me faut des ailes. »",
             "Insaisissable : seul un personnage Insaisissable peut le défier. Même quand il est épuisé."]
    zeph = esprit("rafale", "a-z", [("z-eveil", "clin"), ("z-dort", "dort")], (False, True))
    flam = esprit("abysse", "a-f", [("f-a", "colere"), ("f-b", "surpris"), ("f-c", "triste")])
    contenu = (compteur(500, 16, 16, 18)
               + f'<g transform="translate(450 238)"><g class="z-vol"><g class="z-bascule">{zeph}</g></g></g>'
               + '<g class="gemme" opacity="0"><path d="M340 66l12 14l-12 14l-12 -14z" fill="#f1cf7a"/>' + trait("M340 66l12 14l-12 14l-12 -14z", 2) + f'<text x="358" y="88" font-size="22" font-weight="700" fill="{CLAIR}">+2</text></g>'
               + f'<text class="zzz" x="536" y="100" font-size="20" font-weight="700" fill="{CLAIR}" font-family="Georgia, serif" opacity="0">z z z</text>'
               + f'<g transform="translate(150 238)"><g class="f-course"><g class="f-saut"><g class="f-ecrase">{flam}</g></g></g></g>'
               + f'<text class="paf" x="300" y="150" text-anchor="middle" font-size="24" font-weight="800" fill="#ff9c8f" font-family="Georgia, serif" opacity="0">splotch !</text>'
               + bulle_anim("b1", "Je pars à l'aventure !", 330, 70, (420, 150))
               + bulle_anim("b2", "Elle est épuisée.|Je la défie !", 200, 50, (165, 140))
               + bulle_anim("b3", "Insaisissable… zzz", 250, 70, (380, 104))
               + bulle_anim("b4", "Il me faut des ailes.", 170, 90, (270, 160))
               + legende("Insaisissable : seul un personnage Insaisissable", "peut le défier. Même quand il est épuisé."))
    k = [cles("z-vol", D, [(0, "transform:translateY(0)"), (.8, "transform:translateY(0)"), (1.8, "transform:translateY(-96px)"), (D, "transform:translateY(-96px)")]),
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
               ".anime.fini .z-vol{transform:translateY(-96px)}.anime.fini .z-bascule{transform:rotate(24deg)}.anime.fini .z-eveil,.anime.fini .lore-a,.anime.fini .f-a{opacity:0}",
               ".anime.fini .z-dort,.anime.fini .lore-b,.anime.fini .zzz,.anime.fini .f-c,.anime.fini .legende{opacity:1}.anime.fini .f-course{transform:translateX(150px)}"]
    return "Insaisissable", scene(texte, contenu), portee("".join(k) + "".join(regles), "insaisissable"), texte


def anime_chanter() -> tuple:
    """« Chanter » : La Régente (coût 3) rate une chanson de coût 5, La Muse (Mélomane 5) la chante gratuitement. (titre, svg, css, texte) ; 15 s."""
    D = 15
    texte = ["Une chanson de coût 5 est sur la table. La Régente, un personnage de coût 3 : « Je la chante ! » Elle chante… couac.",
             "La Muse : « Coût 3. Il en faut 5. » Puis : « Moi, j'ai Mélomane 5. »",
             "La Muse s'épuise et chante : la chanson se joue sans dépenser d'encre.",
             "La Régente : « Gratuit ?! »",
             "Chanter : un personnage de coût 5 ou plus (ou avec Mélomane 5) peut s'épuiser pour jouer gratuitement une chanson de coût 5."]
    regente = esprit("regente", "a-a", [("a-a", "chante"), ("a-b", "triste"), ("a-c", "surpris")], (True, False))
    muse = esprit("muse", "a-o", [("o-a", "malin"), ("o-b", "fier"), ("o-c", "chante")])
    chanson = (f'<g class="chanson"><rect x="230" y="88" width="140" height="62" rx="8" fill="#fffaf0" stroke="{T}" stroke-width="2.4" filter="url(#tremble)"/>'
               f'<text x="300" y="112" text-anchor="middle" font-size="15" font-weight="700" fill="{T}" font-family="Georgia, serif">Chanson</text>'
               f'<text x="300" y="135" text-anchor="middle" font-size="15" fill="{T}" font-family="Georgia, serif">coût 5</text>'
               f'<path d="M346 96l8 5v9l-8 5l-8 -5v-9z" fill="#f1cf7a" stroke="{T}" stroke-width="1.6"/><text x="346" y="110" text-anchor="middle" font-size="11" font-weight="700" fill="{T}">5</text></g>')
    halo = '<g class="halo" opacity="0"><rect x="220" y="78" width="160" height="82" rx="14" fill="#ffe08a" opacity=".6" filter="url(#aqua)"/></g>'

    def note(cl, x, y, c="#f6dc9a"):
        return f'<g class="{cl}" opacity="0"><path d="M{x} {y}v-24l14 -4v22" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/><ellipse cx="{x - 4}" cy="{y}" rx="6" ry="4.5" fill="{c}"/><ellipse cx="{x + 10}" cy="{y - 2}" rx="6" ry="4.5" fill="{c}"/></g>'
    notes = note("na1", 170, 170) + note("na2", 196, 150) + note("na3", 150, 140) + note("no1", 470, 170, "#a6dcfb") + note("no2", 446, 146, "#a6dcfb") + note("no3", 494, 140, "#a6dcfb")
    etiquettes = (f'<g><rect x="104" y="306" width="92" height="28" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/><text x="150" y="325" text-anchor="middle" font-size="14.5" font-weight="700" fill="{T}" font-family="Georgia, serif">coût 3</text></g>'
                  f'<g><rect x="414" y="306" width="112" height="28" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/><text x="470" y="325" text-anchor="middle" font-size="14.5" font-weight="700" fill="{T}" font-family="Georgia, serif">Mélomane 5</text></g>')
    contenu = (halo + chanson + etiquettes
               + f'<g transform="translate(150 238)"><g class="a-tremble">{regente}</g></g>'
               + f'<g transform="translate(470 238)"><g class="o-epuise">{muse}</g></g>'
               + notes + f'<text class="couac" x="196" y="206" font-size="24" font-weight="800" fill="#ffc58a" font-family="Georgia, serif" opacity="0">couac !</text>'
               + f'<text class="gratuit" x="316" y="186" text-anchor="middle" font-size="22" font-weight="800" fill="#a6dcfb" font-family="Georgia, serif" opacity="0">0 encre dépensée</text>'
               + bulle_anim("b1", "Je la chante !", 150, 66, (150, 140))
               + bulle_anim("b2", "Coût 3.|Il en faut 5.", 470, 40, (470, 140))
               + bulle_anim("b3", "Moi, j'ai Mélomane 5.", 506, 66, (480, 140))
               + bulle_anim("b4", "Gratuit ?!", 150, 66, (150, 140))
               + legende("Une chanson de coût 5 se joue gratuitement en épuisant", "un personnage de coût 5 ou plus, ou avec Mélomane 5."))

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
    texte = ["L'Abysse défausse deux cartes : deux cartes sont allées dans sa défausse ce tour-ci.",
             "L'Abysse : « Deux dans la défausse. À toi, Léviathan ! » Il joue la carte Le Léviathan.",
             "Il choisit L'Augure (force 2), La Vigie (force 3) et La Régente (force 5) : 2 + 3 + 5 = 10. Une vague d'encre rouge les bannit tous les trois.",
             "La Rafale, seule rescapée : « Et moi ? » L'Abysse : « Toi, tu fais 4. Avec toi, ça ferait 14. »",
             "Le Léviathan : quand on le joue, si 2 cartes ou plus sont allées dans ta défausse ce tour-ci, il bannit autant de personnages adverses que tu veux, d'une force totale de 10 ou moins."]
    flam = esprit("abysse", "l-f", [("f-a", "malin"), ("f-b", "fier")], (False, True))
    victimes = [("augure", 300, 2), ("vigie", 385, 3), ("regente", 470, 5)]
    groupe = ""
    for qui, x, force in victimes:
        groupe += (f'<g class="banni"><g transform="translate({x} 250) scale(.72)">{esprit(qui, "l-" + qui, [("v-a", "malin"), ("v-b", "surpris")])}</g>'
                   f'<rect x="{x - 32}" y="300" width="64" height="26" rx="9" fill="#fffaf0" stroke="{T}" stroke-width="2"/>'
                   f'<text x="{x}" y="318" text-anchor="middle" font-size="14" font-weight="700" fill="{T}" font-family="Georgia, serif">force {force}</text></g>')
    zeph = (f'<g transform="translate(565 250) scale(.72)">{esprit("rafale", "l-z", [("z-a", "malin"), ("z-b", "surpris")])}</g>'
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
    total = f'<text class="total" x="385" y="160" text-anchor="middle" font-size="24" font-weight="800" fill="#ff9c8f" font-family="Georgia, serif" opacity="0">2 + 3 + 5 = 10</text>'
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
    """« La course au 20ᵉ point » : L'Abysse défie, La Vigie part à l'aventure et gagne. (titre, svg, css, texte) ; 15 s."""
    D = 15
    texte = ["L'Abysse a 17 points de Lore. En face, La Vigie en a 18. L'Augure est épuisée : elle est partie à l'aventure au tour d'avant.",
             "L'Abysse : « Je vais tous vous bannir ! » Il défie L'Augure, épuisée, qui encaisse sans broncher. Bong.",
             "La Vigie : « Pendant ce temps, je pars à l'aventure. » Elle s'épuise et gagne 2 points de Lore : 18 + 2 = 20. Elle gagne la partie.",
             "L'Abysse : « Attends, j'avais pas fini ! »",
             "On gagne dès qu'on atteint 20 points de Lore, tout de suite, même au milieu du tour. Bannir des personnages ne rapporte pas de Lore."]
    flam = esprit("abysse", "c-f", [("f-a", "colere"), ("f-b", "surpris"), ("f-c", "triste")])
    augure_ = esprit("augure", "c-b", [("", "fier")])
    vigie = esprit("vigie", "c-o", [("o-a", "malin"), ("o-b", "doux")])

    def tableau(x, nom, avant, apres=None):
        b = "" if apres is None else f'<text class="lore-b" x="{x + 176}" y="42" text-anchor="end" font-size="22" font-weight="700" fill="{T}" opacity="0">{apres}</text>'
        a = f'<text{"" if apres is None else " class=\"lore-a\""} x="{x + 176}" y="42" text-anchor="end" font-size="22" font-weight="700" fill="{T}">{avant}</text>'
        return (f'<rect x="{x}" y="16" width="190" height="42" rx="12" fill="#fffaf0" stroke="{T}" stroke-width="2.4"/>'
                f'<path d="M{x + 18} 25l9 12l-9 12l-9 -12z" fill="#f1cf7a" stroke="{T}" stroke-width="1.8"/>'
                f'<text x="{x + 34}" y="42" font-size="15.5" font-weight="700" fill="{T}" font-family="Georgia, serif">{e(nom)}</text>{a}{b}')
    victoire = (f'<g class="victoire" opacity="0"><rect x="190" y="96" width="260" height="58" rx="16" fill="#f1cf7a" stroke="{T}" stroke-width="3" filter="url(#tremble)"/>'
                f'<text x="320" y="133" text-anchor="middle" font-size="24" font-weight="800" fill="{T}" font-family="Georgia, serif">20 : La Vigie gagne !</text>'
                + "".join(trait(spirale(x, y, 7, 1.4), 2) for x, y in ((176, 108), (466, 112), (210, 172), (430, 172))) + '</g>')
    contenu = (tableau(16, "L'Abysse", 17) + tableau(434, "La Vigie", 18, 20)
               + f'<g transform="translate(360 238)"><g class="b-epuise">{augure_}</g></g>'
               + f'<g transform="translate(530 238)"><g class="o-quete">{vigie}</g></g>'
               + f'<g transform="translate(120 238)"><g class="f-course"><g class="f-ecrase">{flam}</g></g></g>'
               + f'<text class="bong" x="420" y="176" text-anchor="middle" font-size="26" font-weight="800" fill="#dfe7ef" font-family="Georgia, serif" opacity="0">bong !</text>'
               + '<g class="gemme" opacity="0"><path d="M530 120l12 14l-12 14l-12 -14z" fill="#f1cf7a"/>' + trait("M530 120l12 14l-12 14l-12 -14z", 2)
               + f'<text x="550" y="142" font-size="22" font-weight="700" fill="{CLAIR}">+2</text></g>'
               + victoire
               + bulle_anim("b1", "Je vais tous vous bannir !", 230, 76, (140, 160))
               + bulle_anim("b2", "Pendant ce temps,|je pars à l'aventure.", 410, 70, (510, 160))
               + bulle_anim("b3", "Attends, j'avais pas fini !", 200, 308, (184, 290))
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
