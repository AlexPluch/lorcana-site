"""Dessin animé vertical « La main cachée » (1080 × 1920) : page SVG pilotée par rendu(t), une image par 1/12 s.

Chargé par video.py. Personnages de strips.py, aucun visuel Disney, aucune personne réelle évoquée.
"""
import strips as S

ID = "la-main-cachee"
SUITE = ""   # HTML ajouté sous la vidéo dans strips.html
DUREE = 26.0
PUBLIEE = "2026-12-22T21:01:30+01:00"   # mise en ligne, pour les données lues par Google
ATTENTE = 10.4   # seconde de l'image affichée avant la lecture
TITRE = "La main cachée"
TEXTE = ["Zéphyrine joue une carte : « Montre ta main ! Une chanson dedans ? Tu la défausses. »",
         "Mirage montre ses cartes : « Une chanson ? Moi ? Aucune ! » Derrière la carte à la fiole, quelque chose fredonne.",
         "Zéphyrine : « C'est quoi, ce bruit ? » Mirage tousse pour le couvrir : « Je suis enrhumée ! »",
         "Zéphyrine écarte la fiole. La carte chanson était cachée derrière : « Coucou ! » Mirage : « Elle est timide… » La chanson part à la défausse en chantant.",
         "Le bon réflexe : demande à voir la main posée sur la table, carte par carte."]
T = S.T
OUTILS_JS = r'''
const $=i=>document.getElementById(i), DEG=Math.PI/180;
const doux=x=>x*x*(3-2*x);
function K(t,pts,f=doux){ if(t<=pts[0][0])return pts[0][1]; for(let i=1;i<pts.length;i++) if(t<=pts[i][0]){const [a,u]=pts[i-1],[b,v]=pts[i];return u+(v-u)*f((t-a)/(b-a));} return pts.at(-1)[1]; }
const op=(i,v)=>$(i).setAttribute('opacity',v), tr=(i,s)=>$(i).setAttribute('transform',s);
const entre=(t,a,b)=>t>=a&&t<b;
// apparition élastique : 0 → 1,15 → 1, puis disparition rapide
function pop(i,t,a,b){ const v=entre(t,a,b+.17); op(i,v?1:0); if(v) tr(i,`scale(${t<b?K(t,[[a,.2],[a+.17,1.15],[a+.33,1]]):K(t,[[b,1],[b+.17,.1]])})`); }
function visage(p,h){ document.querySelectorAll(`[class^="v-${p}-"]`).forEach(g=>g.setAttribute('opacity',g.getAttribute('class')===`v-${p}-${h}`?1:0)); }
function pose(p,q){ for(const x of ['bas','haut']) $(`${p}-${x}`).setAttribute('visibility',x===q?'visible':'hidden'); }
const choix=(t,l)=>l.filter(x=>t>=x[0]).at(-1)[1];
'''   # communs aux épisodes : interpolation, apparition des bulles, visages, poses


def texte(x, y, t, taille, couleur=T, ancre="middle", graisse=700):
    return f'<text x="{x}" y="{y}" text-anchor="{ancre}" font-size="{taille}" font-weight="{graisse}" fill="{couleur}">{S.e(t)}</text>'


def bulle(ident, x, y, cx, lignes, taille=27, criee=False, dessous=False):
    """Bulle dont la pointe est en (x, y) ; la boîte est centrée sur cx, au-dessus. Elle grandit depuis la pointe."""
    l = max(len(s) for s in lignes) * taille * .56 + 40
    h = len(lignes) * taille * 1.12 + 24
    dx, haut = cx - x, -h - 34
    fond = "#ffe9a8" if criee else "#fffaf0"
    if dessous:
        haut = 34
    bord, dedans = (haut + 4, haut + 1) if dessous else (haut + h - 4, haut + h - 6)
    t = "".join(texte(dx, haut + 14 + taille * (.86 + 1.12 * i), s, taille) for i, s in enumerate(lignes))
    return (f'<g transform="translate({x} {y})"><g id="{ident}" opacity="0"><path d="M{dx * .5 - 13} {bord}L0 0L{dx * .5 + 13} {bord}z" fill="{fond}" stroke="{T}" stroke-width="3"/>'
            f'<rect x="{dx - l / 2}" y="{haut}" width="{l}" height="{h}" rx="20" fill="{fond}" stroke="{T}" stroke-width="3.2" filter="url(#tremble)"/>'
            f'<path d="M{dx * .5 - 11} {dedans}h22v5h-22z" fill="{fond}"/>{t}</g></g>')


