#!/usr/bin/env python3
"""Comète et Pigment, le duo qui présente les vidéos 19 Lore (01/01/2027). Personnages originaux, SVG pur, aucun visuel Disney.

Comète, le renardeau (voix Nicolas) fonce et pose la question du joueur ; Pigment, l'axolotl de l'encrier (voix Jessica) explique la règle.
Dans une page animée par rendu(t), par da_video.py :

    DA.acteur("com", "comete", DA.duo("rubis", "emeraude"))     # SVG, une fois ; aussi "pigment" (encrier) et "pigment-debout"
    DA.ACTEURS_JS                                               # à mettre avant window.rendu
    jouer('com', {...vie(t, 1), x: 300, y: 900, k: 1.2, humeur: 'content', leve: 1, parle: parole(BOUCHE, t - debut)})
    DA.bouche_voix("replique.wav")                              # BOUCHE : [ouverture, rondeur] par image, tirées de la voix

état : x, y, k (place, taille ; tête en (0, 0), pieds vers y = 220) ; humeur ; parle [0-1, 0-1] ou null ; cligne 0-1 ; leve, deux 0-1 (pattes) ; angle ; vers [x, y] (regard) ; queue, souffle -1 à 1 ; oreilles (degrés).

Jamais : Pigment tout rose, Comète sans son oreille repliée, une seule encre pour un deck.

    python3 presentateurs.py --dry-run     # rien n'est écrit
    python3 presentateurs.py               # prive/presentateurs-planche.jpg, pour contrôler (Chrome et Node)
"""
import argparse, array, json, math, subprocess, sys, tempfile, wave
from pathlib import Path

ICI = Path(__file__).resolve().parent
N, OR, ORO, CR, LILAS = "#17102f", "#ffd268", "#d98f2b", "#fff3dc", "#d9c3f5"
ENCRES = {"ambre": "#ffb53d", "amethyste": "#a866e0", "emeraude": "#3fb873", "rubis": "#ea4a62", "saphir": "#38a3e6", "acier": "#b4c2d0"}
NEUTRE = (OR, "#5b8cf0")                                            # sans deck : or et bleu encre
SIX = [ENCRES[q] for q in ("ambre", "rubis", "amethyste", "acier", "emeraude", "saphir")]       # branchies de Pigment au repos, de bas en haut, gauche puis droite
T = f'stroke="{N}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
ASTRE = "M0 -12C1 -4 4 -1 12 0C4 1 1 4 0 12C-1 4 -4 1 -12 0C-4 -1 -1 -4 0 -12Z"
PAS = 8                                                             # étapes dessinées d'un geste
# œil : t taille, pau paupière (0-1), pente, reg regard ; s sourcils gauche et droit (hauteur, pente ; > 0 = coin intérieur bas) ; b bouche (largeur, courbe, ouverture) ; ore oreilles (degrés, > 0 = baissées)
HUMEURS = {
    "neutre":    dict(s=None, b=(13, 1, 0), ore=0),
    "content":   dict(s=None, b=(18, 1, .8), ore=-4),
    "surpris":   dict(t=1.16, s=((-12, -3), (-12, -3)), b=(9, 0, .8), ore=-10),
    "malin":     dict(pau=.22, pente=5, reg=(5, 3), s=((6, 8), (-9, -3)), b=(17, 1, .25), ore=4, coin=7),
    "reflechit": dict(pau=.1, reg=(6, -6), s=((-7, -2), (3, 5)), b=(9, -.25, 0), ore=6),
    "perdu":     dict(t=1.06, pau=.16, pente=-9, reg=(0, 4), s=((-4, -9), (-4, -9)), b=(12, -1, 0), ore=34),
    "victoire":  dict(rieurs=True, s=None, b=(21, 1, 1.15), ore=-10),
}
SONS = {"f": (0, 0), "e": (.4, 0), "m": (.7, 0), "a": (1, 0), "u": (.4, 1), "o": (.75, 1)}        # formes de la bouche qui parle
DEGRADES = {"re": (.2, .7, ((0, "#fff3dc"), (1, "#f3c58d"))), "ve": (.2, .7, ((0, "#7ba6ff"), (1, "#2c4596"))), "pi": (.3, .6, ((0, "#fff6ee"), (.45, "#f6dff0"), (1, "#b79cf0")))}


