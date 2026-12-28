"""Les emblèmes des decks : un hexagone coupé en deux aux encres du deck, un seul symbole clair au centre (28/12/2026).

But : reconnaître un deck au premier coup d'œil, même en petit. Les encres remplissent tout le fond, dans l'ordre du nom écrit à côté ; le symbole vient des cartes clés du deck, redessiné : jamais un personnage ni un visuel Disney.
SVG pur, 220 × 220, sans filtre. Chargé par strips.py, comme gardiens.py.
"""
import math

NUIT, OR, CLAIR = "#1d1638", "#c9a35a", "#fff8e8"
HEXAGONE = "M110 10L197 60V160L110 210L23 160V60Z"
C, N = CLAIR, NUIT


def polaire(r: float, a: float, cx: float = 110, cy: float = 110) -> tuple:
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def p(x: float, y: float) -> str:
    return f"{x:.1f} {y:.1f}"


def P(r: float, a: float, cx: float = 110, cy: float = 110) -> str:
    return p(*polaire(r, a, cx, cy))


def melange(c: str, d: str, k: float) -> str:
    """Couleur entre c et d (k = part de d)."""
    return "#" + "".join(f"{round(int(c[n:n + 2], 16) * (1 - k) + int(d[n:n + 2], 16) * k):02x}" for n in (1, 3, 5))


# ---------- Outils : f = forme pleine, l = trait, o = disque ----------
def f(d: str, c: str = CLAIR, plus: str = "") -> str:
    return f'<path d="{d}" fill="{c}" {plus}/>'


def l(d: str, t: float, c: str = CLAIR) -> str:
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{t}" stroke-linecap="round" stroke-linejoin="round"/>'


def o(x: float, y: float, r: float, c: str = CLAIR, plus: str = "") -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {plus}/>'


def membre(points: list, largeurs: list, filet: bool = False, couleur: str = CLAIR) -> str:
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
    return f'<path d="{chemin}" fill="{couleur}"{f" stroke=\"{NUIT}\" stroke-width=\"1.300\"" if filet else ""}/>'


# ---------- Les huit symboles ----------
def detective() -> str: # chapeau, et la loupe dessous
    return (f("M67 78C65 50 84 42 104 50C110 53 114 53 120 50C140 42 157 50 155 78Z")+f("M66 70H156L157 82H65Z",N)+f("M44 88C64 74 158 74 178 88C182 94 172 99 160 97C130 91 92 91 62 97C50 99 40 94 44 88Z")
            +l("M128 150L150 174",13)+o(110,132,27,"none",f'stroke="{C}" stroke-width="10"')+l("M97 128Q100 117 111 116",5))


def leviathan() -> str: # le serpent-machine sort des vagues
    return (f("M148 150C158 134 158 116 146 102C138 94 126 96 112 100L70 106C60 107 54 102 56 95L64 92L58 84C64 64 84 50 108 48L118 30L128 48L144 38L146 58L166 56L160 74L182 82L170 96C180 116 180 134 174 152L148 150Z")
            +o(104,72,9,N)+o(104,72,3.6,C)+l("M66 93L112 87",4,N)+f("M76 92l4 9l5 -10zM92 90l4 9l5 -10z",N)+l("M160 108L172 104M163 123L176 121M160 138L175 139",4,N)
            +l("M52 168Q62 157 72 168T92 168T112 168T132 168T152 168T168 166",9)+l("M80 187Q90 177 100 187T120 187T140 187",8))


def cercle() -> str: # le soleil se lève sur la savane
    return (f'<path d="M63 120A47 47 0 1 1 157 120Z" fill="{C}"/>'+''.join(f(f"M{P(55,t-6.5,110,118)}L{P(75,t,110,118)}L{P(55,t+6.5,110,118)}Z") for t in(-172,-149,-126,-103,-77,-54,-31,-8))
            +f("M44 132C70 122 150 122 176 132C180 138 176 142 168 141C140 136 80 136 52 141C44 142 40 138 44 132Z")+f("M106 142C104 124 100 112 88 102L93 98C101 104 105 110 108 116C111 106 118 98 127 93L131 98C119 108 114 124 114 142Z",N)
            +f("M66 101C70 86 88 80 104 83C118 74 144 80 150 97C136 93 122 100 110 97C96 103 80 96 66 101Z",N)+l("M72 160Q110 151 148 160",8))


