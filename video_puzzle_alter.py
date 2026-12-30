#!/usr/bin/env python3
"""Short « le puzzle » (1080 × 1920, deux voix de synthèse) : gagner ce tour avec Alter. Modèle des prochains Shorts (identité : da_video.py).

    python3 video_puzzle_alter.py --dry-run    # durée, rien n'est écrit
    python3 video_puzzle_alter.py --planche    # une image par temps fort, pour contrôler
    python3 video_puzzle_alter.py              # prive/videos/<ID>.mp4 et ses sous-titres (hors Git)
Voix, gardiens et photographie : video_longue.py. Situation inventée, calculée sur le texte des cartes (docs/cartes.json) :
Stitch, Snowboardeur insouciant (2 Lore) et Stitch, Rock star (coût 6, Alter 4, 3 Lore), toutes deux légales en Core.
Les cartes sont montrées entières, pour illustrer la règle ; images lues chez Ravensburger et gardées dans prive/visuels/ (hors Git).
"""
import argparse, base64, json, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import da_video as DA, podcast, strips as S, video_longue as L
from video import F, IPS, Piste
from da_video import CREME, GRIS, NUIT, OR
from video_longue import case_lore, t_
from video_intro import cordes, harpe
from video_main_cachee import OUTILS_JS

ICI = Path(__file__).resolve().parent
ID, J, P = "puzzle-alter-stitch", "Jessica", "Pierre"
SORTIE = ICI / "prive" / "videos"
CARTES = ("Stitch - Carefree Snowboarder", "Stitch - Rock Star")
# (voix, texte lu, légende à l'écran, silence après)
TEMPS = [
    (P, "Ton adversaire gagne au prochain tour. Et toi, tu es à dix-sept.", ("", ""), .25),
    (J, "Tu as Stitch en jeu, la rock star en main, et quatre encres. Comment gagner maintenant ?", ("Stitch est prêt, tu as 4 encres.", "Gagne ce tour !"), .3),
    (P, "Réponse A : Stitch part à l'aventure.", ("", ""), .15),
    (P, "Réponse B : l'aventure d'abord, puis Alter.", ("", ""), .15),
    (P, "Réponse C : Alter d'abord, puis l'aventure.", ("", ""), .25),
    (J, "Mets sur pause !", ("A, B ou C ?", ""), 3.1),
    (J, "La A : Stitch rapporte deux. Dix-neuf. Il manque un point.", ("17 + 2 = 19", "Il manque un point."), .5),
    (P, "La B : Stitch est déjà épuisé, alors la rock star arrive épuisée. Encore dix-neuf.", ("Stitch est épuisé :", "la rock star aussi."), .5),
    (J, "La C : Stitch était prêt, donc la rock star est prête aussi. Elle part tout de suite. Dix-sept plus trois, vingt !", ("Stitch est prêt :", "la rock star aussi !"), .7),
    (P, "Retiens l'ordre : Alter, puis l'aventure.", ("", ""), .3),
    (J, "D'autres puzzles t'attendent sur le site dix-neuf Lore.", ("", ""), 1.0),
]
REPONSES = ("L'aventure", "L'aventure, puis Alter", "Alter, puis l'aventure")
L.VOIX = SORTIE / f"{ID}-voix"
L.V = sys.modules[__name__]
SCENES = [("", {}, [(q, t, 0) for q, t, _, _ in TEMPS])]   # forme attendue par video_longue.parler()
L.QUI = {"hote": "vigie"}   # la Vigie et sa loupe mènent l'enquête ; ses encres, Ambre et Saphir, sont celles de l'exemple


def resserrer():
    """Ramène à 0,35 s les blancs plus longs laissés par les voix : un Short reste sous la minute."""
    for q, texte, _, _ in TEMPS:
        f = L.fichier(q, texte)
        serre = f.with_suffix(".serre.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", "silenceremove=stop_periods=-1:stop_duration=0.35:stop_silence=0.35:stop_threshold=-42dB", "-c:a", "pcm_s16le", str(serre)], check=True)
        serre.replace(f)


def minutage():
    t, sortie = .1, []
    for q, texte, _, silence in TEMPS:
        f = L.fichier(q, texte)
        d = podcast.duree(f) if f.exists() else len(texte.split()) / 2.75
        sortie.append((round(t, 3), round(t + d, 3)))
        t += d + silence
    return sortie, round(t * IPS) / IPS