def duo(a, b):
    """Les deux encres d'un deck, par leur nom sans accent."""
    return ENCRES[a], ENCRES[b]


# ---------- Outils de dessin ----------
def f(d, c, t=T): return f'<path d="{d}" fill="{c}" {t}/>'
def l(d, c=N, t=6, plus=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{t}" stroke-linecap="round" stroke-linejoin="round"{plus}/>'
def astre(x, y, r, c=OR, plus=""): return f'<path transform="translate({x:.1f} {y:.1f}) scale({r / 12:.3f})" d="{ASTRE}" fill="{c}" {plus}/>'
def miroir(s): return f'{s}<g transform="scale(-1 1)">{s}</g>'
def joues(x, y, c="#ff8f92"): return miroir(f'<ellipse cx="{x}" cy="{y}" rx="16" ry="10" fill="{c}" opacity=".55"/>')
def patte(d, c, t=24): return l(d, N, t + 12) + l(d, c, t)


def courbe(depart, *segs, n=40):
    P, p = [], depart
    for a, b, c in segs:
        for i in range(n):
            t = i / n; u = 1 - t
            P.append(tuple(u ** 3 * p[k] + 3 * u * u * t * a[k] + 3 * u * t * t * b[k] + t ** 3 * c[k] for k in (0, 1)))
        p = c
    return P + [p]


def normale(P, i):
    a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    return -dy / L, dx / L


def ruban(P, w, a=-1, b=1, plus=""):
    """Un tube de demi-largeur w(part de la longueur) ; a et b : ses bords, en part de la demi-largeur."""
    G, D = [], []
    for i, (x, y) in enumerate(P):
        nx, ny = normale(P, i); h = w(i / (len(P) - 1))
        G.append((x + nx * h * a, y + ny * h * a)); D.append((x + nx * h * b, y + ny * h * b))
    return '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in G + D[::-1]) + f'Z" {plus}/>'


# ---------- Le visage : toutes les variantes sont dessinées, jouer() montre la bonne ----------
def yeux(i, e, y, r, h, iris, peau, pau=None):
    """Les deux yeux. i : préfixe unique. pau : paupière imposée (clignement). Les reflets sont dans un groupe de classe reg, que le regard déplace."""
    o = ""; r *= h.get("t", 1); pau = h.get("pau", 0) if pau is None else pau; ry = r * 1.18
    for s in (-1, 1):
        x = s * e
        if pau >= 1: o += l(f"M{x - r} {y + 2}Q{x} {y + r * .9} {x + r} {y + 2}", N, 7); continue
        if h.get("rieurs"): o += l(f"M{x - r} {y + r * .35}Q{x} {y - r * 1.1} {x + r} {y + r * .35}", N, 7); continue
        o += (f'<clipPath id="{i}{s + 1}"><ellipse cx="{x}" cy="{y}" rx="{r:.1f}" ry="{ry:.1f}"/></clipPath><g clip-path="url(#{i}{s + 1})"><rect x="{x - 40}" y="{y - 40}" width="80" height="80" fill="{N}"/><g class="reg">'
              f'<ellipse cx="{x}" cy="{y + r * .5:.1f}" rx="{r * .68:.1f}" ry="{r * .5:.1f}" fill="{iris}"/><ellipse cx="{x}" cy="{y + r * .05:.1f}" rx="{r * .5:.1f}" ry="{r * .52:.1f}" fill="{N}"/>'
              f'{astre(x - r * .28, y - r * .36, r * .56, "#fff")}<circle cx="{x + r * .36:.1f}" cy="{y + r * .42:.1f}" r="{r * .17:.1f}" fill="#fff"/></g>')
        if pau > .02:
            yl, p = y - ry + 2 * ry * pau, h.get("pente", 0) * -s
            o += f'<path d="M{x - 40} {y - 50}H{x + 40}V{yl + p * 1.5:.1f}L{x - 40} {yl - p * 1.5:.1f}Z" fill="{peau}" stroke="{N}" stroke-width="5"/>'
        o += f'</g><ellipse cx="{x}" cy="{y}" rx="{r:.1f}" ry="{ry:.1f}" fill="none" stroke="{N}" stroke-width="3"/>'
    return o


def sourcils(e, y, h):
    return "".join(l(f"M{s * e - s * 13} {y - 34 + d + p}Q{s * e} {y - 40 + d} {s * e + s * 13} {y - 34 + d - p}", N, 6) for s, (d, p) in zip((-1, 1), h["s"] or ()))


def bouche(i, y, h, son=None):
    w, c, o = h["b"]; k = h.get("coin", 0)
    if son:
        a, rond = son; w, c, o, k = 17 - 7 * rond + 2 * a, 1 - rond, a * 1.1, 0
    if o < .08:
        if c >= 1 and not k: return l(f"M{-w} {y}Q{-w * .5} {y + w * .7} 0 {y}Q{w * .5} {y + w * .7} {w} {y}", N, 5)
        b = 4 if c < 0 else 0
        return l(f"M{-w} {y + b}Q0 {y + 4 + w * .7 * c:.1f} {w} {y + b}", N, 5)
    if c < .5: return f'<ellipse cx="0" cy="{y + 7}" rx="{w * .9:.1f}" ry="{4 + 9 * o:.1f}" fill="#8a2140" stroke="{N}" stroke-width="5"/>'
    b = f"M{-w} {y}Q0 {y + w * .35} {w} {y - k}C{w * .9} {y + w * (.35 + o):.1f} {-w * .9} {y + w * (.35 + o):.1f} {-w} {y}Z"
    return f'<clipPath id="{i}"><path d="{b}"/></clipPath><path d="{b}" fill="#8a2140"/><ellipse clip-path="url(#{i})" cx="0" cy="{y + w * (.3 + o * .62):.1f}" rx="{w * .55:.1f}" ry="{w * .28:.1f}" fill="#ff9aa8"/>' + f(b, "none", f'stroke="{N}" stroke-width="5" stroke-linejoin="round"')


def variantes(c, genre, formes):
    """Un groupe caché par forme : id « c~genre-nom »."""
    return "".join(f'<g id="{c}~{genre}-{n}" style="display:none">{s}</g>' for n, s in formes.items())


def visage(c, e, y, ybouche, iris, peau, nez=""):
    o = variantes(c, "y", {h: yeux(f"{c}~c{h}", e, y, 21, v, iris, peau) for h, v in HUMEURS.items()} | {"mi": yeux(f"{c}~cmi", e, y, 21, {}, iris, peau, .5), "clos": yeux("", e, y, 21, {}, iris, peau, 1)})
    o += variantes(c, "s", {h: sourcils(e, y, v) for h, v in HUMEURS.items()}) + nez
    return o + variantes(c, "b", {h: bouche(f"{c}~d{h}", ybouche, v) for h, v in HUMEURS.items()} | {"son-" + n: bouche(f"{c}~e{n}", ybouche, HUMEURS["neutre"], v) for n, v in SONS.items()})


# ---------- Comète ----------
def comete(c, encres):
    a, b = encres; re = f"url(#{c}~re)"
    Q = courbe((20, 196), ((120, 236), (210, 190), (190, 100)), ((180, 50), (130, 34), (112, -4)))
    w = lambda t: 16 + 46 * math.sin(min(1, t * 1.06) * math.pi) ** .9 * (1 - .12 * t)
    bord = lambda t: w(.33 + t * .67) - 3
    o = f'<g id="{c}~queue">' + ruban(Q, w, plus=f'fill="{re}" {T}') + ruban(Q[26:], bord, -1, .02, f'fill="{a}"') + ruban(Q[26:], bord, 0, 1, f'fill="{b}"') + ruban(Q[32:72], lambda t: w(.4 + t * .5), -.7, -.52, 'fill="#fff" opacity=".5"')
    o += astre(108, -14, 25, OR, f'stroke="{N}" stroke-width="2.800" stroke-linejoin="round"') + "</g>"
    o += miroir(f'<ellipse cx="48" cy="200" rx="34" ry="24" fill="#f6cf9b" {T}/>') + f("M-44 50C-62 110 -74 170 -50 202C-36 224 36 224 50 202C74 170 62 110 44 50Z", re)

    def jambe(s, q):
        mx, my, cx, cy = s * (22 + 72 * q), 202 - 104 * q, s * (22 + 56 * q), 170 - 16 * q; x = s * 24; haut = 16 * (q > .5)
        B = courbe((x, 134), ((x + (cx - x) * .67, 134 + (cy - 134) * .67), (mx + (cx - mx) * .67, my + (cy - my) * .67), (mx, my))); k = a if s < 0 else b
        return patte(f"M{x} 134Q{cx:.1f} {cy:.1f} {mx:.1f} {my:.1f}", "#fbdcaf", 28) + ruban(B[29:], lambda t: 14, plus=f'fill="{k}"') + f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="14" fill="{k}"/>' + l(f"M{mx - 5:.1f} {my + 8 - haut:.1f}v-6M{mx + 5:.1f} {my + 8 - haut:.1f}v-6", N, 3)
    o += variantes(c, "g", {0: jambe(-1, 0)}) + variantes(c, "d", {0: jambe(1, 0)})
    o += f("M-58 72C-44 60 44 60 58 72L50 92L58 104L38 110L34 130L16 126L0 148L-16 126L-34 130L-38 110L-58 104L-50 92Z", "#fffdf6")
    o += variantes(c, "g", {k: jambe(-1, k / PAS) for k in range(1, PAS + 1)}) + variantes(c, "d", {k: jambe(1, k / PAS) for k in range(1, PAS + 1)})
    droite = f("M16 -56C26 -112 62 -150 112 -160C124 -112 116 -56 82 -20Z", re) + f'<path d="M42 -62C52 -100 74 -124 101 -138C106 -104 98 -66 78 -40Z" fill="{b}"/>'
    pliee = (f("M16 -56C24 -100 40 -124 62 -138L104 -108C108 -76 100 -44 82 -20Z", re) + f'<path d="M40 -60C46 -90 56 -106 68 -116L92 -98C95 -74 90 -54 77 -38Z" fill="{a}"/>'
             + f("M58 -137C84 -152 112 -140 128 -92C110 -100 92 -98 76 -88C74 -106 68 -124 58 -137Z", "#fbe0b6"))
    o += f'<g id="{c}~tete"><g transform="scale(-1 1)"><g id="{c}~o0">{pliee}</g></g><g id="{c}~o1">{droite}</g>'
    o += f("M0 -76C48 -76 86 -46 92 0L112 20L92 26L100 46L76 46C54 70 26 80 0 80C-26 80 -54 70 -76 46L-100 46L-92 26L-112 20L-92 0C-86 -46 -48 -76 0 -76Z", re)
    o += miroir('<path d="M0 30C10 4 30 -8 52 4C74 14 84 24 88 28L96 43L75 43C54 66 26 77 0 77Z" fill="#fffdf6"/>') + astre(0, -46, 16, OR, f'stroke="{N}" stroke-width="2.500" stroke-linejoin="round"') + joues(66, 36)
    return o + visage(c, 44, 8, 46, "#4a7be0", "#f8dcb0", f("M-11 28Q0 22 11 28Q8 40 0 41Q-8 40 -11 28Z", N, "")) + "</g>"


# ---------- Pigment ----------
BRANCHIES = ((20, 66, 88, 28), (-14, 78, 90, -8), (-46, 72, 70, -40))     # angle, longueur, départ : de bas en haut


def branchie(L, c):
    P = courbe((0, 0), ((L * .35, 6), (L * .7, -2), (L, -L * .22))); brins = ""
    for k in range(1, 8):
        x, y = P[k * 5]; nx, ny = normale(P, k * 5); h = 25 - k * 1.7
        for s in (-1, 1): brins += f"M{x:.1f} {y:.1f}Q{x + s * nx * h * .7 + 2:.1f} {y + s * ny * h * .7:.1f} {x + s * nx * h + 13:.1f} {y + s * ny * h:.1f}"
    tige = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in P)
    return l(brins + tige, N, 20) + l(brins, c, 9) + l(tige, c, 11) + l(tige, "#fff", 3, ' opacity=".45"')