def aile() -> str: # une aile déployée, le vent dessous
    pl=[((62,132),(96,72),(172,46),17),((66,138),(108,92),(178,74),16),((72,144),(116,110),(172,100),15),((80,149),(120,126),(158,123),14),((88,152),(116,142),(138,142),12)]
    return ''.join(membre([p0,p1,p2],[10,w+5,8],False,C) for p0,p1,p2,w in pl)+f("M52 126C56 108 74 92 92 88C88 112 92 134 104 152C84 160 48 156 52 126Z")+l("M68 170H128M88 187H132",8)


def gargouille() -> str: # le grimoire aux ailes de gargouille, sous la lune
    w="M110 112C120 84 138 66 164 56C164 70 170 80 180 86C170 90 167 98 169 110C158 106 151 111 149 122C138 116 124 116 110 124Z"
    return (f(w)+f'<g transform="translate(220 0) scale(-1 1)">{f(w)}</g>'+l("M118 108C132 86 146 74 162 62M122 114C138 100 156 92 174 88",3.6,N)+l("M102 108C88 86 74 74 58 62M98 114C82 100 64 92 46 88",3.6,N)
            +f("M110 122C94 108 74 108 58 114V168C76 162 94 164 110 178C126 164 144 162 162 168V114C146 108 126 108 110 122Z",C,f'stroke="{N}" stroke-width="5" stroke-linejoin="round"')+l("M110 124V174M72 126q14 -4 26 5M72 141q14 -4 26 5M148 126q-14 -4 -26 5M148 141q-14 -4 -26 5",4.4,N)
            +f("M116 34A20 20 0 1 0 128 66A17 17 0 1 1 116 34Z"))


def flamme() -> str: # la flamme qui chante
    return (f("M114 28C120 62 164 78 160 128C157 164 134 182 110 182C84 182 62 164 60 130C58 104 74 92 80 64C94 70 98 80 98 92C110 78 116 56 114 28Z")
            +f'<ellipse cx="98" cy="152" rx="13" ry="10" transform="rotate(-18 98 152)" fill="{N}"/><ellipse cx="132" cy="144" rx="13" ry="10" transform="rotate(-18 132 144)" fill="{N}"/>'+l("M108 148V108L142 100V140",7,N)+l("M108 118L142 110",7,N))


def horloge() -> str: # l'heure repart en arrière
    return (l(f"M{P(62,-28)}A62 62 0 1 1 {P(62,-122)}",12)+f(f"M{P(84,-116)}L{P(40,-116)}L{P(63,-82)}Z")
            +''.join(l(f"M{P(44,t)}L{P(38,t)}",5) for t in(0,90,180))+l("M110 112V82M110 112L90 126",9)+o(110,112,7))


def couronne() -> str:
    return (f("M56 146L42 78L78 106L110 54L142 106L178 78L164 146Q110 158 56 146Z")+o(42,72,9)+o(110,46,10)+o(178,72,9)+f("M57 156Q110 168 163 156L161 172Q110 184 59 172Z")
            +f("M110 106L122 124L110 142L98 124Z",N)+o(76,130,6,N)+o(144,130,6,N))


# archétype de meta.json : symbole
SYMBOLES = {"detectives": detective, "leviathan": leviathan, "circle": cercle, "green-steel": aile, "purple-steel": gargouille, "yurple": flamme, "retro": horloge, "princesses": couronne}


def embleme(archetype: str, a: tuple, b: tuple) -> str:
    """L'emblème d'un deck. a, b : ses deux encres, en (clair, base, ombre)."""
    def fondu(cle: str, c: tuple) -> str:
        return (f'<linearGradient id="{cle}-{archetype}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{melange(c[1], c[0], .2)}"/>'
                f'<stop offset="1" stop-color="{melange(c[1], c[2], .35)}"/></linearGradient>')
    moities = "".join(f'<path d="{d}" fill="url(#{cle}-{archetype})" stroke="url(#{cle}-{archetype})" stroke-width="3" stroke-linejoin="round"/>'
                      for cle, d in (("ea", "M110 10L23 60V160L110 210Z"), ("eb", "M110 10L197 60V160L110 210Z")))
    return (f'<svg viewBox="0 0 220 220"><defs>{fondu("ea", a)}{fondu("eb", b)}</defs><path d="{HEXAGONE}" fill="{OR}" stroke="{OR}" stroke-width="16" stroke-linejoin="round"/>'
            f'<path d="{HEXAGONE}" fill="{NUIT}" stroke="{NUIT}" stroke-width="8" stroke-linejoin="round"/>{moities}{SYMBOLES[archetype]()}</svg>')