def visuel(nom, k):
    cache = ICI / "prive" / "visuels" / f"{ID}-{k}.img"
    if not cache.exists():
        base = json.loads((ICI / "docs" / "cartes.json").read_text(encoding="utf-8"))
        c = next(c for c in base["cartes"] if c["en"] == nom)
        cache.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(base["images"] + c["imp"][0]["img"], headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            cache.write_bytes(r.read())
    b = cache.read_bytes()
    genre = "png" if b[:4] == b"\x89PNG" else "webp" if b[8:12] == b"WEBP" else "jpeg" if b[:2] == b"\xff\xd8" else None
    if not genre: raise SystemExit(f"{cache} n'est pas une image")
    return f"data:image/{genre};base64,{base64.b64encode(b).decode()}"


def page(temps, total):
    m = lambda x, y, s, n, c=CREME, plus="": t_(x, y, s, n, c, "middle", plus)
    encre = lambda k, n: DA.ENCRE["ambre" if k < n / 2 else "saphir"]
    lcarte, hcarte = 372, 519
    cartes = "".join(f'<g id="c{k}" opacity="0"><image href="{visuel(n, k)}" x="{-lcarte / 2}" y="{-hcarte / 2}" width="{lcarte}" height="{hcarte}"/></g>' for k, n in enumerate(CARTES))
    jauge = "".join(case_lore(92 + k * 47.2, 452, .42, f'id="j{k}" fill="{encre(k, 20)}"') for k in range(20)) + case_lore(92 + 19 * 47.2, 452, .42, f'id="vide" fill="none" stroke="{OR}" stroke-width="7"')
    encres = "".join(case_lore(690 + k * 62, 1130, .42, f'id="e{k}" fill="{encre(k, 4)}" stroke="{CREME}" stroke-width="5"') for k in range(4))
    legendes = "".join(f'<g id="l{k}" opacity="0">{m(540, 1236 if b else 1270, a, 66)}{m(540, 1310, b, 66, OR)}</g>' for k, (_, _, (a, b), _) in enumerate(TEMPS) if a)
    reponses = "".join(f'<g id="r{k}" opacity="0"><rect id="f{k}" x="70" y="{1346 + k * 104}" width="850" height="90" rx="24" fill="{DA.PANNEAU}" stroke="{OR}" stroke-opacity=".35" stroke-width="2"/><rect x="82" y="{1356 + k * 104}" width="70" height="70" rx="18" fill="{OR}"/>'
                       f'{m(117, 1411 + k * 104, "ABC"[k], 58, NUIT)}{t_(180, 1410 + k * 104, r, 56)}'
                       f'<path id="x{k}" d="M842 {1373 + k * 104}l36 36m0 -36l-36 36" stroke="#ff8f7a" stroke-width="12" stroke-linecap="round" opacity="0"/>'
                       f'<path id="v{k}" d="M836 {1392 + k * 104}l16 18l32 -38" fill="none" stroke="#8fe0a8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity="0"/></g>' for k, r in enumerate(REPONSES))
    eclats = "".join(f'<path id="g{k}" d="{DA.ASTRE}" fill="{OR if k % 2 else CREME}" opacity="0"/>' for k in range(18))
    corps = f'''{DA.ciel(1080, 1920)}{DA.scintillement(1080, 1150)}
<g id="table"><rect id="voile" width="1080" height="1920" fill="{NUIT}" opacity=".8"/><rect y="1192" width="1080" height="728" fill="{NUIT}" opacity=".85"/><rect x="24" y="492" width="1032" height="700" rx="36" fill="{DA.PANNEAU}" opacity=".72"/>
{t_(72, 205, "Toi", 56, GRIS)}<g id="score"><text id="moi" x="66" y="385" font-size="210" fill="{OR}" letter-spacing="-8">17</text></g>
{t_(1008, 205, "Ton adversaire", 56, GRIS, "end")}{t_(1008, 385, "18", 210, CREME, "end", 'letter-spacing="-8"')}{jauge}
<g id="etiquettes">{m(280, 545, "En jeu depuis un tour", 46, GRIS)}{m(800, 545, "En main", 46, GRIS)}</g>
<g id="encre"><g>{encres}</g>{t_(925, 1149, "4", 54, CREME)}</g>{cartes}{eclats}
<g id="plus" opacity="0"><circle r="82" fill="{OR}" stroke="{NUIT}" stroke-width="8"/><text id="plus-t" y="32" font-size="92" fill="{NUIT}" text-anchor="middle"></text></g>
{legendes}{reponses}
<g id="rebours" opacity="0"><circle r="150" fill="{OR}" stroke="{NUIT}" stroke-width="12"/><text id="rebours-t" y="76" font-size="220" fill="{NUIT}" text-anchor="middle"></text></g></g>
<g id="accroche">{DA.logo(154, 215, 150)}{t_(252, 240, "Le puzzle", 76, CREME)}<g id="gros">{t_(56, 590, "17–18", 350, OR, "start", 'letter-spacing="-18"')}</g>{t_(80, 710, "Il gagne au prochain tour.", 76)}
<g id="h0">{L.poupee("a", "vigie")}</g>{m(540, 1460, "Tu peux gagner", 112)}{m(540, 1580, "maintenant.", 112, OR)}</g>
<g id="fin">{t_(80, 230, "Retiens l'ordre", 64, GRIS)}{t_(72, 420, "1. Alter", 178, OR)}{t_(72, 610, "2. L'aventure", 146, OR)}
<g id="h1">{L.poupee("b", "vigie")}</g><g id="appel" opacity="0">{m(540, 1420, "D'autres puzzles sur", 80)}{DA.logo(200, 1530, 170)}{t_(310, 1580, "19lore.fr", 140, OR)}</g>
{m(540, 1668, DA.MENTION, 34, GRIS)}</g>'''
    js = OUTILS_JS + f"const T={json.dumps(temps)}, TOTAL={total};" + r'''
const d=k=>T[k][0], f=k=>T[k][1], montre=(i,v)=>{ $(i).style.display=v?'':'none'; };
const glisse=(t,a,b)=>K(t,[[a,0],[b,1]]);
// instants : départ à l'aventure (la carte se couche) et Alter (la carte en main recouvre l'autre) dans chaque réponse
const A={av:d(6)+.75}, B={av:d(7)+.25, al:d(7)+1.9}, C={al:d(8)+.35, av:d(8)+(f(8)-d(8))*.60}, vingt=C.av+1.15, dixneuf=A.av+.9;
const joue=(q,h,p,g)=>{ const n=g*8+(p==='haut'?4:0)+['fier','malin','surpris','doux'].indexOf(h); for(let k=0;k<24;k++) montre(`${q}-${k}`,k===n); };
window.rendu=t=>{
  const g=Math.floor(Math.round(t*12)/3)%3, q=1+.02*Math.sin(t*3.6), saute=-Math.abs(Math.sin(t*5.2))*18;
  const ta=K(t,[[d(1)-.25,0],[d(1)+.1,-1090]]), tf=K(t,[[d(9)-.35,1090],[d(9),0]]); __SC__
  montre('accroche',t<d(1)+.1); montre('fin',t>=d(9)-.35);
  tr('accroche',`translate(${ta} 0)`); tr('fin',`translate(${tf} 0)`); tr('table',`translate(${ta+tf} 0)`);
  const z=K(t,[[0,.9],[.18,1.05],[.32,1]]); tr('gros',`translate(56 590) scale(${z}) translate(-56 -590)`);
  // la Vigie bondit, retombe, et change d'humeur avec la voix
  if(t<d(1)+.1){ tr('h0',`translate(540 ${1080+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('a',t<1.6?'surpris':'malin',t<1.6?'haut':'bas',g); }
  if(t>=d(9)-.35){ tr('h1',`translate(540 ${1000+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('b',t<d(10)?'malin':'fier',t<d(10)?'bas':'haut',g); op('appel',K(t,[[d(10)-.1,0],[d(10)+.25,1]])); }
  // réponse en cours : 0 = énoncé, puis A, B, C
  const r=t>=d(8)-.1?3:t>=d(7)-.1?2:t>=d(6)-.1?1:0, R=[null,A,B,C][r], av=R?.av??1e9, al=R?.al??1e9;
  const gain=r===3?3:2, pris=t>=av+.75?gain:0;
  $('moi').textContent=17+pris; const s=K(t,[[av+.7,1],[av+.85,1.18],[av+1.05,1]]); tr('score',`translate(66 385) scale(${s}) translate(-66 -385)`);
  for(let k=0;k<20;k++) op('j'+k,k<17?1:k<17+pris?1:k<19?.2:0); op('vide',pris===3?0:pris===2?.55+.45*Math.cos(t*9):1);
  // les cartes
  const pop0=K(t,[[d(1)+.05,.6],[d(1)+.3,1.05],[d(1)+.42,1]]), t1=d(1)+(f(1)-d(1))*.52, pop1=K(t,[[t1,.6],[t1+.25,1.05],[t1+.37,1]]);
  const couche=glisse(t,av,av+.3), pose=glisse(t,al,al+.45), arc=-90*Math.sin(pose*Math.PI);
  op('c0',t>=d(1)?1:0); tr('c0',`translate(280 828) rotate(${90*couche}) scale(${pop0})`);
  const rot=r===2?90*pose:r===3?90*couche:0, x=800-520*pose, y=828+arc;
  op('c1',t>=t1?1:0); tr('c1',`translate(${x} ${y}) rotate(${rot}) scale(${pop1*(1+.08*Math.sin(pose*Math.PI))})`);
  op('encre',t>=d(1)+.9?1:0); const paye=pose>0?4:0; for(let k=0;k<4;k++) op('e'+k,k<paye?.18:1); $('encre').lastElementChild.textContent=4-paye;
  // gain de Lore qui monte vers le score
  const m=glisse(t,av+.25,av+.75); op('plus',t>=av+.2&&t<av+.8?1:0); $('plus-t').textContent='+'+gain; tr('plus',`translate(${280-90*m} ${828-502*m}) scale(${1-.35*m})`);
  // légendes et réponses
  document.querySelectorAll('[id^=l]').forEach(e=>{ const k=+e.id.slice(1); if(!Number.isInteger(k)) return; const fin=k===5?d(6)-.1:(d(k+1)??TOTAL)-.1; e.setAttribute('opacity',t>=d(k)&&t<fin?1:0); });
  [2,3,4].forEach((k,i)=>{ const v=glisse(t,d(k)-.05,d(k)+.25), vu=r===i+1, passe=r>i+1; op('r'+i,v*(r&&!vu?.4:1)); tr('r'+i,`translate(${-80*(1-v)} 0)`);
    $('f'+i).setAttribute('fill',vu?(i===2?'__J__':'__F__'):'__P__'); op('x'+i,i<2&&(passe||(vu&&t>=R.av+.9&&t>=(R.al??0)))?1:0); op('v'+i,i===2&&vu&&t>=vingt-.3?1:0); });
  // compte à rebours
  const c0=f(5)+.05, c=Math.floor(t-c0), ici=t>=c0&&c<3; op('rebours',ici?1:0); if(ici){ $('rebours-t').textContent=3-c; const w=t-c0-c; tr('rebours',`translate(540 828) scale(${K(w,[[0,.6],[.12,1.1],[.22,1],[.85,1],[1,.8]])})`); }
  for(let k=0;k<18;k++){ const w=(t-(C.av+.75))/1.1, a=k/18*2*Math.PI; op('g'+k,w>0&&w<1?1-w*w:0); tr('g'+k,`translate(${190+Math.cos(a)*340*w} ${310+Math.sin(a)*250*w+120*w*w}) rotate(${90*w}) scale(${2.6-1.4*w})`); }
};
window.REPERES={A,B,C,vingt,dixneuf};
rendu(0);'''.replace("__SC__", DA.SCINTILLE).replace("__J__", DA.JUSTE).replace("__F__", DA.FAUX).replace("__P__", DA.PANNEAU)
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:{NUIT}}}svg{{display:block}}'
            f'text{{font-family:Manjari,sans-serif;font-weight:700}}#accroche text,#fin text{{paint-order:stroke;stroke:{NUIT};stroke-width:16px;stroke-linejoin:round}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{S.FILTRES}</defs>{corps}</svg><script>{js}</script>')


