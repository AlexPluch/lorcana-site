"""Dessin animé vertical « La pioche parfaite » (1080 × 1920) : Flammèche, presque battue, supplie sa pioche.

Chargé par video.py. Situation inventée, personnages de strips.py, aucun visuel Disney, aucune personne réelle.
"""
import strips as S
from video_main_cachee import OUTILS_JS, bulle, carte, personnage, texte

ID = "la-pioche-parfaite"
DUREE = 26.0
PUBLIEE = "2026-12-23T12:48:14+01:00"   # mise en ligne, pour les données lues par Google
ATTENTE = 17.4   # seconde de l'image affichée avant la lecture
TITRE = "La pioche parfaite"
SUITE = '<p><a href="pioche.html">Calcule tes chances de pioche</a>, ou va voir <a href="a-revoir.html">de vrais retournements de tournoi</a>.</p>'
TEXTE = ["Ondin a cinq personnages en jeu : « 19 Lore. Plus qu'un ! »",
         "Flammèche n'a plus rien : « Il me faut LA carte. » Ondin : « Une chance sur dix. J'ai compté. »",
         "Flammèche se tourne vers sa pioche : « Pioche, s'il te plaît… » La pioche ouvre un œil : « On dit quoi ? »",
         "« Belle pioche ? » « Plus fort. » Flammèche hurle : « Magnifique pioche ! »",
         "La carte sort lentement, dans la lumière, puis claque sur la table. Les cinq personnages d'Ondin s'épuisent un par un. « Tous épuisés ?! » La pioche : « De rien. »",
         "Le vrai calcul : 4 exemplaires dans 40 cartes restantes, c'est 1 chance sur 10 à chaque pioche."]
T = S.T
RANGEE = (("epee", 2), ("tour", 4), ("oeil", 3), ("fiole", 5), ("tour", 1))


def pioche():
    """La pioche : un paquet de cartes de dos, avec un visage. Centrée en (0, 0), environ 80 × 120."""
    dos = "".join(f'<rect x="{-36 + i * 1.5}" y="{-46 + i * 5}" width="72" height="96" rx="8" fill="{"#7a4a2a" if i else "#e0703f"}" stroke="{T}" stroke-width="2.4"/>' for i in (4, 3, 2, 1, 0))
    ouverts = "".join(f'<ellipse cx="{x}" cy="-8" rx="8" ry="9.5" fill="#fffaf0" stroke="{T}" stroke-width="2"/><circle cx="{x + 1}" cy="-7" r="4.4" fill="{T}"/><circle cx="{x + 2.6}" cy="-9.5" r="1.6" fill="#fff"/>' for x in (-14, 14))
    clos = "".join(S.trait(f"M{x - 8} -7q8 6 16 0", 3) for x in (-14, 14))
    clin = S.trait("M6 -7q8 -8 16 0", 3)
    oeil = '<ellipse cx="-14" cy="-8" rx="8" ry="9.5" fill="#fffaf0" stroke="#3b2416" stroke-width="2"/><circle cx="-13" cy="-7" r="4.4" fill="#3b2416"/><circle cx="-11.4" cy="-9.5" r="1.6" fill="#fff"/>'
    return (dos + '<rect x="-36" y="-46" width="72" height="96" rx="8" filter="url(#grain)" opacity=".4"/><rect x="-30" y="-40" width="60" height="84" rx="5" fill="none" stroke="#ffd9a0" stroke-width="2"/>'
            + f'<g id="p-dort">{clos}{S.trait("M-4 14q4 2 8 0", 2.6)}</g><g id="p-veille" opacity="0">{ouverts}{S.trait("M-22 -21l14 3M22 -24l-14 2", 3)}{S.trait("M-7 15q8 3 14 -2", 2.8)}</g>'
            + f'<g id="p-parle" opacity="0">{ouverts}{S.trait("M-22 -21l14 3M22 -24l-14 2", 3)}<ellipse cx="0" cy="17" rx="7" ry="8" fill="{T}"/></g>'
            + f'<g id="p-ravie" opacity="0">{oeil}{clin}<path d="M-12 11q12 16 24 0z" fill="{T}"/></g>'
            + '<ellipse cx="-24" cy="8" rx="6" ry="3.6" fill="#ffd0b0" opacity=".7"/><ellipse cx="24" cy="8" rx="6" ry="3.6" fill="#ffd0b0" opacity=".7"/>')


