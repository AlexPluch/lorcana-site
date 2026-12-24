"""Dessin animé vertical « Hors d'atteinte » (1080 × 1920) : Flammèche vise Zéphyrine, que personne ne peut choisir.

Chargé par video.py. Situation inventée, personnages de strips.py. La vraie carte Milo Thatch est montrée entière dans le panneau de fin,
pour illustrer la règle : l'image est lue chez Ravensburger au moment du rendu et gardée dans prive/visuels/ (hors de Git).
"""
import base64, json, urllib.request
from pathlib import Path

import strips as S
from video_main_cachee import OUTILS_JS, bulle, personnage, texte

ID = "hors-d-atteinte"
DUREE = 27.0
PUBLIEE = "2026-12-23T13:56:16+01:00"   # mise en ligne, pour les données lues par Google
ATTENTE = 5.6   # seconde de l'image affichée avant la lecture
TITRE = "Hors d'atteinte"
CARTE = "Milo Thatch - Getting His Hands Dirty"
SUITE = '<p>Le mot-clé, expliqué : <a href="regles.html">les règles et les mots-clés</a>.</p>'
TEXTE = ["Flammèche bande son arc : « Je te choisis. Bannie ! »",
         "La flèche file vers Zéphyrine, fait demi-tour et se plante aux pieds de Flammèche. Zéphyrine : « Raté. »",
         "Trois flèches de plus, trois demi-tours. Zéphyrine : « Hors d'atteinte. Tu ne peux pas me choisir. »",
         "Zéphyrine part à l'aventure : « Bon, moi je file gagner du Lore. » Sa carte s'épuise.",
         "Flammèche pose son arc : « Tu es épuisée ? Alors je te défie ! » Zéphyrine : « Ah. Ça, tu as le droit… »",
         "La règle : tes adversaires ne peuvent pas choisir un personnage Hors d'atteinte, sauf pour le défier. Exemple : Milo Thatch, Se salit les mains."]
T = S.T
RACINE = Path(__file__).resolve().parent


