#!/usr/bin/env python3
"""Short « Ton objet n'a pas à sécher » (1080 × 1920, deux voix) : l'erreur fréquente, ce qu'elle coûte, le bon geste.

    python3 video_erreur_objet.py --dry-run    # durée, rien n'est écrit
    python3 video_erreur_objet.py --planche    # une image par temps fort, pour contrôler
    python3 video_erreur_objet.py --son        # son seul, sur le film déjà monté
    python3 video_erreur_objet.py              # prive/videos/<ID>.mp4 et ses sous-titres (hors Git)
Voix, mixage et montage : video_puzzle_playlist.py. Règle : règles complètes 5.5.4 (un objet sert le tour où il est joué).
Situation inventée, cartes légales en Core : Minnie (1 encre) et l'Invocateur d'encre mystérieux (2 encres, +1 Lore si deux cartes jouées ce tour-ci).
"""
import json
import da_video as DA, strips as S, video_longue as L, video_puzzle_playlist as V
from video import Piste
from da_video import CREME, GRIS, NUIT, OR
from video_longue import case_lore, t_
from video_intro import cordes, harpe
from video_main_cachee import OUTILS_JS

J, N = V.J, V.N
V.__doc__, V.ID = __doc__, "erreur-objet-sechage"
V.VOIX = V.SORTIE / f"{V.ID}-voix"
CARTES = ("Minnie Mouse - Curious Adventurer", "Enigmatic Inkcaster", "Hidden Trap")
V.TEMPS = [
    (N, "Tu attends un tour pour utiliser ton objet ? Tu viens de perdre la partie !", ("", ""), .15),
    (J, "Tu es à dix-neuf, avec trois encres. Ton adversaire gagne au prochain tour.", ("Tu as 3 encres.", "Il gagne au prochain tour."), .3),
    (J, "Tu joues Minnie, puis cet objet. Deux cartes jouées : il rapporte un Lore.", ("2 cartes jouées ce tour-ci :", "l'objet rapporte 1 Lore."), .4),
    (N, "L'erreur : attendre qu'il sèche. Tu restes à dix-neuf. Il manque un point.", ("Tu restes à 19.", "Il manque un point."), .7),
    (J, "Minnie doit sécher, c'est un personnage. L'objet, non !", ("Minnie doit sécher.", "L'objet, non !"), .3),
    (J, "Tu l'épuises tout de suite. Un Lore de plus : vingt, gagné !", ("19 + 1 = 20", "Gagné !"), .9),
    (N, "Une exception : certains objets arrivent épuisés. C'est écrit sur la carte.", ("L'exception, écrite sur la carte :", "« entre en jeu épuisé »"), .4),
    (N, "Retiens : seuls les personnages doivent sécher !", ("", ""), .7),
]


def reperes(temps):
    """Instants partagés par l'image et le son."""
    p = lambda k, x: round(temps[k][0] + (temps[k][1] - temps[k][0]) * x, 3)
    return {"minnie": p(2, .08), "objet": p(2, .3), "badge": p(2, .78), "attend": p(3, .1), "perdu": p(3, .52), "retour": round(temps[4][0] - .15, 3),
            "libre": p(4, .72), "epuise": p(5, .05), "vingt": round(p(5, .05) + .85, 3), "piege": round(temps[6][0] - .1, 3), "couche": p(6, .45), "lecon": round(temps[7][0] - .35, 3)}