def page(police):
    f = personnage("flammeche", "f", ["triste", "colere", "doux", "surpris", "chante", "fier"], {"bas": (False, False), "haut": (True, True)})
    o = personnage("ondin", "o", ["fier", "malin", "surpris", "triste"], {"bas": (False, False), "haut": (True, True)})
    rangee = "".join(f'<g id="r{i}">{carte(s, n)}</g>' for i, (s, n) in enumerate(RANGEE))
    rayons = "".join(f'<path d="M0 0L-74 -950L74 -950z" fill="#fff1b8" opacity=".6" transform="rotate({a})"/>' for a in range(0, 360, 30))
    zzz = "".join(f'<g id="z{i}">{texte(0, 0, "z", 20 + 7 * i, "#fffaf0")}</g>' for i in range(3))
    gouttes = "".join(f'<path id="s{i}" opacity="0" d="M0 -11Q8 2 0 7Q-8 2 0 -11z" fill="#d8f0ff" stroke="{T}" stroke-width="2.2"/>' for i in range(3))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960" width="1080" height="1920"><defs>{S.FILTRES}
<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3b99a"/><stop offset=".55" stop-color="#f9dfb8"/><stop offset="1" stop-color="#fbeed3"/></linearGradient>
<linearGradient id="bois" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#8a5631"/></linearGradient></defs>
<g id="camera">
<rect x="-60" y="-60" width="660" height="1080" fill="url(#ciel)"/>
<circle cx="270" cy="470" r="225" fill="#fff4d6" opacity=".75" filter="url(#aqua)"/>
<path d="M-60 560Q80 480 220 535T450 500T600 525V760H-60z" fill="#d9a06b" opacity=".8" filter="url(#aqua)"/>
<path d="M-60 612Q120 562 300 602T600 586V760H-60z" fill="#b5764a" filter="url(#aqua)"/>
<g id="flam">{f}</g><g id="ond">{o}{gouttes}</g>
<rect x="-60" y="672" width="660" height="480" fill="url(#bois)" filter="url(#aqua)"/>{S.trait("M-60 674Q270 666 600 674", 4)}
<g opacity=".25">{S.trait("M-20 800Q180 792 420 802M330 856Q430 850 580 858M-30 912Q80 904 180 914", 2.4)}{S.trait(S.spirale(470, 892, 13, 1.5), 2)}</g>
{rangee}
<rect id="ombre" x="-60" y="-60" width="660" height="1220" fill="#2b1a45" opacity="0"/>
<g id="halo" opacity="0">{rayons}</g>
<g id="tiree" opacity="0"><rect x="-36" y="-49" width="72" height="98" rx="10" fill="#ffd36b"/>{carte("etoile", 6)}</g>
<g id="pioche">{pioche()}</g>{zzz}
{bulle("b1", 385, 440, 340, ["19 Lore.", "Plus qu'un !"])}
{bulle("b2", 170, 440, 190, ["Il me faut", "LA carte."])}
{bulle("b3", 385, 440, 335, ["Une chance sur dix.", "J'ai compté."])}
{bulle("b4", 170, 440, 200, ["Pioche, s'il te plaît…"])}
{bulle("b5", 285, 806, 330, ["On dit quoi ?"], 23)}
{bulle("b6", 170, 440, 190, ["Belle pioche ?"])}
{bulle("b7", 285, 806, 330, ["Plus fort."], 23)}
{bulle("b8", 170, 440, 262, ["MAGNIFIQUE", "PIOCHE !"], 46, True)}
{bulle("b9", 385, 440, 340, ["Tous épuisés ?!"])}
{bulle("b10", 285, 806, 330, ["De rien."], 28)}
</g>
<g id="bandeau">{texte(270, 128, TITRE, 34, "#8a2b17")}{S.signature(270, 170, 25, "#8a2b17", sur_clair=True)}</g>
<g id="titre"><rect x="-10" y="-10" width="560" height="980" fill="#5a1d14"/><rect x="-10" y="-10" width="560" height="980" filter="url(#grain)" opacity=".5"/>
<g id="titre-t">{texte(270, 400, "La pioche", 86, "#ffe9a8")}{texte(270, 490, "parfaite", 86, "#ffe9a8")}{texte(270, 560, "Un épisode des esprits d'encre", 25, "#fffaf0")}{S.signature(270, 850, 40, "#ffe9a8")}</g></g>
<g id="conseil" opacity="0"><rect x="34" y="112" width="472" height="232" rx="26" fill="#fffaf0" stroke="{T}" stroke-width="4" filter="url(#tremble)"/>
{texte(270, 168, "Le vrai calcul", 30, "#1f5a99")}{texte(270, 222, "4 exemplaires dans", 34)}{texte(270, 264, "40 cartes restantes :", 34)}{texte(270, 314, "1 chance sur 10", 42, "#8a2b17")}</g>
<g id="marque" opacity="0">{S.signature(270, 394, 40, "#3b2416", sur_clair=True)}</g>
</svg>'''
    js = OUTILS_JS + r'''
