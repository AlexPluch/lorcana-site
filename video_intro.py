#!/usr/bin/env python3
"""Signature de la chaîne, « Il manque un point » (1080 × 1920, 24 images/s) : l'intro et la fin qui se répondent. Maquette.

    python3 video_intro.py --dry-run     # ce qui serait fabriqué, rien n'est écrit
    python3 video_intro.py --planche     # images clés de l'intro et de la fin, pour contrôler
    python3 video_intro.py               # prive/videos/intro.mp4, fin.mp4 et intro-demo.mp4 (hors Git)
    python3 video_intro.py --variantes   # prive/videos/intro-son-*.mp4 : trois autres sons pour l'intro, suivie de la fin
    --encres ambre saphir                # les deux encres de la piste (toujours deux)
Intro : 19 cases se remplissent sur un geste de harpe qui s'arrête sur le si, la 20e reste vide et le do n'arrive pas.
Fin : la 20e case se remplit, le do arrive. La démo place les deux autour d'un extrait du Short « Alter ».
Sons synthétisés par video.Piste (aucun échantillon), identité : da_video.py.
"""
import argparse, math, random, re, shutil, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import da_video as DA, strips as S
from da_video import CREME, GRIS, NUIT, OR
from video import F, Piste, hz
from video_longue import case_lore, photographier, t_
from video_main_cachee import OUTILS_JS

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "prive" / "videos"
IPS, PAS = 24, 112                       # images par seconde ; écart entre deux cases
DUREES = {"intro": 1.5, "fin": 2.625}
PLEIN, LOGO = .58, .92                   # intro : 19e case remplie, puis arrivée du logo
POINT, BILAN = .6, 1.1                   # fin : 20e case remplie, puis logo et adresse
ALTER = SORTIE / "puzzle-alter-stitch.mp4"


