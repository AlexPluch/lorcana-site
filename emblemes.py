"""Les emblèmes des decks : un hexagone coupé en deux aux encres du deck, un seul symbole clair au centre (28/12/2026).

But : reconnaître un deck au premier coup d'œil, même en petit. Les encres remplissent tout le fond, dans l'ordre du nom écrit à côté ; le symbole vient des cartes clés du deck, redessiné : jamais un personnage ni un visuel Disney.
SVG pur, 220 × 220, sans filtre. Chargé par strips.py, comme gardiens.py.
"""
import math

NUIT, OR, CLAIR = "#1d1638", "#c9a35a", "#fff8e8"
HEXAGONE = "M110 10L197 60V160L110 210L23 160V60Z"


def polaire(r: float, a: float, cx: float = 110, cy: float = 110) -> tuple:
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def p(x: float, y: float) -> str:
    return f"{x:.1f} {y:.1f}"


def P(r: float, a: float, cx: float = 110, cy: float = 110) -> str:
    return p(*polaire(r, a, cx, cy))


def melange(c: str, d: str, k: float) -> str:
    """Couleur entre c et d (k = part de d)."""
    return "#" + "".join(f"{round(int(c[n:n + 2], 16) * (1 - k) + int(d[n:n + 2], 16) * k):02x}" for n in (1, 3, 5))


# ---------- Outils : f = pièce cernée de nuit, l = trait, o = disque cerné ; le cerne détache le symbole des deux encres ----------
DORE, DORE_OMBRE, CLAIR_OMBRE, CERNE = "#ffd268", "#e09a34", "#e3cfa8", 7


def f(d: str, c: str = CLAIR, t: float = CERNE) -> str:
    return f'<path d="{d}" fill="{c}"' + (f' stroke="{NUIT}" stroke-width="{t}" stroke-linejoin="round"/>' if t else "/>")


def l(d: str, t: float, c: str = CLAIR) -> str:
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{t}" stroke-linecap="round" stroke-linejoin="round"/>'


def cerne(d: str, t: float, c: str = CLAIR) -> str:
    """Un trait épais, cerné de nuit."""
    return l(d, t + CERNE, NUIT) + l(d, t, c)


def o(x: float, y: float, r: float, c: str = CLAIR, t: float = CERNE) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"' + (f' stroke="{NUIT}" stroke-width="{t}"/>' if t else "/>")


def dedans(s: str) -> str:
    """Le sol ou l'eau, coupés au bord de l'hexagone."""
    return f'<g clip-path="url(#eh)">{s}</g>'


def miroir(s: str) -> str:
    return f'{s}<g transform="translate(220 0) scale(-1 1)">{s}</g>'


# ---------- Les symboles ----------
def detective(a: tuple, b: tuple) -> str:
    """Le chapeau posé sur une grande loupe."""
    return (cerne("M141 153L166 180", 15, DORE_OMBRE) + o(112, 126, 41, DORE) + o(112, 126, 29, "#d8f0ff", 5) + l("M94 128Q95 111 110 107", 6, "#fff")
            + f("M66 86C62 52 82 36 104 45C110 48 114 48 120 45C142 36 162 52 158 86Z") + f("M136 43C152 44 160 60 158 86H138C144 70 144 54 136 43Z", CLAIR_OMBRE, 0) + f("M65 72Q112 82 159 72L160 88H64Z", b[1], 5)
            + f("M37 90C54 74 170 74 187 90C184 106 150 101 112 101C74 101 40 106 37 90Z"))


def leviathan(a: tuple, b: tuple) -> str:
    """La machine des profondeurs : gueule ouverte, œil allumé, deux anneaux qui sortent de l'eau."""
    acier, sombre = "#d9efe0", "#8fbfa3"
    return (f("M150 172C150 134 182 134 182 176Z", sombre) + f("M124 40L146 22L148 50ZM150 56L176 48L166 74ZM160 84L184 84L168 104Z", a[1])
            + f("M112 176C118 150 128 132 122 116C116 106 100 108 88 116L52 128C46 120 48 114 54 110L78 100L40 98C34 82 44 62 66 52C92 38 128 36 148 56C174 82 166 130 154 176Z", acier)
            + f("M148 56C174 82 166 130 154 176H136C150 134 156 92 148 56Z", sombre, 0) + l("M136 120Q150 122 160 116M132 140Q146 144 157 138M126 158Q140 162 152 158", 4.500, NUIT)
            + f("M46 98L54 110L62 99ZM66 99.500L73 108L80 100Z", CLAIR, 0) + l("M42 98L84 100", 5, NUIT) + o(96, 72, 14, a[1], 6) + o(96, 72, 6, DORE, 0) + dedans(f("M0 170Q14 154 28 168T56 168T84 168T112 168T140 168T168 168T196 168T224 168V220H0Z", CLAIR) + l("M58 188Q70 178 82 188T106 188T130 188T154 188", 6, sombre)))