def tete_pigment(c, encres):
    o = f'<g id="{c}~tete">'
    for s in (0, 1):
        for k, (_, L, x, y) in enumerate(BRANCHIES):
            o += f'<g transform="scale({2 * s - 1} 1) translate({x} {y})"><g id="{c}~r{s}{k}">{branchie(L, encres[s] if encres else SIX[2 * k + s])}</g></g>'
    o += f("M0 -76C62 -78 112 -42 114 10C116 54 64 78 0 78C-64 78 -116 54 -114 10C-112 -42 -62 -78 0 -76Z", f"url(#{c}~pi)") + l("M-62 -50Q-34 -68 2 -66", "#fff", 9, ' opacity=".8"') + joues(84, 32, "#ff7f9f")
    o += visage(c, 60, 6, 30, "#8a5be0", "#eed9ef")
    return o + "".join(astre(x, y, r, OR, f'stroke="{ORO}" stroke-width=".8"') for x, y, r in ((-17, -46, 9), (2, -57, 7), (20, -45, 8))) + "</g>"


def main_pigment(x, y):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{LILAS}" {T}/>' + l(f"M{x - 5:.1f} {y - 6:.1f}v7M{x + 5:.1f} {y - 6:.1f}v7", "#9b7fd6", 3)


def pigment(c, encres):
    """Dans son encrier : sa pose habituelle."""
    from strips import LOGO
    place = lambda q: (73 + 72 * q, 70 - 2 * q)
    bras = {0: ""} | {k: patte("M70 120Q%.1f 112 %.1f %.1f" % (100 + 30 * k / PAS, *place(k / PAS)), LILAS, 22) for k in range(1, PAS + 1)}
    o = tete_pigment(c, encres) + variantes(c, "a", bras) + f("M-96 84H96C118 104 124 150 112 196H-112C-124 150 -118 104 -96 84Z", f"url(#{c}~ve)") + l("M-94 108Q-104 140 -98 172", "#fff", 8, ' opacity=".55"') + f("M-108 66H108V90H-108Z", OR)
    return o + f'<g transform="translate(-36 104) scale(2.25)">{LOGO}</g>' + main_pigment(-73, 70) + variantes(c, "d", {k: main_pigment(*place(k / PAS)) for k in range(PAS + 1)})