def son(temps, total, d):
    """Mêmes repères que dans la page : cartes couchées, Alter, gains de Lore, compte à rebours."""
    p, deb, fin = Piste(total), [a for a, _ in temps], [b for _, b in temps]
    av = (deb[6] + .75, deb[7] + .25, deb[8] + (fin[8] - deb[8]) * .60)
    for k, m in enumerate((43, 50, 55, 59)): harpe(p, .02 + k * .09, m, .12)   # monte : trois notes descendantes rappelaient une clé USB débranchée
    cordes(p, 0, 1.6, 43, .05, .8)
    p.souffle(deb[1] - .25, .35, .6)
    p.plop(deb[1] + .1); p.plop(deb[1] + (fin[1] - deb[1]) * .52, .3, 560)
    for k in (2, 3, 4): p.plop(deb[k], .25, 380 + 90 * k)
    for k in range(3): p.pizz(fin[5] + .05 + k, 60, .3); p.pizz(fin[5] + .55 + k, 67, .12)
    for a in av: p.souffle(a, .3, .8, .3); p.choc(a + .28, .3)
    for a in av[:2]:
        for k, m in enumerate((64, 63, 60)): p.pizz(a + .8 + k * .14, m, .22)
    for a in (deb[7] + 1.9, deb[8] + .35): p.souffle(a, .45, .8, .25); p.choc(a + .43, .4)
    for k, m in enumerate((60, 64, 67, 72, 76, 79, 84)): p.pizz(av[2] + .72 + k * .07, m, .26)
    p.souffle(deb[9] - .35, .35, .6)
    for k, m in enumerate((60, 64, 67, 72)): p.pizz(deb[10] + k * .1, m, .2)
    p.ecrire(d / "notes.wav")
    entrees, filtre = ["-i", d / "notes.wav"], "[0]volume=0.34[n];"
    for k, ((a, _), (q, texte, _, _)) in enumerate(zip(temps, TEMPS), 1):
        entrees += ["-i", L.fichier(q, texte)]
        filtre += f"[{k}]aresample={F},adelay={int(a * 1000)}[v{k}];"
    n = len(TEMPS)
    filtre += "".join(f"[v{k}]" for k in range(1, n + 1)) + f"amix=inputs={n}:normalize=0,{podcast.MIXAGE.rsplit(',loudnorm', 1)[0]}[v];[v][n]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,apad"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *entrees, "-filter_complex", filtre, "-t", str(total), "-ar", "48000", "-ac", "2", d / "son.wav"], check=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true"); a.add_argument("--planche", action="store_true")
    o = a.parse_args()
    if o.dry_run:
        return print(f"prive/videos/{ID}.mp4 : {minutage()[1]:.1f} s, {len(TEMPS)} répliques")
    L.parler(); resserrer()
    temps, total = minutage()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        L.dessiner(d)
        DA.peindre_ciel(d, 1080, 1920, 1300, (820, 2.3), False)
        (d / "page.html").write_text(page(temps, total), encoding="utf-8")
        if o.planche:
            f = [x for _, x in temps]; deb = [x for x, _ in temps]
            instants = [.5, f[1] - .1, f[4], f[5] + 1.4, f[6], deb[7] + 1.4, f[7], deb[8] + 1.4, f[8] + .2, f[9], total - .3, deb[8] + .6]
            L.photographier(d, instants, (1080, 1920))
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", d / "i/%05d.jpg", "-vf", "scale=400:-1,tile=6x2", "-frames:v", "1", SORTIE / f"{ID}-planche.jpg"], check=True)
            return print(f"ok : planche ({total:.1f} s)")
        with ThreadPoolExecutor(2) as ex:
            for x in [ex.submit(son, temps, total, d), ex.submit(L.photographier, d, [i / IPS for i in range(round(total * IPS))], (1080, 1920))]: x.result()
        film = SORTIE / f"{ID}.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(IPS), "-i", d / "i/%05d.jpg", "-i", d / "son.wav", "-r", "24", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", film], check=True)
    (SORTIE / f"{ID}.srt").write_text("".join(f"{k}\n{L.horloge(x, True)} --> {L.horloge(y, True)}\n{texte}\n\n" for k, ((x, y), (_, texte, _, _)) in enumerate(zip(temps, TEMPS), 1)), encoding="utf-8")
    print(f"ok : {film.name}, {total:.1f} s, {film.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