def page(partie, encres):
    m = lambda y, s, n, c=CREME, plus="": t_(540, y, s, n, c, "middle", plus)
    cases = "".join(case_lore(k * PAS, 0, 1, f'fill="none" stroke="{CREME}" stroke-opacity=".3" stroke-width="5"')
                    + f'<g id="j{k}" opacity="0">{case_lore(0, 0, 1, f"""fill="{DA.ENCRE[encres[k >= 10]]}" stroke="{CREME}" stroke-width="5" """)}</g>' for k in range(19))
    vide = f'<g id="vide">{case_lore(0, 0, 1, f"""fill="{NUIT}" fill-opacity=".6" stroke="{OR}" stroke-width="8" """)}</g><g id="plein" opacity="0">{case_lore(0, 0, 1, f"""fill="{OR}" stroke="{CREME}" stroke-width="5" """)}</g>'
    eclats = "".join(f'<path id="g{k}" d="{DA.ASTRE}" fill="{OR if k % 2 else CREME}" opacity="0"/>' for k in range(18))
    corps = f'''{DA.ciel(1080, 1920)}{DA.scintillement(1080, 1500)}<rect width="1080" height="1920" fill="{NUIT}" opacity=".45"/><g transform="translate(0 90)">
<g id="piste">{cases}{vide}</g><g id="nombre"><text id="n" x="540" y="700" font-size="420" fill="{OR}" text-anchor="middle" letter-spacing="-14"></text></g>{eclats}
<g id="logo" opacity="0">{DA.logo(0, 0, 520)}</g>
<g id="nom" opacity="0">{m(1250, "19 Lore", 190, OR)}</g><g id="manque" opacity="0">{m(1390, "Il manque un point.", 92)}</g>
<g id="adresse" opacity="0">{m(1130, "19lore.fr", 190, OR)}{m(1420, DA.MENTION, 34, GRIS)}</g></g>'''
    js = OUTILS_JS + f"const PAS={PAS}, PLEIN={PLEIN}, LOGO={LOGO}, POINT={POINT}, BILAN={BILAN};" + r'''
const rebond=(t,a)=>K(t,[[a,.3],[a+.16,1.1],[a+.27,1]]);
function piste(cx,y,z){ tr('piste',`translate(${540-cx*PAS*z} ${y}) scale(${z})`); }
function cases(plein){ for(let k=0;k<19;k++){ const v=Math.max(0,Math.min(1,plein-k)); op('j'+k,v>0?1:0); tr('j'+k,`translate(${k*PAS} 0) scale(${v<1?.4+.6*v:1})`); } }
function nombre(n,s,o){ $('n').textContent=n; op('nombre',o); tr('nombre',`translate(540 560) scale(${s}) translate(-540 -560)`); }
function eclats(t,a,y){ for(let k=0;k<18;k++){ const w=(t-a)/.8, b=k/18*2*Math.PI; op('g'+k,w>0&&w<1?1-w*w:0); tr('g'+k,`translate(${540+Math.cos(b)*520*w} ${y+Math.sin(b)*520*w}) rotate(${90*w}) scale(${4.2-2.4*w})`); } }
const scenes={
 intro(t){
  const plein=19*Math.min(1,(t+1/24)/PLEIN), part=K(t,[[LOGO-.06,1],[LOGO+.1,0]]), bat=t<PLEIN?1:1+.09*Math.abs(Math.sin((t-PLEIN)*Math.PI/.17));
  cases(plein); piste(K(t,[[0,1],[PLEIN,19]],x=>x),1000,2.5); op('piste',part);
  tr('vide',`translate(${19*PAS} 0) scale(${bat*K(t,[[LOGO-.06,1],[LOGO+.1,2.4]])})`);
  nombre(Math.floor(plein+.001),K(t,[[PLEIN-.04,1],[PLEIN+.05,1.14],[PLEIN+.15,1]]),part);
  op('manque',t>=PLEIN?1:0); op('nom',K(t,[[LOGO+.04,0],[LOGO+.14,1]]));
  op('logo',t>=LOGO?1:0); tr('logo',`translate(540 800) scale(${rebond(t,LOGO)})`);
 },
 fin(t){
  const v=t>=POINT, z=K(t,[[BILAN-.25,2.5],[BILAN+.1,.43]]), cx=K(t,[[BILAN-.25,19],[BILAN+.1,9.5]]), y=K(t,[[BILAN-.25,1000],[BILAN+.1,1270]]);
  cases(19); piste(cx,y,z); op('plein',v?1:0); op('vide',v?0:1);
  tr('vide',`translate(${19*PAS} 0) scale(${1+.09*Math.abs(Math.sin(t*Math.PI/.3))})`); tr('plein',`translate(${19*PAS} 0) scale(${v?rebond(t,POINT):1})`);
  nombre(v?20:19,v?K(t,[[POINT,.8],[POINT+.1,1.3],[POINT+.22,1.1]]):1,K(t,[[BILAN-.2,1],[BILAN,0]])); eclats(t,POINT,1000);
  op('logo',t>=BILAN-.05?1:0); tr('logo',`translate(540 670) scale(${rebond(t,BILAN-.05)})`); op('adresse',K(t,[[BILAN+.05,0],[BILAN+.25,1]]));
 }};
window.rendu=t=>{ __SC__ scenes["__P__"](t); };
rendu(0);'''.replace("__SC__", DA.SCINTILLE).replace("__P__", partie)
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:{NUIT}}}svg{{display:block}}'
            f'text{{font-family:Manjari,sans-serif;font-weight:700;paint-order:stroke;stroke:{NUIT};stroke-width:14px;stroke-linejoin:round}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{S.FILTRES}</defs>{corps}</svg><script>{js}</script>')


def cloche(p, t, midi, vol, tenue=3.2):
    """Note qui résonne ; plus tenue est grand, plus elle s'éteint vite."""
    f = hz(midi)
    p.poser(t, 2, lambda x, i: math.exp(-tenue * x) * min(1, x * 300) * (math.sin(2 * math.pi * f * x) + .4 * math.sin(4 * math.pi * f * x) * math.exp(-4 * x) + .18 * math.sin(6.01 * math.pi * f * x) * math.exp(-8 * x)), vol)


def harpe(p, t, midi, vol):
    """Corde pincée : harmoniques justes, et plus elles sont aiguës, plus elles s'éteignent vite. Doigt feutré, rien d'une cloche."""
    f, r = hz(midi), random.Random(midi)
    h = [(k, math.sin(k * math.pi * .36) / k ** 1.25, 2.4 + 2.6 * (k - 1)) for k in range(1, 9) if k * f < 9000]
    p.poser(t, 1.5, lambda x, i: min(1, x * 350) * sum(a * math.exp(-d * x) * math.sin(2 * math.pi * f * k * x) for k, a, d in h) + (.05 * r.uniform(-1, 1) * math.exp(-160 * x) if x < .04 else 0), vol)