def pigment_debout(c, encres):
    """Hors de l'encrier, pour les grandes occasions."""
    a, b = encres or NEUTRE
    Q = courbe((20, 190), ((80, 226), (150, 214), (152, 150)), ((153, 128), (146, 112), (136, 98)))
    o = f'<g id="{c}~queue">' + ruban(Q, lambda t: 20 + 24 * math.sin(t * math.pi) ** .8 * (1 - .2 * t), plus=f'fill="{b}" {T}') + ruban(Q, lambda t: 23 * (1 - t) + 1, plus=f'fill="{LILAS}"') + "</g>"
    o += miroir(f'<ellipse cx="38" cy="212" rx="31" ry="18" fill="{LILAS}" {T}/>') + f("M-46 54C-60 110 -76 176 -46 206C-26 220 26 220 46 206C76 176 60 110 46 54Z", f"url(#{c}~pi)") + '<path d="M-28 84C-40 130 -46 176 -26 196C-12 206 12 206 26 196C46 176 40 130 28 84Z" fill="#fffaf4" opacity=".8"/>'
    o += f("M-54 84Q0 112 54 84L58 104Q0 136 -58 104Z", a) + f("M22 112L46 152L30 150L20 164L6 120Z", a)
    bras = lambda s, q: patte(f"M{s * 52} 116Q{s * (84 + 18 * q):.1f} {136 - 20 * q:.1f} {s * (76 + 28 * q):.1f} {160 - 72 * q:.1f}", LILAS)
    return o + "".join(variantes(c, g, {k: bras(s, k / PAS) for k in range(PAS + 1)}) for g, s in (("g", -1), ("d", 1))) + tete_pigment(c, encres)