SYMBOLES = {
    "epee": ("#e8b9a4", "M0 -20L5 -14V8H-5V-14zM-12 8H12V13H-12zM-3 13H3V23H-3z"),
    "tour": ("#b9d3ea", "M-14 22V-10H-18V-20H-10V-15H-4V-20H4V-15H10V-20H18V-10H14V22zM-4 22V8a4 4 0 0 1 8 0V22z"),
    "fiole": ("#cfe6b8", "M-5 -20H5V-6L15 14Q17 22 9 22H-9Q-17 22 -15 14L-5 -6z"),
    "etoile": ("#f3dc9a", "M0 -21L6 -6L21 0L6 6L0 21L-6 6L-21 0L-6 -6z"),
    "oeil": ("#bfe5c4", "M-22 0Q0 -22 22 0Q0 22 -22 0zM0 -8a8 8 0 1 0 .1 0z"),
}


def carte(symbole, cout):
    """Carte générique 62 × 88 centrée en (0, 0)."""
    fond, d = SYMBOLES[symbole]
    return (f'<rect x="-31" y="-44" width="62" height="88" rx="7" fill="#fffaf0"/><rect x="-25" y="-38" width="50" height="50" rx="4" fill="{fond}" filter="url(#aqua)"/>'
            f'<path d="{d}" transform="translate(0 -12) scale(.86)" fill="#fffaf0" fill-rule="evenodd" stroke="{T}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M-20 22H20M-20 30H12" stroke="{T}" stroke-width="2" opacity=".45"/>' + S.trait("M-31 -37q0 -7 7 -7h48q7 0 7 7v74q0 7 -7 7h-48q-7 0 -7 -7z", 3)
            + f'<circle cx="-23" cy="-36" r="10" fill="#f1cf7a" stroke="{T}" stroke-width="2.2"/>' + texte(-23, -30.5, str(cout), 15))


def chanson(p):
    """La carte chanson : une carte dorée avec un visage. p : préfixe des identifiants de ses bouches et de son bras."""
    oeil = "".join(f'<ellipse cx="{x}" cy="-10" rx="5.5" ry="7" fill="#fffaf0" stroke="{T}" stroke-width="1.8"/><circle cx="{x + 1}" cy="-9" r="3.2" fill="{T}"/><circle cx="{x + 2}" cy="-11" r="1.2" fill="#fff"/>' for x in (-10, 10))
    ferme = "".join(S.trait(f"M{x - 6} -9q6 -7 12 0", 2.6) for x in (-10, 10))
    return (f'<g id="{p}bras" opacity="0">{S.trait("M29 -4q16 -6 18 -24", 6)}<path d="M29 -4q16 -6 18 -24" fill="none" stroke="#ffd36b" stroke-width="3" stroke-linecap="round"/><circle cx="47" cy="-30" r="6.5" fill="#ffe9a8" stroke="{T}" stroke-width="2.4"/></g>'
            f'<rect x="-31" y="-44" width="62" height="88" rx="7" fill="#ffd36b"/><rect x="-31" y="-44" width="62" height="88" rx="7" filter="url(#grain)" opacity=".4"/>'
            + S.trait("M-31 -37q0 -7 7 -7h48q7 0 7 7v74q0 7 -7 7h-48q-7 0 -7 -7z", 3.2)
            + f'<path d="M-6 -24v-13l12 -3v13" fill="none" stroke="{T}" stroke-width="2.4"/><ellipse cx="-9" cy="-24" rx="3.6" ry="2.8" fill="{T}"/><ellipse cx="3" cy="-27" rx="3.6" ry="2.8" fill="{T}"/>'
            + f'<g id="{p}ouverts">{oeil}</g><g id="{p}fermes" opacity="0">{ferme}</g>'
            + f'<g id="{p}chante" opacity="0"><ellipse cx="0" cy="11" rx="8" ry="10" fill="{T}"/><ellipse cx="0" cy="16" rx="5" ry="3.6" fill="#ff8aa8"/></g>'
            + f'<g id="{p}sourit"><path d="M-10 6q10 15 20 0z" fill="{T}"/></g>'
            + f'<ellipse cx="-20" cy="4" rx="5" ry="3" fill="#ff7f8f" opacity=".5"/><ellipse cx="20" cy="4" rx="5" ry="3" fill="#ff7f8f" opacity=".5"/>' + texte(0, 36, "Chanson", 12.5))