def cercle(a: tuple, b: tuple) -> str:
    """Le grand soleil derrière l'arbre de la savane."""
    rayons = "".join(f"M{P(66, t - 8, 110, 104)}L{P(88, t, 110, 104)}L{P(66, t + 8, 110, 104)}Z" for t in range(-198, 20, 24))
    return (f(rayons, CLAIR, 5) + o(110, 104, 56, DORE) + o(110, 104, 42, "#ffe9a8", 0)
            + dedans(f("M0 168Q110 138 220 168V220H0Z", CLAIR) + l("M70 176Q110 166 150 176", 5, CLAIR_OMBRE))
            + f("M98 162C104 140 102 128 82 112L91 106C101 113 106 119 110 128C114 117 122 110 133 105L139 112C122 122 118 138 124 162Z", NUIT, 0)
            + f("M56 112C50 94 70 82 88 88C96 72 126 70 136 84C156 80 172 94 164 110C148 104 134 112 118 107C100 115 76 106 56 112Z", NUIT, 0))


def aile(a: tuple, b: tuple) -> str:
    """Une aile déployée, lancée dans le vent."""
    return (cerne("M58 178H108", 7) + cerne("M86 194H132", 7)
            + f("M48 146C42 100 84 62 186 34C192 50 187 62 177 69C189 73 188 88 173 97C183 103 178 118 161 122C168 131 159 145 143 146C142 158 126 164 110 158C94 172 54 172 48 146Z", "#cbd6e1")
            + l("M177 69Q146 78 122 94M173 97Q144 104 118 116M161 122Q138 126 116 134", 5, NUIT)
            + f("M48 146C44 108 70 80 112 64C122 76 117 88 108 95C119 101 114 115 103 119C110 128 102 140 92 142C92 154 80 164 66 163C54 162 50 156 48 146Z", CLAIR) + l("M62 140C61 118 72 102 90 90", 5, CLAIR_OMBRE))


def gargouille(a: tuple, b: tuple) -> str:
    """Le grimoire aux ailes de gargouille, devant la pleine lune."""
    une = f("M110 122C114 92 130 66 160 46C160 62 168 74 188 80C176 88 174 100 178 116C164 112 156 118 154 132C142 124 126 122 110 132Z", mele(a, b)) + l("M118 112C128 88 142 68 158 54M126 118C142 100 160 90 178 84", 4, NUIT)
    page = f("M110 128C94 114 74 114 56 120V174C74 168 94 170 110 184Z", CLAIR, 6) + l("M70 134q14 -4 27 5M70 148q14 -4 27 5", 4.500, melange(a[1], NUIT, .2))
    return o(110, 72, 40, "#ffe9a8") + o(96, 58, 6, "#f0cf80", 0) + o(126, 50, 4.500, "#f0cf80", 0) + miroir(une) + f("M48 124L110 138L172 124V182L110 198L48 182Z", DORE_OMBRE) + miroir(page)


def mele(a: tuple, b: tuple) -> str:
    return melange(a[0], b[0], .5)


def flamme(a: tuple, b: tuple) -> str:
    """La flamme qui chante."""
    return (f("M116 18C124 54 172 76 168 130C165 168 140 190 110 190C80 190 54 168 52 132C50 104 68 88 74 58C90 64 96 76 96 88C108 72 116 48 116 18Z", CLAIR)
            + f("M118 60C124 84 152 96 150 134C148 162 130 178 110 178C88 178 72 162 70 138C69 122 78 110 82 98C90 104 96 110 98 118C108 104 118 86 118 60Z", DORE, 0)
            + cerne("M94 156V116L134 106V146", 0, NUIT) + l("M94 156V114L134 104V146M94 126L134 116", 8, NUIT) + o(84, 157, 12, NUIT, 0) + o(124, 148, 12, NUIT, 0))