def page(temps, coupe, total):
    m = lambda x, y, s, n, c=CREME, plus="": t_(x, y, s, n, c, "middle", plus)
    lc, hc = 330, 461
    sablier = f'<circle r="86" fill="{NUIT}" stroke="{OR}" stroke-width="6"/><g id="sable%d"><path d="M-34 -48H34M-34 48H34M-26 -48C-26 -14 -6 -10 -6 0C-6 10 -26 14 -26 48M26 -48C26 -14 6 -10 6 0C6 10 26 14 26 48" fill="none" stroke="{CREME}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><path d="M-15 -24H15L0 -4ZM-20 44C-16 24 16 24 20 44Z" fill="{OR}"/></g>'
    cartes = "".join(f'<g id="c{k}" opacity="0"><rect id="halo{k}" x="{-lc / 2 - 11}" y="{-hc / 2 - 11}" width="{lc + 22}" height="{hc + 22}" rx="26" fill="none" stroke="#8fe0a8" stroke-width="10" opacity="0"/><image href="{V.visuel(n, k)}" x="{-lc / 2}" y="{-hc / 2}" width="{lc}" height="{hc}"/>'
                     f'<g id="voile{k}" opacity="0"><rect x="{-lc / 2}" y="{-hc / 2}" width="{lc}" height="{hc}" rx="16" fill="{NUIT}" opacity=".62"/>{sablier % k}</g></g>' for k, n in enumerate(CARTES))
    encre = lambda k: DA.ENCRE["rubis" if k < 10 else "emeraude"]
    jauge = "".join(case_lore(92 + k * 47.2, 452, .42, f'id="j{k}" fill="{encre(k)}"') for k in range(20)) + case_lore(92 + 19 * 47.2, 452, .42, f'id="vide" fill="none" stroke="{OR}" stroke-width="7"')
    gouttes = "".join(f'<g id="e{k}" transform="translate({552 + k * 74} 1132)"><rect x="-27" y="-35" width="54" height="70" rx="10" fill="{DA.ENCRE["emeraude"]}" stroke="{CREME}" stroke-width="4"/></g>' for k in range(3))
    legendes = "".join(f'<g id="l{k}" opacity="0">{m(540, 1280, a, 66)}{m(540, 1358, b, 66, OR)}</g>' for k, (_, _, (a, b), _) in enumerate(V.TEMPS) if a)
    gestes = "".join(f'<g id="r{k}" opacity="0"><rect x="70" y="{1412 + k * 116}" width="850" height="100" rx="26" fill="{fond}"/>{t_(112, 1482 + k * 116, texte, 58)}<path d="{trait}" fill="none" stroke="{c}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g>'
                     for k, (texte, fond, c, trait) in enumerate((("Attendre un tour", DA.FAUX, "#ff8f7a", "M842 1444l36 36m0 -36l-36 36"), ("L'utiliser tout de suite", DA.JUSTE, "#8fe0a8", "M836 1580l16 18l32 -38"))))
    eclats = "".join(f'<path id="g{k}" d="{DA.ASTRE}" fill="{OR if k % 2 else CREME}" opacity="0"/>' for k in range(18))
    corps = f'''{DA.ciel(1080, 1920)}{DA.scintillement(1080, 1150)}
<g id="table"><rect width="1080" height="1920" fill="{NUIT}" opacity=".8"/><rect y="1192" width="1080" height="728" fill="{NUIT}" opacity=".85"/><rect x="24" y="492" width="1032" height="700" rx="36" fill="{DA.PANNEAU}" opacity=".72"/>
{t_(72, 205, "Toi", 56, GRIS)}<g id="score"><text id="moi" x="66" y="385" font-size="210" fill="{OR}" letter-spacing="-8">19</text></g>
{t_(1008, 205, "Ton adversaire", 56, GRIS, "end")}<g id="face"><text id="lui" x="1008" y="385" font-size="210" fill="{CREME}" text-anchor="end" letter-spacing="-8">18</text></g>{jauge}
<g id="t0">{m(300, 562, "Personnage", 52, GRIS)}</g><g id="t1">{m(780, 562, "Objet", 52, GRIS)}</g><g id="t2">{m(540, 562, "Objet", 52, GRIS)}</g>
<g id="encres">{t_(500, 1150, "Tes encres", 52, GRIS, "end")}{gouttes}</g>{cartes}
<g id="badge" opacity="0"><circle r="62" fill="{OR}" stroke="{NUIT}" stroke-width="8"/>{m(0, 25, "+1", 70, NUIT)}</g>{eclats}{legendes}{gestes}</g>
<g id="accroche">{DA.logo(154, 215, 150)}{t_(252, 240, "L'erreur", 76, CREME)}<g id="gros">{t_(56, 590, "19–18", 350, OR, "start", 'letter-spacing="-18"')}</g>{t_(80, 710, "Ton objet vient d'arriver.", 76)}
<g id="h0">{L.poupee("a", "abysse")}</g>{m(540, 1460, "Tu attends", 112)}{m(540, 1580, "un tour ?", 112, OR)}</g>
<g id="lecon">{t_(80, 230, "Retiens", 64, GRIS)}{t_(76, 370, "Seuls", 120)}{t_(76, 510, "les personnages", 116, OR)}{t_(76, 640, "doivent sécher.", 120)}
<g id="h1">{L.poupee("b", "abysse")}</g>{m(540, 1450, "Les règles, en clair, sur", 76)}{m(540, 1590, "19lore.fr", 140, OR)}</g>'''
    js = OUTILS_JS + f"const T={json.dumps(temps)}, G={json.dumps(reperes(temps))}, COUPE={coupe};" + r'''
const d=k=>T[k][0], f=k=>T[k][1], montre=(i,v)=>{ $(i).style.display=v?'':'none'; }, glisse=(t,a,b)=>K(t,[[a,0],[b,1]]);
const joue=(q,h,p,g)=>{ const n=g*8+(p==='haut'?4:0)+['fier','malin','surpris','doux'].indexOf(h); for(let k=0;k<24;k++) montre(`${q}-${k}`,k===n); };
const saut=(t,a)=>K(t,[[a,.6],[a+.25,1.05],[a+.37,1]]), bond=(t,a)=>K(t,[[a-.05,1],[a+.1,1.18],[a+.3,1]]), Y=830;
window.rendu=t=>{
  const g=Math.floor(Math.round(t*12)/3)%3, q=1+.02*Math.sin(t*3.6), saute=-Math.abs(Math.sin(t*5.2))*18; __SC__
  const tf=K(t,[[G.lecon,1090],[G.lecon+.35,0]]), accroche=t<COUPE-.01, fin=t>=G.lecon;
  montre('accroche',accroche); montre('table',!accroche); montre('lecon',fin); tr('lecon',`translate(${tf} 0)`); tr('table',`translate(${tf-1090} 0)`);
  tr('gros',`translate(56 590) scale(${K(t,[[0,.9],[.18,1.05],[.32,1]])}) translate(-56 -590)`);
  if(accroche){ const s=t>f(0)*.55; tr('h0',`translate(540 ${1080+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('a',s?'surpris':'malin',s?'haut':'bas',g); }
  if(fin){ const s=t>(d(7)+f(7))/2; tr('h1',`translate(540 ${1060+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('b',s?'fier':'malin',s?'haut':'bas',g); }
  // scores : l'adversaire gagne si on attend, puis on revient au même tour
  const gagne=t>=G.vingt, perdu=t>=G.perdu&&t<G.retour;
  $('moi').textContent=gagne?20:19; tr('score',`translate(66 385) scale(${bond(t,G.vingt)}) translate(-66 -385)`);
  $('lui').textContent=perdu?20:18; $('lui').setAttribute('fill',perdu?'#ff8f7a':'__C__'); tr('face',`translate(1008 385) scale(${t<G.retour?bond(t,G.perdu):1}) translate(-1008 -385)`);
  for(let k=0;k<20;k++) op('j'+k,k<19||gagne?1:0); op('vide',gagne?0:.55+.45*Math.cos(t*(perdu?9:5)));
  // Minnie, l'objet : sabliers sur les deux tant qu'on se trompe, puis sur Minnie seule
  const seul=t>=G.piege, v=glisse(t,G.epuise,G.epuise+.3), voile0=glisse(t,G.attend,G.attend+.25), voile1=voile0*(1-glisse(t,G.libre,G.libre+.25));
  [[0,300,G.minnie],[1,780,G.objet]].forEach(([k,x,a])=>{ const ici=t>=a&&!seul; op('c'+k,ici?1:0); op('t'+k,ici?1:0); tr('c'+k,`translate(${x} ${Y}) rotate(${k?90*v:0}) scale(${saut(t,a)*(k?1-.1*v:1)})`); });
  op('voile0',voile0); op('voile1',voile1); op('halo0',0); op('halo1',glisse(t,G.libre,G.libre+.25));
  [0,1].forEach(k=>tr('sable'+k,`rotate(${K(t%2,[[0,0],[1.5,0],[2,180]])})`));
  // encres : une pour Minnie, deux pour l'objet
  op('encres',t<G.piege?1:0); [G.minnie,G.objet,G.objet].forEach((a,k)=>{ const w=glisse(t,a,a+.2); op('e'+k,1-.65*w); tr('e'+k,`translate(${552+k*(74+18*glisse(t,G.minnie,G.minnie+.2))} 1132) rotate(${90*w})`); });
  // le Lore de l'objet : promis, perdu si on attend, puis gagné
  const u=glisse(t,G.epuise+.35,G.vingt), vu=(t>=G.badge&&t<G.attend)||(t>=G.libre&&t<G.vingt);
  op('badge',vu?1:0); tr('badge',`translate(${948+(190-948)*u} ${618+(310-618)*u}) scale(${saut(t,t<G.attend?G.badge:G.libre)*(1-.3*u)})`);
  // l'exception : un objet qui entre en jeu épuisé
  const w=glisse(t,G.couche,G.couche+.3); op('c2',seul?1:0); op('t2',seul?1:0); op('voile2',0); op('halo2',0); tr('c2',`translate(540 ${Y+30}) rotate(${90*w}) scale(${1.18*saut(t,G.piege)*(1-.08*w)})`);
  document.querySelectorAll('[id^=l]').forEach(e=>{ const k=+e.id.slice(1); if(Number.isInteger(k)) e.setAttribute('opacity',t>=d(k)&&t<d(k+1)-.1?1:0); });
  [G.attend,G.epuise].forEach((a,k)=>{ const z=glisse(t,a,a+.3); op('r'+k,seul?0:z*(k===0&&t>=G.retour?.45:1)); tr('r'+k,`translate(${-80*(1-z)} 0)`); });
  for(let k=0;k<18;k++){ const z=(t-G.vingt)/1.1, a=k/18*2*Math.PI; op('g'+k,z>0&&z<1?1-z*z:0); tr('g'+k,`translate(${190+Math.cos(a)*340*z} ${310+Math.sin(a)*250*z+120*z*z}) rotate(${90*z}) scale(${2.6-1.4*z})`); }
};
rendu(0);'''.replace("__SC__", DA.SCINTILLE).replace("__C__", CREME)
    police = (V.ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:{NUIT}}}svg{{display:block}}'
            f'text{{font-family:Manjari,sans-serif;font-weight:700}}#accroche text,#lecon text{{paint-order:stroke;stroke:{NUIT};stroke-width:16px;stroke-linejoin:round}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{S.FILTRES}</defs>{corps}</svg><script>{js}</script>')