def cordes(p, t, duree, midi, vol, montee):
    """Trois violons légèrement désaccordés, son filtré, qui enflent pendant « montee » secondes."""
    fs = [hz(midi) * d for d in (.9965, 1, 1.0038)]
    h = [(k, 1 / k ** 1.7) for k in range(1, 7)]
    p.poser(t, duree, lambda x, i: min(1, x / montee) ** 1.6 * min(1, (duree - x) * 7) * sum(a * math.sin(2 * math.pi * f * k * x + k * j) for j, f in enumerate(fs) for k, a in h) / 4, vol)


def poussiere(p, t, duree, vol, graine=3):
    """Poussière de fée : grains très brefs et très doux, tirés dans l'accord, jamais une mélodie."""
    r = random.Random(graine)
    for k in range(int(duree * 38)):
        f = hz(r.choice((91, 93, 95, 98, 100, 103))) * r.uniform(.997, 1.003)
        p.poser(t + r.uniform(0, duree), .16, lambda x, i, f=f: math.sin(math.pi * min(1, x / .16)) ** 2 * math.sin(2 * math.pi * f * x), vol * r.uniform(.3, 1))


# Tous finissent sur l'accord de sol avec le si en haut : il appelle le do, que seule la fin joue.
def son_harpe(p):
    gamme = (55, 57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83)
    for k, n in enumerate(gamme): harpe(p, PLEIN * (k / (len(gamme) - 1)) ** .9, n, .2 + .012 * k)
    for n in (55, 62, 67, 71): cordes(p, .1, 1.4, n, .13, .7)
    for k, n in enumerate((67, 71, 74, 83)): harpe(p, LOGO + k * .035, n, .22)


def son_choeur(p):
    for n, v in ((43, .2), (55, .16), (62, .13), (65, .1)): cordes(p, 0, 1.5, n, v, .85)
    for n, v in ((67, .13), (71, .15), (74, .1), (83, .06)): p.voix(.12, 1.36, n, v, (730, 1090, 2440))
    for k, n in enumerate((55, 62, 67, 71, 74, 79, 83)): harpe(p, .3 + k * .05, n, .15)
    poussiere(p, LOGO - .1, .5, .018)


def son_fee(p):
    p.souffle(0, .95, .75, .3)                               # l'élan de la baguette
    poussiere(p, .05, 1.2, .035)
    for k, n in enumerate((83, 79, 76, 74, 71, 74, 79, 83)): harpe(p, .1 + k * .062, n, .2)   # une boucle, pas une gamme
    for n, v in ((50, .16), (55, .16), (65, .1), (71, .12)): cordes(p, .25, 1.25, n, v, .6)
    p.voix(LOGO - .06, .62, 71, .12, (730, 1090, 2440)); harpe(p, LOGO, 83, .24)


SONS = {"1-harpe": son_harpe, "2-choeur": son_choeur, "3-poussiere-de-fee": son_fee}
SON = "1-harpe"                          # choix d'Alexandre à l'écoute (29/12/2026) ; les clochettes d'avant sonnaient Noël
SALLE = "aecho=0.8:0.75:37|61|97|149:0.28|0.22|0.16|0.11"     # petite salle : lie les notes entre elles


def sonoriser(nom, images, film):
    """Pose un son de SONS sur les images d'une vidéo de l'intro (images copiées telles quelles), à -15 LUFS comme les voix."""
    with tempfile.TemporaryDirectory() as d:
        brut, essai = Path(d) / "son.wav", Path(d) / "essai.mp4"
        p = Piste(DUREES["intro"]); SONS[nom](p); p.ecrire(brut)
        def poser(gain):
            ffmpeg("-i", images, "-i", brut, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"{SALLE},volume={gain:.1f}dB,alimiter=limit=0.6:level=false,afade=t=out:st=1.34:d=0.16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", DUREES["intro"], "-movflags", "+faststart", essai)
        poser(0)
        mesure = subprocess.run(["ffmpeg", "-nostdin", "-i", essai, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        poser(-15 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", mesure)[-1]))
        shutil.move(essai, film)


def variante(nom):
    """Un autre son sur les images d'intro.mp4 (inchangé), suivi de la fin pour entendre la réponse."""
    with tempfile.TemporaryDirectory() as d:
        film = Path(d) / "intro.mp4"
        sonoriser(nom, SORTIE / "intro.mp4", film)
        ffmpeg("-i", film, "-i", SORTIE / "fin.mp4", "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", *CODAGE, "-preset", "veryfast", SORTIE / f"intro-son-{nom}.mp4")


def son_fin(sortie):
    p = Piste(DUREES["fin"])
    for k, n in enumerate((79, 81, 83)): cloche(p, k * .17, n, .3, 5)
    for n, v in ((84, .46), (72, .26), (76, .2), (79, .2), (60, .24)): cloche(p, POINT, n, v, 2.4)
    p.choc(POINT, .3)
    for k, n in enumerate((88, 91, 96)): cloche(p, POINT + .14 + k * .08, n, .1, 5)
    p.ecrire(sortie)


def ffmpeg(*x):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, x)], check=True)