def horloge(a: tuple, b: tuple) -> str:
    """Une montre dont l'aiguille repart en arrière."""
    return (cerne("M110 42V30", 12, DORE) + f'<circle cx="110" cy="22" r="10" fill="none" stroke="{NUIT}" stroke-width="13"/><circle cx="110" cy="22" r="10" fill="none" stroke="{DORE}" stroke-width="6"/>' + o(110, 116, 70, DORE) + o(110, 116, 56, CLAIR, 5)
            + "".join(l(f"M{P(48, t, 110, 116)}L{P(42, t, 110, 116)}", 6, NUIT) for t in (0, 90, 180)) + l(f"M{P(34, -10, 110, 116)}A34 34 0 1 0 {P(34, -100, 110, 116)}".replace("1 0", "0 0", 1), 9, b[1])
            + f(f"M{P(50, -98, 110, 116)}L{P(17, -98, 110, 116)}L{P(39, -138, 110, 116)}Z", b[1], 0) + l("M110 116L128 142M110 116H86", 9, NUIT) + o(110, 116, 8, NUIT, 0))


def couronne(a: tuple, b: tuple) -> str:
    """La couronne des Princesses, ses joyaux aux deux encres."""
    return (f("M52 150L36 78L76 106L110 46L144 106L184 78L168 150Z", DORE) + f("M144 106L184 78L168 150H140Z", DORE_OMBRE, 0) + o(36, 74, 11, CLAIR) + o(110, 42, 13, CLAIR) + o(184, 74, 11, CLAIR)
            + f("M50 144Q110 160 170 144L166 176Q110 192 54 176Z", CLAIR) + f("M110 88L126 112L110 136L94 112Z", b[1], 5) + o(78, 163, 7, a[1], 4) + o(110, 168, 7, b[1], 4) + o(142, 163, 7, a[1], 4))


def boule_de_neige(a: tuple, b: tuple) -> str:
    """La boule de neige qui dévale la pente et grossit : Ambre/Acier aggro."""
    flocon = lambda x, y, r: "".join(l(f"M{P(r, t, x, y)}L{P(r, t + 180, x, y)}", 5, CLAIR) for t in (30, 90, 150))
    return (dedans(f("M0 116L220 212V220H0Z", CLAIR) + l("M34 150L96 177", 5, CLAIR_OMBRE)) + cerne("M40 62L72 76", 8, DORE) + cerne("M34 90L58 100", 8, DORE) + cerne("M66 40L90 51", 8, DORE)
            + o(128, 112, 50, "#eef6ff") + f("M170 85A50 50 0 0 1 100 153A56 56 0 0 0 170 85Z", "#b9cbdd", 0) + l("M96 108A34 34 0 0 1 122 79", 7, "#fff") + l("M128 136A24 24 0 0 0 150 118", 5, "#9fb4c9") + flocon(160, 44, 11))


# archétype de meta.json : symbole
SYMBOLES = {"detectives": detective, "leviathan": leviathan, "circle": cercle, "green-steel": aile, "purple-steel": gargouille, "yurple": flamme, "retro": horloge, "princesses": couronne, "amber-steel": boule_de_neige}


def embleme(archetype: str, a: tuple, b: tuple) -> str:
    """L'emblème d'un deck. a, b : ses deux encres, en (clair, base, ombre)."""
    def fondu(cle: str, c: tuple) -> str:
        return (f'<linearGradient id="{cle}-{archetype}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{melange(c[1], c[0], .2)}"/>'
                f'<stop offset="1" stop-color="{melange(c[1], c[2], .35)}"/></linearGradient>')
    symbole = SYMBOLES[archetype](a, b).replace("url(#eh)", f"url(#eh-{archetype})")
    moities = "".join(f'<path d="{d}" fill="url(#{cle}-{archetype})" stroke="url(#{cle}-{archetype})" stroke-width="3" stroke-linejoin="round"/>'
                      for cle, d in (("ea", "M110 10L23 60V160L110 210Z"), ("eb", "M110 10L197 60V160L110 210Z")))
    return (f'<svg viewBox="0 0 220 220"><defs>{fondu("ea", a)}{fondu("eb", b)}<clipPath id="eh-{archetype}"><path d="{HEXAGONE}"/></clipPath></defs><path d="{HEXAGONE}" fill="{OR}" stroke="{OR}" stroke-width="16" stroke-linejoin="round"/>'
            f'<path d="{HEXAGONE}" fill="{NUIT}" stroke="{NUIT}" stroke-width="8" stroke-linejoin="round"/>{moities}{symbole}</svg>')