def note(i):
    c = ("#b86e16", "#5a2c91", "#1f6e45")[i % 3]
    return (f'<g id="n{i}" opacity="0"><path d="M-4 8v-26l16 -5v25" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<ellipse cx="-9" cy="8" rx="7" ry="5.4" fill="{c}"/><ellipse cx="7" cy="3" rx="7" ry="5.4" fill="{c}"/></g>')


def personnage(qui, p, humeurs, poses):
    """Toutes les poses superposées (une seule visible) ; chaque visage a l'identifiant <p>-<pose>-<humeur>."""
    o = []
    for pose, bras in poses.items():
        corps = S.esprit(qui, f"{p}{pose}", [(f"v-{p}-{h}", h) for h in humeurs], bras)
        o.append(f'<g id="{p}-{pose}">{corps}</g>')
    return "".join(o)


def page(police):
    z = personnage("zephyrine", "z", ["clin", "malin", "surpris", "colere", "fier", "doux"], {"bas": (False, False), "haut": (False, True)})
    m = personnage("mirage", "m", ["malin", "doux", "surpris", "chante", "triste", "clin"], {"bas": (False, False), "haut": (True, True)})
    main = "".join(f'<g id="c{i}">{carte(s, n)}</g>' for i, (s, n) in enumerate((("epee", 2), ("tour", 4), ("fiole", 3), ("etoile", 6))) if i != 2)
    rangee = "".join(f'<g id="r{i}" opacity="0">{carte(s, n) if s else chanson("rs")}</g>' for i, (s, n) in enumerate((("epee", 2), ("fiole", 3), ("tour", 4), (None, 5), ("etoile", 6))))
    gouttes = "".join(f'<path id="s{i}" opacity="0" d="M0 -11Q8 2 0 7Q-8 2 0 -11z" fill="#8fd0f5" stroke="{T}" stroke-width="2.2"/>' for i in range(3))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960" width="1080" height="1920"><defs>{S.FILTRES}