QUI = {"comete": comete, "pigment": pigment, "pigment-debout": pigment_debout}


def acteur(cle, qui, encres=None):
    """Le SVG d'un acteur, à mettre une fois dans la page ; jouer(cle, état) l'anime. encres=None : tenue de repos (Pigment porte alors les six encres)."""
    if qui not in QUI: raise ValueError(f"{qui} : inconnu, choisir parmi {', '.join(QUI)}")
    deg = "".join(f'<linearGradient id="{cle}~{n}" x1="{x1}" y1="0" x2="{x2}" y2="1">' + "".join(f'<stop offset="{p}" stop-color="{k}"/>' for p, k in arrets) + "</linearGradient>" for n, (x1, x2, arrets) in DEGRADES.items())
    return f'<g id="{cle}" data-qui="{qui}"><defs>{deg}</defs>{QUI[qui](cle, encres or (NEUTRE if qui == "comete" else None))}</g>'


# ---------- L'animation ----------
ACTEURS_JS = "const {jouer,vie,parole}=(()=>{const HUMEURS=" + json.dumps({h: {"ore": v["ore"], "reg": v.get("reg", (0, 0)), "rieurs": v.get("rieurs", False)} for h, v in HUMEURS.items()}) + f",PAS={PAS},BR={json.dumps([b[0] for b in BRANCHIES])};" + r'''
const memo={}, e=i=>document.getElementById(i), borne=v=>Math.max(0,Math.min(1,v||0));
const tourne=(i,s)=>{ const g=e(i); if(g) g.setAttribute('transform',s); };
// montre une seule variante d'un genre ; ne touche à la page que si elle change
function choisir(c,genre,nom){ const k=c+'~'+genre; if(memo[k]===nom) return; const a=e(k+'-'+memo[k]), b=e(k+'-'+nom); if(a) a.style.display='none'; if(b) b.style.display=''; memo[k]=nom; }
function jouer(c,s={}){
  const g=e(c); if(!g) throw new Error(`acteur « ${c} » absent de la page`);
  const nom=s.humeur||'neutre', h=HUMEURS[nom]; if(!h) throw new Error(`humeur « ${nom} » inconnue`);
  const {x=0,y=0,k=1,angle=0,cligne=0,leve=0,deux=0,queue=0,souffle=0,oreilles=0}=s, qui=g.dataset.qui, v=s.vers||h.reg, ore=h.ore;
  g.setAttribute('transform',`translate(${x} ${y}) scale(${k})`);
  tourne(c+'~tete',`translate(0 ${-(qui==='pigment'?3:1.8)*souffle}) rotate(${angle} 0 70)`);
  tourne(c+'~queue',qui==='comete'?`rotate(${6+queue*5} 20 200)`:`rotate(${4*queue} 20 190)`);
  for(const i of [0,1]){ tourne(c+'~o'+i,`rotate(${ore+oreilles} 48 -40)`); BR.forEach((a,n)=>tourne(c+'~r'+i+n,`rotate(${a+ore*.8+oreilles*(1-n*.25)})`)); }
  choisir(c,'y',cligne>.75?'clos':cligne>.3&&!h.rieurs?'mi':nom); choisir(c,'s',nom);
  document.querySelectorAll(`[id="${c}~y-${memo[c+'~y']}"] .reg`).forEach(r=>r.setAttribute('transform',`translate(${v[0]} ${v[1]})`));
  let b=nom; if(s.parle){ const [a,r]=s.parle; b='son-'+(a<.1?'f':r>.5?(a<.55?'u':'o'):a<.5?'e':a<.82?'m':'a'); } choisir(c,'b',b);
  const d=Math.round(borne(leve)*PAS), q=Math.round(borne(qui==='pigment-debout'?Math.max(leve,deux):deux)*PAS); choisir(c,'d',d); choisir(c,'g',q); choisir(c,'a',d);
}
// la vie au repos : respiration, queue, oreilles, clignements irréguliers. graine : un nombre différent par acteur
function vie(t,graine=0){ const p=3.1+graine%3*.37, u=((t+graine*1.3)%p+p)%p, c=x=>Math.max(0,1-Math.abs(u-x)/.13); return {souffle:Math.sin(t*3.1+graine*2), queue:Math.sin(t*2.6+graine), oreilles:3*Math.sin(t*4.3+graine*1.7), cligne:Math.max(c(1.4),graine%2?c(1.75):0)}; }
// la bouche à l'instant t d'une réplique ; null hors de la réplique, pour rendre la bouche de l'humeur. ips : celui de bouche_voix
function parole(liste,t,ips=24){ const i=Math.floor(t*ips+1e-6); return i>=0&&i<liste.length?liste[i]:null; }
return {jouer,vie,parole}; })();
'''