def vraie_carte():
    """L'image française de la carte, en data URI (le rendu ne dépend alors d'aucun réseau)."""
    cache = RACINE / "prive" / "visuels" / f"{ID}.img"
    if not cache.exists():
        base = json.loads((RACINE / "docs" / "cartes.json").read_text(encoding="utf-8"))
        c = next(c for c in base["cartes"] if c["en"] == CARTE)
        adresse = base["images"] + c["imp"][0].get("image", c["imp"][0]["mini"])
        cache.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(adresse, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            cache.write_bytes(r.read())
    b = cache.read_bytes()
    genre = "png" if b[:4] == b"\x89PNG" else "webp" if b[8:12] == b"WEBP" else "jpeg" if b[:2] == b"\xff\xd8" else None
    if not genre:
        raise SystemExit(f"{cache} n'est pas une image")
    return f"data:image/{genre};base64,{base64.b64encode(b).decode()}"


def fleche(ident):
    """Flèche pointée vers la droite, pointe en (0, 0)."""
    return (f'<g id="{ident}" opacity="0"><path d="M-70 0H-8" stroke="{T}" stroke-width="7" stroke-linecap="round"/><path d="M-70 0H-8" stroke="#c98d55" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M4 0L-16 -10L-11 0L-16 10z" fill="#dfe6ec" stroke="{T}" stroke-width="2.6" stroke-linejoin="round"/><path d="M-60 0l-14 -11h-12l12 11l-12 11h12z" fill="#ff9a5c" stroke="{T}" stroke-width="2.4" stroke-linejoin="round"/></g>')


def page(police):
    f = personnage("flammeche", "f", ["fier", "colere", "surpris", "malin", "chante", "triste"], {"bas": (False, False), "haut": (True, True)})
    z = personnage("zephyrine", "z", ["clin", "malin", "dort", "surpris", "fier", "doux"], {"bas": (False, False), "haut": (True, True)})
    arc = (f'<path d="M0 -58Q44 0 0 58" fill="none" stroke="{T}" stroke-width="11" stroke-linecap="round"/><path d="M0 -58Q44 0 0 58" fill="none" stroke="#c98d55" stroke-width="6" stroke-linecap="round"/>'
           f'<path id="corde" d="M0 -58L0 0L0 58" fill="none" stroke="#fffaf0" stroke-width="2.6"/>')
    # la carte de Zéphyrine : une feuille au vent, dans un halo
    feuille = f'<path d="M-14 12Q-18 -14 14 -18Q18 12 -14 12zM-14 12L6 -8" transform="translate(0 -12)" fill="#c3f0b6" stroke="{T}" stroke-width="2.6" stroke-linejoin="round"/>'
    carte_z = (f'<rect x="-31" y="-44" width="62" height="88" rx="7" fill="#fffaf0"/><rect x="-25" y="-38" width="50" height="50" rx="4" fill="#4caf6e" filter="url(#aqua)"/>{feuille}'
               f'<path d="M-20 22H20M-20 30H12" stroke="{T}" stroke-width="2" opacity=".45"/>' + S.trait("M-31 -37q0 -7 7 -7h48q7 0 7 7v74q0 7 -7 7h-48q-7 0 -7 -7z", 3))
    fleches = "".join(fleche(f"a{i}") for i in range(4))
    boings = "".join(f'<g id="o{i}" opacity="0">{texte(0, 0, "boing", 30, "#1f6e45")}</g>' for i in range(4))
    poussiere = "".join(f'<circle id="n{i}" r="26" fill="#fff4d6" stroke="{T}" stroke-width="2.6" opacity="0"/>' for i in range(7))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960" width="1080" height="1920"><defs>{S.FILTRES}
<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9d8c4"/><stop offset=".55" stop-color="#dff0d3"/><stop offset="1" stop-color="#fbeed3"/></linearGradient>
<linearGradient id="bois" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#8a5631"/></linearGradient>
<radialGradient id="bulle-v"><stop offset=".55" stop-color="#8fe0a8" stop-opacity="0"/><stop offset=".92" stop-color="#8fe0a8" stop-opacity=".55"/><stop offset="1" stop-color="#e9fff0" stop-opacity=".9"/></radialGradient></defs>
<g id="camera">
<rect x="-60" y="-60" width="660" height="1080" fill="url(#ciel)"/>
<circle cx="270" cy="470" r="225" fill="#fffbe4" opacity=".7" filter="url(#aqua)"/>
<path d="M-60 560Q80 480 220 535T450 500T600 525V760H-60z" fill="#7dbb8d" opacity=".8" filter="url(#aqua)"/>
<path d="M-60 612Q120 562 300 602T600 586V760H-60z" fill="#4f9468" filter="url(#aqua)"/>
<g id="zeph">{z}</g><circle id="garde" cx="0" cy="0" r="104" fill="url(#bulle-v)" opacity="0"/>
<g id="flam">{f}</g><g id="arc">{arc}</g>
<rect x="-60" y="672" width="660" height="480" fill="url(#bois)" filter="url(#aqua)"/>{S.trait("M-60 674Q270 666 600 674", 4)}
<g opacity=".25">{S.trait("M-20 800Q180 792 420 802M330 856Q430 850 580 858M-30 912Q80 904 180 914", 2.4)}{S.trait(S.spirale(90, 892, 13, 1.5), 2)}</g>
<g id="cz">{carte_z}</g>{fleches}{boings}{poussiere}
{bulle("b1", 165, 440, 200, ["Je te choisis.", "Bannie !"])}
{bulle("b2", 385, 440, 385, ["Raté."])}
{bulle("b3", 165, 440, 200, ["Et là ? Et là ?", "ET LÀ ?!"])}
{bulle("b4", 385, 440, 318, ["Hors d'atteinte.", "Tu ne peux pas me choisir."])}
{bulle("b5", 385, 440, 325, ["Bon, moi je file", "gagner du Lore."])}
{bulle("b6", 165, 440, 200, ["Tu es épuisée ?"])}
{bulle("b7", 165, 440, 240, ["ALORS JE", "TE DÉFIE !"], 42, True)}
{bulle("b8", 385, 440, 340, ["Ah. Ça,", "tu as le droit…"])}
</g>
<g id="bandeau">{texte(270, 128, TITRE, 34, "#1f6e45")}{S.signature(270, 170, 25, "#1f6e45", sur_clair=True)}</g>
<g id="titre"><rect x="-10" y="-10" width="560" height="980" fill="#123f2a"/><rect x="-10" y="-10" width="560" height="980" filter="url(#grain)" opacity=".5"/>
<g id="titre-t">{texte(270, 400, "Hors", 92, "#ffe9a8")}{texte(270, 492, "d'atteinte", 92, "#ffe9a8")}{texte(270, 562, "Un épisode des esprits d'encre", 25, "#fffaf0")}{S.signature(270, 850, 40, "#ffe9a8")}</g></g>
<g id="conseil" opacity="0"><rect x="-10" y="-10" width="560" height="980" fill="#123f2a" opacity=".93"/>
<g id="vraie"><image href="{vraie_carte()}" x="-165" y="-230" width="330" height="460"/></g>
<rect x="34" y="640" width="472" height="192" rx="26" fill="#fffaf0" stroke="{T}" stroke-width="4" filter="url(#tremble)"/>
{texte(270, 692, "Hors d'atteinte", 34, "#1f6e45")}{texte(270, 742, "On ne peut pas le choisir,", 31)}{texte(270, 792, "sauf pour le défier.", 36, "#8a2b17")}</g>
<g id="marque" opacity="0">{S.signature(270, 886, 40, "#ffe9a8")}{texte(270, 922, "Site de fan, non affilié à Disney ni à Ravensburger", 17, "#fffaf0", graisse=400)}</g>
</svg>'''
    js = OUTILS_JS + r'''
const DEFI=19.7, FIN=22.0, TIRS=[[3.9,0],[7.0,1],[7.45,2],[7.9,3]];
window.rendu=t=>{
  const im=Math.round(t*12);
  document.querySelector('#tremble feTurbulence').setAttribute('seed',4+Math.floor(im/2)%3);
  const sec=entre(t,DEFI,DEFI+.35)?[9,-8][im%2]:0;
  tr('camera',`translate(${sec} ${sec*.6})`);
  op('titre',K(t,[[1.6,1],[1.95,0]])); tr('titre-t',`translate(0 ${K(t,[[0,24],[.4,0]])})`);
  op('bandeau',t<FIN?1:0);
  // Flammèche : tire, recule à chaque tir, puis pose l'arc et charge
  let recul=0; for(const [a] of TIRS) recul+=K(t,[[a,0],[a+.08,-12],[a+.3,0]]);
  const charge=K(t,[[19.15,0],[19.35,-26],[DEFI,150],[20.4,150],[20.9,20]]), cri=entre(t,18.0,19.3), fs=1+.025*Math.sin(t*5);
  const bond=t>=19.35&&t<DEFI?-50*Math.sin((t-19.35)/(DEFI-19.35)*Math.PI):0;
  tr('flam',`translate(${140+recul+charge} ${655+bond}) rotate(${K(t,[[19.1,0],[19.35,-10],[DEFI,14],[20.0,0]])}) scale(${1.7/fs} ${1.7*fs}) translate(0 -55)`);
  visage('f',choix(t,[[0,'fier'],[2.2,'malin'],[4.6,'surpris'],[6.6,'colere'],[8.6,'triste'],[16.0,'surpris'],[16.6,'malin'],[18.0,'chante'],[19.3,'colere'],[20.2,'fier']]));
  pose('f',cri||t>=20.4?'haut':'bas');
  // l'arc, bandé avant chaque tir, posé sur la table à 17,6 s
  const chute=K(t,[[17.4,0],[17.8,1]],x=>x*x), prochain=TIRS.find(x=>t<x[0]), dep=[2.3,6.7,7.15,7.6];
  let bande=0; TIRS.forEach(([a,i])=>{ if(entre(t,dep[i],a)) bande=K(t,[[dep[i],0],[a-.1,1]]); });
  tr('arc',`translate(${222+recul-60*chute} ${590+270*chute}) rotate(${-88*chute}) scale(1.05)`);
  $('corde').setAttribute('d',`M0 -58L${-40*bande} 0L0 58`);
  // les flèches : tendue sur la corde, vol, rebond sur la garde, retour planté dans la table devant Flammèche
  TIRS.forEach(([a,i])=>{
    const sol=[[95,722],[165,706],[205,736],[128,748]][i], imp=[292,560+i*14], r=a+.17;
    let x,y,g;
    if(t<a){ x=222+44-40*bande; y=590; g=0; }
    else if(t<r){ const c=(t-a)/.17; x=266+(imp[0]-266)*c; y=590+(imp[1]-590)*c; g=0; }
    else { const c=Math.min(1,(t-r)/.55); x=imp[0]+(sol[0]-imp[0])*c; y=imp[1]+(sol[1]-imp[1])*c-170*Math.sin(c*Math.PI)*(1-.3*c); g=c<1?-c*900:0; if(c===1) g=98+[-7,4,9,-3][i]; }
    op('a'+i,t>=dep[i]&&t<FIN?1:0); tr('a'+i,`translate(${x} ${y}) rotate(${g})`);
    op('o'+i,entre(t,r,r+.5)?1:0); tr('o'+i,`translate(${300+i*22} ${505-i*26-30*(t-r)}) rotate(${[-8,6,-4,9][i]}) scale(${K(t,[[r,.4],[r+.12,1.2],[r+.25,1]])})`);
  });
  // Zéphyrine : tranquille, puis à l'aventure, puis rattrapée
  let eclat=0; for(const [a] of TIRS) eclat=Math.max(eclat,K(t,[[a+.1,0],[a+.17,1],[a+.7,0]]));
  const zs=1+.02*Math.sin(t*3.4), saut=entre(t,13.1,14.6)?-Math.abs(Math.sin((t-13.1)*Math.PI/.75))*34:0, tape=K(t,[[DEFI,0],[DEFI+.12,26],[20.5,0]]);
  tr('zeph',`translate(${400+tape} ${655+saut}) rotate(${K(t,[[DEFI,0],[DEFI+.12,16],[20.6,0]])}) scale(${1.7/zs} ${1.7*zs}) translate(0 -55)`);
  tr('garde',`translate(400 566) scale(${1+.09*eclat})`); op('garde',Math.max(eclat,entre(t,9.3,11.9)?.75:0));
  visage('z',choix(t,[[0,'clin'],[2.4,'dort'],[4.2,'malin'],[6.7,'dort'],[9.2,'clin'],[12.2,'fier'],[16.0,'doux'],[18.0,'surpris']]));
  pose('z',entre(t,13.1,14.6)||t>=18.1&&t<20.3?'haut':'bas');
  tr('cz',`translate(400 ${742+K(t,[[14.6,0],[14.7,-16],[14.85,0]])}) rotate(${K(t,[[14.6,0],[14.78,100],[14.9,90]])}) scale(1.05)`);
  for(let i=0;i<7;i++){ const c=(t-DEFI)/.75, a=i*51*DEG; op('n'+i,c>=0&&c<1?1-c:0); tr('n'+i,`translate(${345+Math.cos(a)*(30+95*c)} ${590+Math.sin(a)*(24+70*c)}) scale(${.6+1.1*Math.max(0,c)})`); }
  pop('b1',t,2.3,3.8); pop('b2',t,5.0,6.4); pop('b3',t,6.7,8.5); pop('b4',t,9.2,11.9); pop('b5',t,12.2,14.4); pop('b6',t,16.1,17.6); pop('b7',t,18.0,19.3); pop('b8',t,20.3,21.8);
  op('conseil',t>=FIN?K(t,[[FIN,0],[FIN+.25,1]]):0);
  tr('vraie',`translate(270 ${K(t,[[FIN,480],[FIN+.4,362],[FIN+.55,370]])}) rotate(${K(t,[[FIN,-9],[FIN+.5,-2]])+1.2*Math.sin(t*1.6)})`);
  op('marque',K(t,[[23.6,0],[24.0,1]]));
};
rendu(0);'''
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}'
            f'body{{margin:0;background:#000}}svg{{display:block}}text{{font-family:Manjari,sans-serif}}</style>{svg}<script>{js}</script>')


def bande_son(p):
    for i, m in enumerate((60, 64, 67, 72)):
        p.pizz(.15 + i * .16, m, .26)
    # pas de chat en majeur (motif original), muet pendant les tirs et avant le défi
    basse, chant = (48, 55, 45, 52, 41, 48, 43, 50), (72, None, 76, None, 74, 72, None, 69, 72, None, 77, 76, 74, None, 71, None)
    t, i = 2.0, 0
    while t < 18.0:
        if not (3.7 < t < 5.0 or 6.7 < t < 9.1 or 14.6 < t < 16.0):
            if i % 2 == 0: p.pizz(t, basse[i // 2 % 8], .2)
            if chant[i % 16]: p.pizz(t, chant[i % 16], .1)
        t += .25; i += 1
    for b, v in ((2.3, 420), (5.0, 640), (6.7, 420), (9.2, 640), (12.2, 640), (16.1, 420), (20.3, 640)):
        p.plop(b, .3, v)
    for k, a in enumerate((3.9, 7.0, 7.45, 7.9)):                       # corde, rebond, flèche plantée
        p.pizz(a, 40, .4); p.souffle(a, .15, .8, .3)
        for j, m in enumerate((50, 57, 62, 66)): p.pizz(a + .17 + j * .05, m + 2 * k, .24)
        p.choc(a + .72, .3)
    for k in range(2): p.plop(13.1 + k * .75, .25, 700)
    p.souffle(14.6, .15, .6, .3); p.plop(14.75, .25, 380)               # sa carte s'épuise
    p.choc(17.8, .4)                                                    # l'arc posé
    for k, h in enumerate((62, 62, 67, 71)): p.voix(18.0 + k * .2, .19 if k < 3 else .55, h, .5)
    p.souffle(19.35, .35, 1.0, .3); p.choc(19.7, .95); p.souffle(19.7, .5, .7, .4)
    p.souffle(22.0, .3, .8, .3); p.plop(22.4, .3, 500)
    for k, m in enumerate((60, 64, 67, 72, 76)): p.pizz(22.8 + k * .13, m, .24)
    for m in (60, 67, 72, 76): p.pizz(23.7, m, .15)