CODAGE = ["-r", IPS, "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart"]


def demo(film):
    """Accroche d'Alter (première réplique), intro, dernière explication, fin : pour juger la signature en situation."""
    srt = ALTER.with_suffix(".srt").read_text(encoding="utf-8").strip().split("\n\n")
    h = lambda s: sum(float(x.replace(",", ".")) * k for x, k in zip(s.split(":"), (3600, 60, 1)))
    debut, stop = (h(x) for x in srt[9].splitlines()[1].split(" --> "))      # « Retiens l'ordre »
    a = h(srt[0].splitlines()[1].split(" --> ")[1]) + .05
    coupe = [(0, a), (debut - .1, stop + .1)]
    filtre = "".join(f"[0:v]trim={x}:{y},setpts=PTS-STARTPTS,fps={IPS},format=yuv420p[v{k}];[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS[a{k}];" for k, (x, y) in enumerate(coupe))
    filtre += "[v0][a0][1:v][1:a][v1][a1][2:v][2:a]concat=n=4:v=1:a=1[v][a]"
    ffmpeg("-i", ALTER, "-i", SORTIE / "intro.mp4", "-i", SORTIE / "fin.mp4", "-filter_complex", filtre, "-map", "[v]", "-map", "[a]", *CODAGE, film)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true"); a.add_argument("--planche", action="store_true"); a.add_argument("--variantes", action="store_true")
    a.add_argument("--encres", nargs=2, choices=sorted(DA.ENCRE), default=["ambre", "saphir"])
    o = a.parse_args()
    if o.variantes:
        print("\n".join(f"prive/videos/intro-son-{n}.mp4" for n in SONS))
        if not o.dry_run:
            with ProcessPoolExecutor(3) as ex: list(ex.map(variante, SONS))
        return
    for partie, duree in DUREES.items():
        print(f"prive/videos/{partie}.mp4 : {duree} s, {round(duree * IPS)} images, {' et '.join(o.encres)}")
    if o.dry_run:
        return print(f"prive/videos/intro-demo.mp4 : extrait d'Alter entre les deux ({'présent' if ALTER.exists() else 'absent, démo impossible'})")
    SORTIE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as racine:
        def fabriquer(partie):
            duree = DUREES[partie]
            d = Path(racine) / partie; d.mkdir()
            DA.peindre_ciel(d, 1080, 1920, 1500, None, False)   # sans l'observatoire, qui passerait derrière le nom
            (d / "page.html").write_text(page(partie, o.encres), encoding="utf-8")
            if o.planche:
                photographier(d, [0, .25, .5, .7, .88, 1.0, 1.45] if partie == "intro" else [0, .5, .65, .8, 1.0, 1.2, 2.5], (1080, 1920))
                ffmpeg("-i", d / "i/%05d.jpg", "-vf", "scale=270:-1,tile=7x1", "-frames:v", "1", SORTIE / f"{partie}-planche.jpg")
                return
            photographier(d, [i / IPS for i in range(round(duree * IPS))], (1080, 1920))
            images = ["-framerate", IPS, "-i", d / "i/%05d.jpg"]
            if partie == "intro":
                ffmpeg(*images, *CODAGE, d / "muet.mp4")
                return sonoriser(SON, d / "muet.mp4", SORTIE / "intro.mp4")
            son_fin(d / "son.wav")
            ffmpeg(*images, "-i", d / "son.wav", "-af", f"afade=t=out:st={duree - .12}:d=0.12", *CODAGE, "-t", duree, SORTIE / "fin.mp4")
        with ThreadPoolExecutor(2) as ex: list(ex.map(fabriquer, DUREES))   # deux parties indépendantes
    if not o.planche and ALTER.exists():
        demo(SORTIE / "intro-demo.mp4")
    print("ok")


if __name__ == "__main__":
    main()