def instants(temps):
    g = reperes(temps)
    return [.5, temps[1][1], g["objet"] + .5, g["badge"] + .6, g["attend"] + .6, temps[3][1], g["retour"] + .8, g["libre"] + .5, g["epuise"] + .6, g["vingt"] + .4, g["couche"] + .8, temps[7][1]]


def effets(temps, coupe, total):
    p, g = Piste(total), reperes(temps)
    for k, m in enumerate((43, 50, 55, 59)): harpe(p, .02 + k * .09, m, .12)
    cordes(p, 0, 1.6, 43, .05, .8)
    p.plop(g["minnie"]); p.plop(g["objet"], .3, 560)
    for k, m in enumerate((67, 71)): harpe(p, g["badge"] + k * .07, m, .14)
    p.souffle(g["attend"], .3, .6, .25)
    for k, m in enumerate((63, 60)): p.pizz(g["perdu"] + k * .14, m, .22)
    p.souffle(g["libre"], .3, .6, .3)
    for k, m in enumerate((67, 71, 74)): harpe(p, g["libre"] + .1 + k * .07, m, .15)
    p.souffle(g["epuise"], .3, .8, .3); p.choc(g["epuise"] + .28, .3)
    for k, m in enumerate((60, 64, 67, 72, 76, 79, 84)): p.pizz(g["vingt"] + k * .07, m, .26)
    p.plop(g["piege"]); p.souffle(g["couche"], .3, .7, .3); p.choc(g["couche"] + .28, .25)
    p.souffle(g["lecon"], .35, .6)
    return p


V.page, V.instants, V.effets = page, instants, effets


if __name__ == "__main__":
    V.main()