<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfc3ea"/><stop offset=".55" stop-color="#f6dfc4"/><stop offset="1" stop-color="#fbeed3"/></linearGradient>
<linearGradient id="bois" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#8a5631"/></linearGradient></defs>
<g id="camera">
<rect x="-60" y="-60" width="660" height="1080" fill="url(#ciel)"/>
<circle cx="270" cy="470" r="225" fill="#fff4d6" opacity=".75" filter="url(#aqua)"/>
<path d="M-60 560Q80 470 220 530T450 505T600 520V760H-60z" fill="#a9c39a" opacity=".85" filter="url(#aqua)"/>
<path d="M-60 610Q120 560 300 600T600 585V760H-60z" fill="#7fa67c" filter="url(#aqua)"/>
<g fill="#fffaf0" opacity=".85"><path id="nu1" d="M0 0q-22 -2 -20 -20q3 -16 22 -13q8 -22 32 -17q20 -13 36 4q24 -4 26 18q18 3 13 20q-3 9 -18 8z" filter="url(#aqua)"/><path id="nu2" d="M0 0q-22 -2 -20 -20q3 -16 22 -13q8 -22 32 -17q20 -13 36 4q24 -4 26 18q18 3 13 20q-3 9 -18 8z" filter="url(#aqua)"/></g>
<g id="zeph">{z}</g><g id="mir">{m}{gouttes}</g>
<rect x="-60" y="672" width="660" height="360" fill="url(#bois)" filter="url(#aqua)"/>{S.trait("M-60 674Q270 666 600 674", 4)}
<g opacity=".25">{S.trait("M-20 742Q180 734 420 744M120 838Q330 830 580 840M-30 912Q200 904 380 914", 2.4)}{S.trait(S.spirale(470, 792, 13, 1.5), 2)}</g>
<g id="jouee" opacity="0">{carte("oeil", 4)}</g>
<g id="eventail">{main}<g id="cs">{chanson("e")}</g><g id="c2">{carte("fiole", 3)}</g></g>
{rangee}
{"".join(note(i) for i in range(14))}
<g id="kof1" opacity="0">{texte(0, 0, "KOF !", 40, "#5a2c91")}</g><g id="kof2" opacity="0">{texte(0, 0, "KOF KOF !", 50, "#5a2c91")}</g>
{bulle("b1", 170, 440, 200, ["Montre ta main !"])}
{bulle("b2", 170, 440, 215, ["Une chanson dedans ?", "Tu la défausses."])}
{bulle("b3", 385, 440, 330, ["Une chanson ? Moi ?", "Aucune !"])}
{bulle("b4", 170, 440, 200, ["C'est quoi, ce bruit ?"])}
{bulle("b5", 385, 440, 340, ["Je suis enrhumée !"])}
{bulle("b6", 170, 440, 190, ["Pousse-toi, la fiole."])}
{bulle("b8", 385, 440, 340, ["Elle est timide…"])}
</g>
<g id="coucou" opacity="0">{bulle("b7", 0, 0, -20, ["Coucou !"], 36, True, True)}</g>
<g id="bandeau">{texte(270, 128, "La main cachée", 34, "#5a2c91")}{S.signature(270, 170, 25, "#5a2c91", sur_clair=True)}</g>
<g id="titre"><rect x="-10" y="-10" width="560" height="980" fill="#2b1a45"/><rect x="-10" y="-10" width="560" height="980" filter="url(#grain)" opacity=".5"/>
<g id="titre-t">{texte(270, 400, "La main", 86, "#ffe9a8")}{texte(270, 490, "cachée", 86, "#ffe9a8")}{texte(270, 560, "Un épisode des esprits d'encre", 25, "#fffaf0")}{S.signature(270, 850, 40, "#ffe9a8")}</g></g>
<g id="conseil" opacity="0"><rect x="34" y="112" width="472" height="232" rx="26" fill="#fffaf0" stroke="{T}" stroke-width="4" filter="url(#tremble)"/>
{texte(270, 168, "Le bon réflexe", 30, "#1f6e45")}{texte(270, 222, "Demande à voir la main", 34)}{texte(270, 264, "posée sur la table,", 34)}{texte(270, 306, "carte par carte.", 34)}</g>
<g id="marque" opacity="0">{S.signature(270, 394, 40, "#3b2416", sur_clair=True)}</g>
</svg>'''
    js = OUTILS_JS + r'''
