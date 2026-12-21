"""Strips de « L'Atelier d'encre » : des cases dessinées en SVG à partir de assets/strips.json.

Personnages originaux (aucun personnage ni visuel Disney) : Léo le débutant, Margaux la joueuse aguerrie,
et Goutte, une goutte d'encre qui commente. Chargé par site.py (importlib) : rien à lancer à part.
Une case = 400 × 300 : bulles en haut, personnages au milieu, table en bas.
"""
from html import escape as e

L, H = 400, 300
TETE_Y = 150                                                   # centre de la tête des joueurs
PEAU = {"leo": "#f2c7a0", "margaux": "#c98e64"}
HAUT = {"leo": "#e2763a", "margaux": "#2f8f83"}               # couleur du pull
CHEVEUX = {"leo": "#5a3a22", "margaux": "#1f1a2e"}
NOMS = {"leo": "Léo", "margaux": "Margaux", "goutte": "Goutte"}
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
    if qui == "leo":                                            # capuche et mèches en bataille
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
    svg = f'<svg viewBox="0 0 {L} {H}" role="img" aria-label="{e(alt)}" xmlns="http://www.w3.org/2000/svg" font-family="Trebuchet MS, system-ui, sans-serif">{DEFS}{"".join(corps)}</svg>'
    return svg.replace('id="encre"', f'id="encre-{ep}-{n}"').replace("url(#encre)", f"url(#encre-{ep}-{n})").replace('id="irise"', f'id="irise-{ep}-{n}"').replace("url(#irise)", f"url(#irise-{ep}-{n})")


def episode(ep: dict) -> list:
    """Les cases d'un épisode, en SVG."""
    return [case(c, i, len(ep["cases"]), ep["id"]) for i, c in enumerate(ep["cases"], 1)]