def bouche_voix(wav, ips=24):
    """[ouverture, rondeur] par image, d'après une réplique en WAV 16 bits. Ouverture : volume, rapporté aux passages forts. Rondeur : son grave et sonore (« o », « ou »), une approximation."""
    with wave.open(str(wav)) as w:
        if w.getsampwidth() != 2: raise ValueError(f"{wav} : WAV 16 bits attendu")
        F, voies = w.getframerate(), w.getnchannels(); s = array.array("h", w.readframes(w.getnframes()))[::voies]
    n = F // ips or 1; R, Z = [], []
    for i in range(0, len(s), n):
        m = s[i:i + n]
        R.append(math.sqrt(sum(x * x for x in m) / len(m))); Z.append(sum((a < 0) != (b < 0) for a, b in zip(m, m[1:])) / len(m) * F / 2)
    fort = sorted(R)[int(len(R) * .9)] if R else 0
    if fort < 30: return [[0, 0] for _ in R]
    voisees = sorted(z for r, z in zip(R, Z) if r > fort * .35) or [0]; grave = voisees[len(voisees) // 4]
    sortie = []
    for r, z in zip(R, Z):
        a = min(1, (r / fort) ** .8) if r > fort * .08 else 0
        if z > 2800: a *= .4                                        # « s », « ch » : bouche presque fermée
        sortie.append([round(a, 2), int(a > .2 and z <= grave)])
    return sortie


# ---------- Images fixes et contrôle ----------
def page(corps, js, l_, h):
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:#1b1240}}svg{{display:block}}text{{font-family:Manjari,sans-serif;font-weight:700}}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {l_} {h}" width="{l_}" height="{h}">{corps}</svg><script>{ACTEURS_JS}{js}</script>')


def controle(sortie):
    """Toutes les expressions et toutes les bouches, photographiées par le moteur des vidéos."""
    r, corps, js = ("rubis", "emeraude"), "", "window.rendu=t=>{"
    def pose(x, y, k, qui, encres, etat, nom=""):
        nonlocal corps, js
        c = f"z{corps.count('data-qui')}"; corps += acteur(c, qui, encres) + f'<text x="{x}" y="{y + 290 * k}" fill="{CR}" font-size="24" text-anchor="middle">{nom}</text>'
        js += f"jouer('{c}',{json.dumps(etat | {'x': x, 'y': y, 'k': k})});"
    for n, h in enumerate(HUMEURS):
        leve = {"leve": 1, "deux": 1} if h == "victoire" else {}
        pose(100 + n * 228, 110, .55, "comete", duo(*r), {"humeur": h} | leve); pose(114 + n * 228, 390, .55, "pigment", None, {"humeur": h} | leve, h)
    for n, (s, v) in enumerate(SONS.items()): pose(100 + n * 228, 660, .55, "comete", None, {"parle": v, "leve": n / 5}); pose(114 + n * 228, 920, .55, "pigment-debout", duo(*r), {"parle": v, "leve": n / 5, "vers": [-6, 0]}, s)
    pose(100 + 6 * 228, 660, .55, "comete", None, {"cligne": 1}); pose(114 + 6 * 228, 920, .55, "pigment-debout", duo(*r), {"cligne": .5}, "clignement")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "page.html").write_text(page(corps, js + "};", 1600, 1100), encoding="utf-8")
        subprocess.run(["nice", "-n", "19", "node", ICI / "rendu.mjs", d / "page.html", d, "1600", "1100", "1", "0,"], check=True, stdout=subprocess.DEVNULL)
        sortie.parent.mkdir(parents=True, exist_ok=True); sortie.write_bytes((d / "0000.jpg").read_bytes())


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--dry-run", action="store_true")
    sortie = ICI / "prive" / "presentateurs-planche.jpg"
    if a.parse_args().dry_run: return print(f"écrirait {sortie}")
    controle(sortie); print(f"ok : {sortie}")


if __name__ == "__main__":
    main()