const CHANT=9.0, FIN_CHANT=15.75, TEMPS=.45;
window.rendu=t=>{
  const im=Math.round(t*12);
  document.querySelector('#tremble feTurbulence').setAttribute('seed',4+Math.floor(im/2)%3);          // le trait « bout » comme un dessin à la main
  // caméra : zoom sur la main pendant la fouille, secousse à la grande toux
  const z=K(t,[[14.95,1],[15.5,1.62],[18.3,1.62],[18.9,1]]), sec=(entre(t,13.1,14.1)?[5,-6,4,-3][im%4]:0)+(entre(t,3.0,3.25)?[4,-4][im%2]:0);
  const cx=K(t,[[14.95,270],[15.5,325],[18.3,325],[18.9,270]]), cy=K(t,[[14.95,480],[15.5,632],[18.3,632],[18.9,480]]);
  tr('camera',`translate(${270+sec} ${480+sec*.6}) scale(${z}) translate(${-cx} ${-cy})`);
  // titre
  op('titre',K(t,[[1.6,1],[1.95,0]])); tr('titre-t',`translate(0 ${K(t,[[0,24],[.4,0]])})`);
  // Zéphyrine
  const zs=1+.025*Math.sin(t*5), zsaut=K(t,[[2.6,0],[2.8,-34],[3.0,0]])+K(t,[[15.3,0],[15.5,0]])+K(t,[[20.6,0],[20.8,-26],[21.0,0]]);
  const zp=K(t,[[9.6,0],[10.1,7],[12.6,7],[13.0,12],[14.2,16],[18.6,4],[19,0]]);
  tr('zeph',`translate(${150+K(t,[[14.2,0],[14.8,38],[18.4,38],[18.9,0]])} ${655+zsaut}) rotate(${zp}) scale(${1.75/zs} ${1.75*zs}) translate(0 -55)`);
  visage('z',choix(t,[[0,'malin'],[4.9,'clin'],[5.9,'malin'],[9.7,'surpris'],[11.9,'colere'],[15.6,'surpris'],[18.9,'colere'],[20.6,'fier'],[22,'doux']]));
  pose('z',entre(t,2.5,4.7)||entre(t,14.2,18.6)||t>=21?'haut':'bas');
  // Mirage
  const toux=[[11.0,1],[11.4,1],[13.1,1.6],[13.45,1.6],[13.8,1.6]].reduce((s,[a,f])=>s+(entre(t,a,a+.3)?f*Math.sin((t-a)/.3*Math.PI):0),0), ms=1+.025*Math.sin(t*4.6+1)-.1*toux;
  const mx=392+K(t,[[14.3,0],[14.9,14],[18.4,14],[18.9,0]]);
  tr('mir',`translate(${mx} 655) rotate(${toux*7}) scale(${1.75/ms} ${1.75*ms}) translate(0 -55)`);
  const tousse=toux>.15; visage('m',tousse?'chante':choix(t,[[0,'malin'],[3.0,'surpris'],[5.8,'doux'],[9.3,'malin'],[10.1,'surpris'],[11.8,'doux'],[12.6,'surpris'],[15.5,'triste'],[19.0,'doux'],[20.2,'triste'],[22.2,'doux']]));
  pose('m',entre(t,3.0,3.6)?'haut':'bas');
  for(let i=0;i<3;i++){ const c=((t*1.1+i/3)%1), v=entre(t,10.1,20.6); op('s'+i,v?1-c:0); tr('s'+i,`translate(${[-44,46,36][i]} ${-30+c*42}) scale(${.7+.2*i})`); }
  // la carte jouée claque sur la table
  op('jouee',entre(t,2.7,20.6)?K(t,[[20.3,1],[20.6,0]]):0);
  tr('jouee',`translate(${K(t,[[2.7,190],[3.0,120]])} ${K(t,[[2.7,560],[3.0,782]],x=>x*x)}) rotate(${K(t,[[2.7,-60],[3.0,-7]])}) scale(${K(t,[[2.7,1.6],[3.0,1.25]])})`);
  // l'éventail de Mirage : caché, puis montré
  const mont=K(t,[[5.7,430],[6.1,-8],[6.3,0]]), tremb=entre(t,CHANT,FIN_CHANT)?K(t,[[9,0],[12,1],[13,3.2],[15,2]])*(im%2?1:-1):0;
  const range=K(t,[[20.5,0],[20.9,430]]);
  tr('eventail',`translate(${mx+tremb} ${748+mont+range+toux*6})`);
  const ouv=K(t,[[6.1,.25],[6.5,1.1],[6.7,1]]);
  [[-30,0],[-10,1],[10,2],[30,3]].forEach(([a,i])=>{ let s=`rotate(${a*ouv}) translate(0 -78)`;
    if(i===2){ // la fiole se fait soulever
      s=`translate(${K(t,[[15.1,0],[15.7,-122],[18.3,-122],[18.8,-176]])} ${K(t,[[15.1,0],[15.7,-112],[18.3,-112],[18.8,94]])}) rotate(${K(t,[[15.1,10*ouv],[15.7,12],[18.3,12],[18.8,-10]])}) translate(0 -78)`; }
    tr('c'+i,s); });
  const vue=t>=15.4, batt=Math.floor((t-CHANT)/TEMPS), dans=((t-CHANT)/TEMPS)%1;
  const saute=entre(t,18.9,20.3), qs=K(t,[[18.9,0],[19.0,0]]);
  let sx=K(t,[[15.4,0],[15.9,4]]), sy=K(t,[[8.8,0],[9.2,-9],[15.4,-9],[15.9,-16]]), sr=K(t,[[15.4,15*ouv],[15.9,4]]);
  if(t>=16.0&&t<18.6) sr+=6*Math.sin((t-16)*9);
  tr('cs',t<19.7?`translate(${sx} ${sy}) rotate(${sr}) translate(0 -78)`
     :`translate(${K(t,[[19.7,4],[20.4,-116]])} ${sy+K(t,[[19.7,0],[20.0,-120],[20.4,66]])}) rotate(${K(t,[[19.7,4],[20.4,-372]])}) translate(0 ${K(t,[[19.7,-78],[20.4,-40]])})`);
  if(t>=20.95) op('cs',0); else op('cs',1);
  const chante=(entre(t,CHANT,15.75)&&dans<.6)||(entre(t,19.7,20.7)&&im%3<2);
  op('echante',chante?1:0); op('esourit',chante?0:1); op('efermes',entre(t,CHANT,15.6)||entre(t,19.7,20.7)?1:0); op('eouverts',entre(t,CHANT,15.6)||entre(t,19.7,20.7)?0:1);
  op('ebras',entre(t,16.0,18.8)?1:0);
  // notes de musique : une par temps, de plus en plus grosses
  for(let i=0;i<14;i++){ const a=CHANT+i*TEMPS, u=(t-a)/1.5, v=u>=0&&u<1&&t<15.8; op('n'+i,v?K(u,[[0,0],[.12,1],[.75,1],[1,0]]):0);
    if(v){ const g=.55+i*.085, c=i%2?1:-1; tr('n'+i,`translate(${392+c*(66+u*(26+i*4))+10*Math.sin(u*7)} ${640-u*(130+i*9)}) rotate(${12*Math.sin(u*6+i)}) scale(${g})`); } }
  tr('nu1',`translate(${70+t*3} 262)`); tr('nu2',`translate(${395-t*2} 225) scale(.8)`);
  op('bandeau',t<14.9||entre(t,18.9,21)?1:0);
  // toux
  const k1=entre(t,11.0,11.75), k2=entre(t,13.1,14.15); op('kof1',k1?1:0); op('kof2',k2?1:0);
  tr('kof1',`translate(420 ${430-10*(im%2)}) rotate(-8) scale(${K(t,[[11,.4],[11.17,1.1],[11.3,1]])})`); tr('kof2',`translate(385 ${420-12*(im%2)}) rotate(7) scale(${K(t,[[13.1,.4],[13.27,1.15],[13.4,1]])})`);
  // bulles
  pop('b1',t,3.1,4.5); pop('b2',t,4.7,6.5); pop('b3',t,6.8,8.9); pop('b4',t,9.75,10.95); pop('b5',t,11.8,13.0); pop('b6',t,14.15,14.95); pop('b8',t,19.0,20.35);
  op('coucou',entre(t,16.1,18.4)?1:0); tr('coucou','translate(362 650)'); pop('b7',t,16.15,18.1);
  // conseil : les cartes se posent une à une
  for(let i=0;i<5;i++){ const a=21.3+i*.22, v=t>=a; op('r'+i,v?1:0); if(v) tr('r'+i,`translate(${82+i*94} ${K(t,[[a,640],[a+.2,770]],x=>x*x)}) rotate(${K(t,[[a,-25],[a+.2,[-3,2,-1,3,-2][i]]])}) scale(1.28)`); }
  op('conseil',t>=21.2?K(t,[[21.2,0],[21.45,1]]):0); tr('conseil',`translate(0 ${K(t,[[21.2,-40],[21.5,6],[21.65,0]])})`);
  op('marque',K(t,[[23.2,0],[23.6,1]]));
  op('rschante',t>=22.6&&Math.floor(t/.3)%2?1:0); op('rssourit',t>=22.6&&Math.floor(t/.3)%2?0:1); op('rsfermes',0);
};
rendu(0);'''
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}'
            f'body{{margin:0;background:#000}}svg{{display:block}}text{{font-family:Manjari,sans-serif}}</style>{svg}<script>{js}</script>')


def bande_son(p):
    # ouverture
    for i, m in enumerate((60, 64, 67, 72)):
        p.pizz(.15 + i * .16, m, .26)
    # petite musique de table (motif original), coupée net quand la chanson se met à chanter fort, puis à la révélation
    basse, chant = (48, 55, 45, 52, 53, 48, 50, 55), (64, None, 67, 64, None, 69, 67, None, 62, None, 65, 64, None, 60, 62, None)
    t, i = 2.0, 0
    while t < 9.0:
        if i % 2 == 0: p.pizz(t, basse[i // 2 % 8], .2)
        if chant[i % 16]: p.pizz(t, chant[i % 16], .11)
        t += .225; i += 1
    while t < 14.9:                                             # il ne reste qu'une basse discrète, de plus en plus pressée
        p.pizz(t, 43 + (i % 2), .15); t += .3 if t < 13 else .19; i += 1
    p.souffle(2.55, .45, .8); p.choc(2.98)                      # la carte claque sur la table
    for b, v in ((3.1, 420), (4.7, 430), (6.8, 560), (9.75, 420), (11.8, 560), (14.15, 380), (19.0, 540)):
        p.plop(b, .3, v)
    p.souffle(5.7, .4, .7); p.souffle(6.1, .3, .6, .3)          # la main se lève, s'ouvre en éventail
    # la chanson fredonne (mélodie originale), de plus en plus fort
    melodie = (72, 76, 79, 76, 74, 77, 81, 79, 76, 72, 74, 79, 84, 83, 84)
    for n, m in enumerate(melodie):
        p.voix(9.0 + n * .45, .33, m, .05 + .33 * (n / 14) ** 1.3)
    for k in (11.0, 11.4): p.toux(k, .5)
    for k in (13.1, 13.45, 13.8): p.toux(k, .8)
    p.souffle(15.1, .55, .9, .25)                               # la fiole se soulève ; puis silence
    p.plop(15.72, .22, 900)
    p.voix(16.15, .17, 79, .34, (420, 900, 2500)); p.voix(16.4, .42, 76, .34, (380, 800, 2500), -.12)      # « coucou »
    p.plop(16.12, .25, 620)
    for k, m in enumerate((55, 54, 53)): p.pizz(17.25 + k * .24, m, .24)                                      # malaise
    for n, m in enumerate((76, 79, 81, 84)): p.voix(19.7 + n * .24, .21, m, .3)                              # elle part à la défausse en chantant
    p.souffle(18.35, .4, .5); p.choc(18.8, .28); p.souffle(19.7, .7, .6); p.choc(20.42, .35); p.souffle(20.5, .4, .6)
    for k in range(5): p.souffle(21.3 + k * .22, .18, .5, .3); p.choc(21.5 + k * .22, .34)
    p.plop(21.2, .3, 500)
    for k, m in enumerate((60, 64, 67, 72, 76)): p.pizz(22.75 + k * .13, m, .24)
    for m in (60, 67, 72, 76): p.pizz(23.55, m, .15)
    p.voix(24.1, .2, 79, .2); p.voix(24.35, .6, 84, .22)