const CLAQUE=18.55, PIX=270, PIY=866;
window.rendu=t=>{
  const im=Math.round(t*12);
  document.querySelector('#tremble feTurbulence').setAttribute('seed',4+Math.floor(im/2)%3);
  // caméra : gros plan sur la pioche quand elle se réveille, secousses au cri et à l'impact
  const zp=[[10.0,0],[10.45,1],[11.75,1],[12.05,0],[13.2,0],[13.45,1],[14.3,1],[14.55,0]], g=K(t,zp);
  const sec=(entre(t,14.65,15.7)?[6,-7,5,-4][im%4]:0)+(entre(t,CLAQUE,CLAQUE+.35)?[9,-8][im%2]:0);
  tr('camera',`translate(${270+sec} ${480+sec*.6}) scale(${1+.75*g}) translate(${-(270+20*g)} ${-(480+336*g)})`);
  op('titre',K(t,[[1.6,1],[1.95,0]])); tr('titre-t',`translate(0 ${K(t,[[0,24],[.4,0]])})`);
  op('bandeau',t<10||entre(t,12.05,13.2)||entre(t,14.55,21.4)?1:0);
  // Flammèche
  const cri=entre(t,14.6,15.9), joie=t>=CLAQUE, fs=1+.025*Math.sin(t*5)+(cri?.09*Math.sin((t-14.6)/1.3*Math.PI):0);
  const fsaut=joie&&t<21.4?-Math.abs(Math.sin((t-CLAQUE)*6))*26:0;
  tr('flam',`translate(150 ${655+fsaut}) rotate(${K(t,[[4.4,0],[4.8,-5],[8.6,-5],[8.9,8],[13.6,8],[14.6,-6],[16,0]])}) scale(${1.7/fs} ${1.7*fs}) translate(0 -55)`);
  visage('f',choix(t,[[0,'triste'],[8.8,'doux'],[10.4,'triste'],[12.0,'doux'],[13.4,'triste'],[14.55,'chante'],[16.0,'surpris'],[CLAQUE,'doux'],[21.4,'fier']]));
  pose('f',cri||entre(t,CLAQUE,21.4)?'haut':'bas');
  // Ondin
  const os=1+.025*Math.sin(t*4.6+1), peur=entre(t,16.4,CLAQUE)?[1.5,-1.5][im%2]:0, choc=K(t,[[CLAQUE,0],[CLAQUE+.15,-40],[CLAQUE+.35,0]]);
  tr('ond',`translate(${392+peur} ${655+choc}) rotate(${K(t,[[2.2,0],[2.5,6],[4.2,0],[6.2,0],[6.5,5],[8.6,0]])}) scale(${1.7/os} ${1.7*os}) translate(0 -55)`);
  visage('o',choix(t,[[0,'fier'],[6.2,'malin'],[14.6,'surpris'],[16.0,'malin'],[16.9,'surpris'],[20.4,'triste']]));
  pose('o',entre(t,2.2,4.2)||entre(t,CLAQUE,19.3)?'haut':'bas');
  for(let i=0;i<3;i++){ const c=(t*1.1+i/3)%1; op('s'+i,entre(t,16.9,23)?1-c:0); tr('s'+i,`translate(${[-44,46,36][i]} ${-30+c*42}) scale(${.7+.2*i})`); }
  // les cinq personnages d'Ondin : droits, puis épuisés l'un après l'autre
  for(let i=0;i<5;i++){ const a=CLAQUE+.12+i*.13, r=K(t,[[a,0],[a+.14,100],[a+.24,90]]), h=K(t,[[a,0],[a+.08,-16],[a+.2,0]]);
    tr('r'+i,`translate(${110+i*80} ${735+h}) rotate(${r+[-2,1,-1,2,-1][i]}) scale(.86)`); }
  // la pioche
  const reveil=t>=9.95, parle=(entre(t,10.45,11.3)||entre(t,13.5,14.1)||entre(t,20.5,21.1))&&im%4<2, ravie=t>=15.9&&!entre(t,20.5,21.1);
  op('p-dort',reveil?0:1); op('p-parle',parle?1:0); op('p-ravie',ravie?1:0); op('p-veille',reveil&&!parle&&!ravie?1:0);
  const ps=1+(reveil?.02:.035)*Math.sin(t*(reveil?5:2.4))+K(t,[[9.95,0],[10.1,.16],[10.3,0]])+(entre(t,15.9,16.4)?.05*Math.sin((t-15.9)*40):0);
  tr('pioche',`translate(${PIX} ${PIY}) rotate(${entre(t,15.9,16.4)?[3,-3][im%2]:0}) scale(${1.18/ps} ${1.18*ps})`);
  for(let i=0;i<3;i++){ const c=(t*.45+i/3)%1; op('z'+i,!reveil&&t>2?Math.sin(c*Math.PI):0); tr('z'+i,`translate(${322+c*34+6*Math.sin(c*7)} ${832-c*62})`); }
  // la carte sort lentement dans la lumière, s'arrête, puis claque
  const y=K(t,[[16.3,860],[17.3,640],[18.2,600]]), vue=t>=16.3, cx=K(t,[[18.2,270],[CLAQUE,430]],x=>x*x), cy=t<18.2?y:K(t,[[18.2,600],[18.35,560],[CLAQUE,862]]);
  op('tiree',vue?1:0); tr('tiree',`translate(${cx} ${cy}) rotate(${t<18.2?3*Math.sin(t*3):K(t,[[18.2,0],[CLAQUE,8]])}) scale(${K(t,[[16.3,.9],[17.3,1.7],[18.2,1.9],[CLAQUE,1.15]])})`);
  const lum=K(t,[[16.3,0],[16.9,1],[18.25,1],[CLAQUE,0]]); op('ombre',.55*lum); op('halo',lum); tr('halo',`translate(${cx} ${cy}) rotate(${t*22})`);
  // bulles
  pop('b1',t,2.3,4.2); pop('b2',t,4.5,6.1); pop('b3',t,6.3,8.5); pop('b4',t,8.75,10.0); pop('b5',t,10.5,11.75); pop('b6',t,12.1,13.2); pop('b7',t,13.5,14.3); pop('b8',t,14.6,15.9); pop('b9',t,19.1,20.4); pop('b10',t,20.5,21.3);
  op('conseil',t>=21.4?K(t,[[21.4,0],[21.65,1]]):0); tr('conseil',`translate(0 ${K(t,[[21.4,-40],[21.7,6],[21.85,0]])})`);
  op('marque',K(t,[[23.2,0],[23.6,1]]));
};
rendu(0);'''
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}'
            f'body{{margin:0;background:#000}}svg{{display:block}}text{{font-family:Manjari,sans-serif}}</style>{svg}<script>{js}</script>')


def bande_son(p):
    for i, m in enumerate((57, 60, 64, 69)):
        p.pizz(.15 + i * .16, m, .26)
    # petite marche en mineur (motif original) tant que tout va mal ; elle se tait quand la pioche se réveille
    basse, chant = (45, 52, 45, 52, 41, 48, 40, 47), (69, None, 72, 71, 69, None, 64, None, 65, None, 69, 67, 64, None, 62, None)
    t, i = 2.0, 0
    while t < 9.8:
        if i % 2 == 0: p.pizz(t, basse[i // 2 % 8], .2)
        if chant[i % 16]: p.pizz(t, chant[i % 16], .1)
        t += .24; i += 1
    for b, v in ((2.3, 560), (4.5, 380), (6.3, 560), (8.75, 400), (12.1, 420), (19.1, 620)):
        p.plop(b, .3, v)
    p.plop(9.95, .35, 820)                                                                                  # un œil s'ouvre
    grave = (420, 900, 2300)
    for d, h in ((10.5, 55), (10.72, 55), (10.94, 60)): p.voix(d, .18, h, .34, grave)                       # « On dit quoi ? »
    for d, h in ((13.5, 57), (13.76, 52)): p.voix(d, .22, h, .36, grave)                                    # « Plus fort. »
    for k, h in enumerate((67, 69, 71, 74, 76)): p.voix(14.6 + k * .2, .19 if k < 4 else .5, h, .5)          # le cri
    p.choc(14.62, .4)
    for k in range(6): p.choc(15.9 + k * .08, .12)                                                          # la pioche tremble
    n, t = 0, 16.4                                                                                          # roulement de plus en plus serré
    while t < 18.15:
        p.choc(t, .08 + .2 * (t - 16.4) / 1.75); t += max(.055, .16 - .012 * n); n += 1
    for k, h in enumerate((60, 64, 67, 72, 76, 79, 84)): p.pizz(16.5 + k * .23, h, .13 + .015 * k)
    p.souffle(18.2, .35, 1.0, .25); p.choc(18.55, .95); p.souffle(18.55, .5, .7, .4)
    for k in range(5): p.souffle(18.67 + k * .13, .12, .5, .3); p.plop(18.72 + k * .13, .2, 520 - 60 * k)   # cinq cartes s'épuisent
    p.voix(20.5, .2, 60, .34, grave); p.voix(20.74, .34, 55, .34, grave)                                    # « De rien. »
    p.plop(21.4, .3, 500)
    for k, m in enumerate((57, 61, 64, 69, 73)): p.pizz(22.3 + k * .13, m, .24)
    for m in (57, 64, 69, 73): p.pizz(23.2, m, .15)
