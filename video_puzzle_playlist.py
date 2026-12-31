#!/usr/bin/env python3
"""Short « La playlist de Max » (1080 × 1920, deux voix) : qui doit chanter pour gagner ce tour ? Avec la signature (video_intro.py).

    python3 video_puzzle_playlist.py --dry-run    # durée, rien n'est écrit
    python3 video_puzzle_playlist.py --planche    # une image par temps fort, pour contrôler
    python3 video_puzzle_playlist.py --son        # son seul, sur le film déjà monté
    python3 video_puzzle_playlist.py              # prive/videos/<ID>.mp4 et ses sous-titres (hors Git)
Situation : « playlist-de-max » de assets/puzzles.json, sans la réponse D. Ordre : accroche, intro.mp4, puzzle, leçon, fin.mp4.
Voix : Jessica (Pocket TTS) et Nicolas (voix_perso.py), gardées par empreinte du texte. Cartes lues chez Ravensburger, gardées dans prive/visuels/.
"""
import argparse, base64, hashlib, json, re, shutil, subprocess, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import da_video as DA, podcast, strips as S, video_longue as L
from video import F, IPS, Piste
from da_video import CREME, GRIS, NUIT, OR
from video_longue import case_lore, t_
from video_intro import cordes, harpe
from video_main_cachee import OUTILS_JS

ICI = Path(__file__).resolve().parent
ID, J, N = "puzzle-playlist-max", "Jessica", "Nicolas"
SORTIE = ICI / "prive" / "videos"
VOIX = SORTIE / f"{ID}-voix"
TIMBRES = {J: "estelle", N: "reference-souriante.wav"}
CARTES = ("Max Goof - Karaoke Star", "Tod - Clever Fox", "Strike a Good Match")
# (voix, texte lu, légende à l'écran, silence après)
TEMPS = [
    (N, "Ton adversaire gagne au prochain tour ! Toi, tu es à dix-sept.", ("", ""), .15),
    (J, "Max rapporte un Lore. Avec cinq chansons en défausse, il rapporte quatre. Il t'en manque une.", ("5 chansons en défausse :", "Max rapporte 4."), .35),
    (J, "Tu as aussi Rox, une chanson en main, et une seule encre. Comment gagner maintenant ?", ("La chanson coûte 2 encres.", "Gagne ce tour !"), .4),
    (N, "Réponse A : Max et Rox partent à l'aventure.", ("", ""), .35),
    (N, "Réponse B : Max chante, Rox part à l'aventure.", ("", ""), .35),
    (N, "Réponse C : Rox chante, Max part à l'aventure.", ("", ""), .35),
    (J, "Mets sur pause !", ("A, B ou C ?", ""), 3.1),
    (J, "La A : un plus un. Dix-neuf. Il manque un point.", ("17 + 1 + 1 = 19", "Il manque un point."), .8),
    (N, "La B : Max chante, donc il est épuisé. Seul Rox rapporte : dix-huit !", ("Max a chanté : il est épuisé.", "17 + 1 = 18"), .8),
    (J, "La C : Rox chante, et la chanson part en défausse. Et de cinq ! Max rapporte quatre : vingt et un !", ("Cinq chansons en défausse !", "17 + 4 = 21"), 1.0),
    (N, "Retiens : fais chanter celui qui rapporte le moins !", ("", ""), .7),
]
REPONSES = ("Max et Rox partent", "Max chante, Rox part", "Rox chante, Max part")
L.QUI = {"hote": "abysse"}   # Rubis et Émeraude, les encres du deck de l'exemple (Leviathan Retro)
# Nicolas : la prise a déjà ses aigus et son entrain, on allège à peine le grave et on tient le volume
EFFETS, SIGNATURE = -20, -5   # dB : les effets restent nettement sous la voix (retour d'écoute, 30/12/2026)
ECLAT = "highpass=f=75,equalizer=f=300:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=0.9:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=8:release=120"


def ffmpeg(*x):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, x)], check=True)


def fichier(qui, texte):
    return VOIX / (hashlib.sha256(f"{qui}|{TIMBRES[qui]}|{texte}".encode()).hexdigest()[:14] + ".wav")


def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def parler():
    """Lit les répliques qui manquent, puis prépare chacune : blancs ramenés à 0,3 s, même volume pour les deux voix."""
    VOIX.mkdir(parents=True, exist_ok=True)
    manque = [(q, t, fichier(q, t)) for q, t, _, _ in TEMPS if not fichier(q, t).exists()]
    print(f"{len(manque)} répliques à lire")
    if a := [x for x in manque if x[0] == J]:
        podcast.lire_repliques(a)
    if a := [{"texte": t, "sortie": str(f)} for q, t, f in manque if q == N]:
        subprocess.run([str(podcast.CHATTERBOX), "-I", str(ICI / "voix_perso.py")], input=json.dumps(a), text=True, check=True, capture_output=True)
    def preparer(x):
        q, t, _, _ = x
        f, pret = fichier(q, t), pretes(q, t)
        serre = f.with_suffix(".serre.wav")
        ffmpeg("-i", f, "-af", ("" if q == J else ECLAT + ",") + "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03:stop_periods=-1:stop_duration=0.3:stop_silence=0.3:stop_threshold=-42dB", "-c:a", "pcm_s16le", serre)
        ffmpeg("-i", serre, "-af", f"volume={-20 - lufs(serre):.2f}dB,alimiter=limit=0.8:level=false", "-ar", F, "-c:a", "pcm_s16le", pret)
    with ThreadPoolExecutor(4) as ex: list(ex.map(preparer, TEMPS))


def pretes(q, t):
    return fichier(q, t).with_suffix(".pret.wav")


def minutage():
    """Débuts et fins des répliques, coupe où s'insère l'intro, durée : en temps de la page, donc sans l'intro ni la fin."""
    t, sortie = .1, []
    for k, (q, texte, _, silence) in enumerate(TEMPS):
        f = pretes(q, texte)
        d = podcast.duree(f) if f.exists() else len(texte.split()) / 2.75
        sortie.append((round(t, 3), round(t + d, 3)))
        t += d + silence
        if k == 0:
            coupe = t = round(t * IPS) / IPS
            t += .3
    return sortie, coupe, round(t * IPS) / IPS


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


def page(temps, coupe, total):
    m = lambda x, y, s, n, c=CREME, plus="": t_(x, y, s, n, c, "middle", plus)
    encre = lambda k, n: DA.ENCRE["rubis" if k < n / 2 else "emeraude"]
    lc, hc = 300, 419
    cartes = "".join(f'<g id="c{k}" opacity="0"><image href="{visuel(n, k)}" x="{-lc / 2}" y="{-hc / 2}" width="{lc}" height="{hc}"/></g>' for k, n in enumerate(CARTES))
    jauge = "".join(case_lore(92 + k * 47.2, 452, .42, f'id="j{k}" fill="{encre(k, 20)}"') for k in range(20)) + case_lore(92 + 19 * 47.2, 452, .42, f'id="vide" fill="none" stroke="{OR}" stroke-width="7"')
    note = "M-8 15V-17L13 -23V8"
    chansons = "".join(f'<g transform="translate({428 + k * 68} 1108)"><rect x="-27" y="-37" width="54" height="74" rx="9" fill="{NUIT}" stroke="{OR}" stroke-width="4" {"" if k < 4 else """id="trou" stroke-dasharray="9 7" """}/>'
                       f'<g id="n{k}"><rect x="-27" y="-37" width="54" height="74" rx="9" fill="{OR}"/><path d="{note}" fill="none" stroke="{NUIT}" stroke-width="6" stroke-linejoin="round"/><ellipse cx="-14" cy="16" rx="8" ry="6.5" fill="{NUIT}"/><ellipse cx="7" cy="9" rx="8" ry="6.5" fill="{NUIT}"/></g></g>' for k in range(5))
    legendes = "".join(f'<g id="l{k}" opacity="0">{m(540, 1262 if b else 1290, a, 62)}{m(540, 1330, b, 62, OR)}</g>' for k, (_, _, (a, b), _) in enumerate(TEMPS) if a)
    reponses = "".join(f'<g id="r{k}" opacity="0"><rect id="f{k}" x="70" y="{1356 + k * 104}" width="850" height="90" rx="24" fill="{DA.PANNEAU}" stroke="{OR}" stroke-opacity=".35" stroke-width="2"/><rect x="82" y="{1366 + k * 104}" width="70" height="70" rx="18" fill="{OR}"/>'
                       f'{m(117, 1421 + k * 104, "ABC"[k], 58, NUIT)}{t_(180, 1420 + k * 104, r, 56)}'
                       f'<path id="x{k}" d="M842 {1383 + k * 104}l36 36m0 -36l-36 36" stroke="#ff8f7a" stroke-width="12" stroke-linecap="round" opacity="0"/>'
                       f'<path id="v{k}" d="M836 {1402 + k * 104}l16 18l32 -38" fill="none" stroke="#8fe0a8" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity="0"/></g>' for k, r in enumerate(REPONSES))
    eclats = "".join(f'<path id="g{k}" d="{DA.ASTRE}" fill="{OR if k % 2 else CREME}" opacity="0"/>' for k in range(18))
    plus = "".join(f'<g id="plus{k}" opacity="0"><circle r="74" fill="{OR}" stroke="{NUIT}" stroke-width="8"/><text id="plus{k}-t" y="29" font-size="84" fill="{NUIT}" text-anchor="middle"></text></g>' for k in range(2))
    corps = f'''{DA.ciel(1080, 1920)}{DA.scintillement(1080, 1150)}
<g id="table"><rect width="1080" height="1920" fill="{NUIT}" opacity=".8"/><rect y="1192" width="1080" height="728" fill="{NUIT}" opacity=".85"/><rect x="24" y="492" width="1032" height="700" rx="36" fill="{DA.PANNEAU}" opacity=".72"/>
{t_(72, 205, "Toi", 56, GRIS)}<g id="score"><text id="moi" x="66" y="385" font-size="210" fill="{OR}" letter-spacing="-8">17</text></g>
{t_(1008, 205, "Ton adversaire", 56, GRIS, "end")}{t_(1008, 385, "18", 210, CREME, "end", 'letter-spacing="-8"')}{jauge}
{m(377, 552, "En jeu depuis un tour", 46, GRIS)}<g id="en-main">{m(865, 552, "En main", 46, GRIS)}</g>
<g id="defausse">{t_(72, 1126, "Ta défausse", 50, GRIS)}{chansons}</g>
<g id="encre"><rect x="800" y="1071" width="214" height="74" rx="22" fill="{NUIT}" stroke="{CREME}" stroke-width="3"/>{m(907, 1126, "1 encre", 50)}</g>{cartes}
<g id="lore" opacity="0"><circle r="50" fill="{OR}" stroke="{NUIT}" stroke-width="7"/><text id="lore-t" y="21" font-size="60" fill="{NUIT}" text-anchor="middle"></text></g>{eclats}{plus}{legendes}{reponses}
<g id="rebours" opacity="0"><circle r="150" fill="{OR}" stroke="{NUIT}" stroke-width="12"/><text id="rebours-t" y="76" font-size="220" fill="{NUIT}" text-anchor="middle"></text></g></g>
<g id="accroche">{DA.logo(154, 215, 150)}{t_(252, 240, "Le puzzle", 76, CREME)}<g id="gros">{t_(56, 590, "17–18", 350, OR, "start", 'letter-spacing="-18"')}</g>{t_(80, 710, "Il gagne au prochain tour.", 76)}
<g id="h0">{L.poupee("a", "abysse")}</g>{m(540, 1460, "Tu peux gagner", 112)}{m(540, 1580, "maintenant.", 112, OR)}</g>
<g id="lecon">{t_(80, 230, "Retiens", 64, GRIS)}{t_(72, 380, "Fais chanter", 146, OR)}{t_(76, 500, "celui qui rapporte", 100)}{t_(72, 640, "le moins.", 146, OR)}
<g id="h1">{L.poupee("b", "abysse")}</g>{m(540, 1450, "D'autres puzzles sur", 80)}{m(540, 1590, "19lore.fr", 140, OR)}</g>'''
    js = OUTILS_JS + f"const T={json.dumps(temps)}, COUPE={coupe}, TOTAL={total};" + r'''
const d=k=>T[k][0], f=k=>T[k][1], part=(k,x)=>d(k)+(f(k)-d(k))*x, montre=(i,v)=>{ $(i).style.display=v?'':'none'; };
const glisse=(t,a,b)=>K(t,[[a,0],[b,1]]), X=[215,540,865], Y=800, TROU=[700,1108], R=__R__;
const joue=(q,h,p,g)=>{ const n=g*8+(p==='haut'?4:0)+['fier','malin','surpris','doux'].indexOf(h); for(let k=0;k<24;k++) montre(`${q}-${k}`,k===n); };
window.rendu=t=>{
  const g=Math.floor(Math.round(t*12)/3)%3, q=1+.02*Math.sin(t*3.6), saute=-Math.abs(Math.sin(t*5.2))*18; __SC__
  const tf=K(t,[[d(10)-.35,1090],[d(10),0]]), accroche=t<COUPE-.01;
  montre('accroche',accroche); montre('table',!accroche); montre('lecon',t>=d(10)-.35); tr('lecon',`translate(${tf} 0)`); tr('table',`translate(${tf-1090} 0)`);
  const z=K(t,[[0,.9],[.18,1.05],[.32,1]]); tr('gros',`translate(56 590) scale(${z}) translate(-56 -590)`);
  if(accroche){ tr('h0',`translate(540 ${1080+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('a',t<1.6?'surpris':'malin',t<1.6?'haut':'bas',g); }
  if(t>=d(10)-.35){ tr('h1',`translate(540 ${1060+saute}) rotate(${3*Math.sin(t*2.6)}) scale(${4/q} ${4*q})`); joue('b',t<part(10,.5)?'malin':'fier',t<part(10,.5)?'bas':'haut',g); }
  // réponse en cours (0 = énoncé) : qui chante et quand, qui part à l'aventure et quand
  const r=t>=d(9)-.1?3:t>=d(8)-.1?2:t>=d(7)-.1?1:0, c=r?R[r-1]:{chante:-1,s:1e9,av:[1e9,1e9],gain:[0,0]};
  const compte=t>=c.s+1.15?5:4, pts=[0,1].map(k=>t>=c.av[k]+.75?c.gain[k]:0), pris=pts[0]+pts[1];
  $('moi').textContent=17+pris; const s=Math.max(...c.av.map(a=>K(t,[[a+.7,1],[a+.85,1.18],[a+1.05,1]]))); tr('score',`translate(66 385) scale(${s}) translate(-66 -385)`);
  for(let k=0;k<20;k++) op('j'+k,k<17+pris?1:k<19?.2:0); op('vide',17+pris>=20?0:pris===2?.55+.45*Math.cos(t*9):1);
  // Max et Rox : droits, puis couchés quand ils chantent ou partent à l'aventure
  [0,1].forEach(k=>{ const a=k?part(2,.1):COUPE+.1, pop=K(t,[[a,.6],[a+.25,1.05],[a+.37,1]]), quand=c.chante===k?c.s:c.av[k], v=glisse(t,quand,quand+.3);
    op('c'+k,t>=a?1:0); tr('c'+k,`translate(${X[k]} ${Y}) rotate(${90*v}) scale(${pop*(1-.24*v)})`); });
  // la chanson : de la main vers le chanteur, puis dans la défausse
  const a2=part(2,.3), pop2=K(t,[[a2,.6],[a2+.25,1.05],[a2+.37,1]]), u=glisse(t,c.s+.1,c.s+.5), w=glisse(t,c.s+.75,c.s+1.15), but=X[Math.max(0,c.chante)];
  const x=X[2]+(but-X[2])*u+(TROU[0]-but)*w, y=Y-(120*Math.sin(u*Math.PI))+(TROU[1]-Y)*w;
  op('c2',t>=a2&&w<1?1:0); tr('c2',`translate(${x} ${y}) rotate(${-6*Math.sin(u*Math.PI)}) scale(${pop2*(1-.12*u)*(1-.8*w)})`); op('en-main',t>=a2&&u<.5?1:0);
  op('encre',t>=part(2,.55)?1:0); op('defausse',t>=part(1,.32)?1:0);
  // défausse et Lore de Max : 1, ou 4 dès la cinquième chanson ; montré d'avance pendant l'explication
  const apercu=t>=part(1,.45)&&t<part(1,.78); op('n4',compte===5?1:apercu?.55:0); op('trou',compte===5||apercu?1:.6+.4*Math.cos(t*7));
  const lore=compte===5||apercu?4:1, saut=apercu?part(1,.45):c.s+1.15, zl=K(t,[[saut,1],[saut+.12,1.45],[saut+.3,1]]), parti=t>=c.av[0]+.2;
  op('lore',t>=COUPE+.6&&!parti?1:0); $('lore-t').textContent='+'+lore; tr('lore',`translate(${X[0]+118} 625) scale(${zl*(lore===4?1.2:1)})`);
  // gains de Lore qui montent vers le score
  [0,1].forEach(k=>{ const a=c.av[k], m=glisse(t,a+.25,a+.75); op('plus'+k,t>=a+.2&&t<a+.8?1:0); $(`plus${k}-t`).textContent='+'+c.gain[k]; tr('plus'+k,`translate(${X[k]+(190-X[k])*m} ${Y-474*m}) scale(${1-.35*m})`); });
  document.querySelectorAll('[id^=l]').forEach(e=>{ const k=+e.id.slice(1); if(!Number.isInteger(k)) return; e.setAttribute('opacity',t>=d(k)&&t<(k===6?d(7):d(k+1))-.1?1:0); });
  [3,4,5].forEach((k,i)=>{ const v=glisse(t,d(k)-.05,d(k)+.25), vu=r===i+1, passe=r>i+1, dit=Math.max(...R[i].av.filter(a=>a<1e8))+1.0; op('r'+i,v*(r&&!vu?.4:1)); tr('r'+i,`translate(${-80*(1-v)} 0)`);
    $('f'+i).setAttribute('fill',vu?(i===2?'__J__':'__F__'):'__P__'); op('x'+i,i<2&&(passe||(vu&&t>=dit))?1:0); op('v'+i,i===2&&vu&&t>=dit-.2?1:0); });
  const c0=f(6)+.05, n=Math.floor(t-c0), ici=t>=c0&&n<3; op('rebours',ici?1:0); if(ici){ $('rebours-t').textContent=3-n; const w=t-c0-n; tr('rebours',`translate(540 800) scale(${K(w,[[0,.6],[.12,1.1],[.22,1],[.85,1],[1,.8]])})`); }
  for(let k=0;k<18;k++){ const w=(t-(R[2].av[0]+.75))/1.1, a=k/18*2*Math.PI; op('g'+k,w>0&&w<1?1-w*w:0); tr('g'+k,`translate(${190+Math.cos(a)*340*w} ${310+Math.sin(a)*250*w+120*w*w}) rotate(${90*w}) scale(${2.6-1.4*w})`); }
};
rendu(0);'''.replace("__SC__", DA.SCINTILLE).replace("__J__", DA.JUSTE).replace("__F__", DA.FAUX).replace("__P__", DA.PANNEAU).replace("__R__", json.dumps(gestes(temps)))
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:{NUIT}}}svg{{display:block}}'
            f'text{{font-family:Manjari,sans-serif;font-weight:700}}#accroche text,#lecon text{{paint-order:stroke;stroke:{NUIT};stroke-width:16px;stroke-linejoin:round}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{S.FILTRES}</defs>{corps}</svg><script>{js}</script>')


def gestes(temps):
    """Pour chaque réponse : qui chante (0 Max, 1 Rox, -1 personne) et quand, départs à l'aventure et Lore gagnés. Sert à l'image et au son."""
    p = lambda k, x: round(temps[k][0] + (temps[k][1] - temps[k][0]) * x, 3)
    jamais = 1e9
    return [{"chante": -1, "s": jamais, "av": [p(7, .12), p(7, .12) + .35], "gain": [1, 1]},
            {"chante": 0, "s": p(8, .12), "av": [jamais, p(8, .62)], "gain": [0, 1]},
            {"chante": 1, "s": p(9, .12), "av": [p(9, .66), jamais], "gain": [4, 0]}]


def effets(temps, coupe, total):
    """Mêmes repères que dans la page : chants, départs à l'aventure, gains de Lore, compte à rebours."""
    p, deb, fin = Piste(total), [a for a, _ in temps], [b for _, b in temps]
    dans = lambda k, x: deb[k] + (fin[k] - deb[k]) * x
    for k, m in enumerate((43, 50, 55, 59)): harpe(p, .02 + k * .09, m, .12)
    cordes(p, 0, 1.6, 43, .05, .8)
    p.plop(coupe + .1); p.plop(dans(2, .1)); p.plop(dans(2, .3), .3, 560)
    for k, m in enumerate((67, 71, 74)): harpe(p, dans(1, .45) + k * .07, m, .14)
    for k in (3, 4, 5): p.plop(deb[k], .25, 380 + 90 * (k - 1))
    for k in range(3): p.pizz(fin[6] + .05 + k, 60, .3); p.pizz(fin[6] + .55 + k, 67, .12)
    for n, c in enumerate(gestes(temps)):
        if c["chante"] >= 0:
            p.choc(c["s"] + .28, .25)
            for k, m in enumerate((67, 71, 74, 79)): harpe(p, c["s"] + .15 + k * .1, m, .17)   # la chanson
            p.souffle(c["s"] + .75, .4, .7, .25); p.plop(c["s"] + 1.12, .25, 620)
        for a, gain in zip(c["av"], c["gain"]):
            if a > 1e8: continue
            p.souffle(a, .3, .8, .3); p.choc(a + .28, .3)
            for k, m in enumerate((60, 64, 67, 72, 76, 79, 84) if gain == 4 else (64, 67)): p.pizz(a + .72 + k * .07, m, .26 if gain == 4 else .2)
        if n < 2:
            a = max(x for x in c["av"] if x < 1e8)
            for k, m in enumerate((63, 60)): p.pizz(a + 1.05 + k * .14, m, .2)
    p.souffle(deb[10] - .35, .35, .6)
    return p


def son(temps, coupe, total, d):
    """Effets, voix, puis mélange. Sert à tous les Shorts qui importent ce script (video_erreur_objet.py)."""
    effets(temps, coupe, total).ecrire(d / "notes.wav")
    # Les voix d'abord, seules, puis le mélange : dans un seul filtre, l'accroche ressortait 6 dB trop fort
    entrees, filtre = [], ""
    for k, ((a, _), (q, texte, _, _)) in enumerate(zip(temps, TEMPS)):
        entrees += ["-i", pretes(q, texte)]
        filtre += f"[{k}]aresample={F},adelay={int(a * 1000)}[v{k}];"
    n = len(TEMPS)
    filtre += "".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,{podcast.MIXAGE.rsplit(',loudnorm', 1)[0]},apad"
    ffmpeg(*entrees, "-filter_complex", filtre, "-t", total, "-ar", F, "-c:a", "pcm_f32le", d / "voix.wav")
    ffmpeg("-i", d / "voix.wav", "-i", d / "notes.wav", "-filter_complex",
           f"[0]asplit[v][cle];[1]aresample={F},volume={EFFETS}dB[n];[n][cle]sidechaincompress=threshold=0.02:ratio=4:attack=15:release=300[bas];[v][bas]amix=inputs=2:normalize=0",
           "-t", total, "-ar", 48000, "-ac", 2, "-c:a", "pcm_f32le", d / "brut.wav")
    # Gain fixe, mesuré : loudnorm en une passe remontait les effets dès que les voix se taisaient
    mesure = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(d / "brut.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    niveau = float(re.findall(r"I:\s*(-?[\d.]+) LUFS", mesure)[-1])
    ffmpeg("-i", d / "brut.wav", "-af", f"volume={-14.5 - niveau:.2f}dB,alimiter=limit=0.8:level=0:latency=1", "-ar", 48000, d / "son.wav")


def resonner(d, coupe, total, film):
    """Refait seulement le son d'un film déjà monté : l'image est recopiée telle quelle."""
    bord = f"afade=t=out:st={coupe - .06:.3f}:d=0.06"
    ffmpeg("-i", film, "-i", d / "son.wav", "-i", SORTIE / "intro.mp4", "-i", SORTIE / "fin.mp4", "-filter_complex",
           f"[1:a]asplit[c][e];[c]atrim=0:{coupe},{bord},asetpts=PTS-STARTPTS[a0];[e]atrim={coupe}:{total},asetpts=PTS-STARTPTS[a2];"
           f"[2:a]volume={SIGNATURE}dB[a1];[3:a]volume={SIGNATURE}dB[a3];[a0][a1][a2][a3]concat=n=4:v=0:a=1[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", 48000, "-movflags", "+faststart", d / "film.mp4")
    shutil.copyfile(d / "film.mp4", film)


def monter(d, coupe, total, film):
    """Accroche, intro, puzzle et leçon, fin."""
    bord = f"afade=t=out:st={coupe - .06:.3f}:d=0.06"
    filtre = (f"[0:v]fps=24,format=yuv420p,setsar=1,split[a][b];[a]trim=0:{coupe},setpts=PTS-STARTPTS[v0];[b]trim={coupe}:{total},setpts=PTS-STARTPTS[v2];"
              f"[1:a]asplit[c][e];[c]atrim=0:{coupe},{bord},asetpts=PTS-STARTPTS[a0];[e]atrim={coupe}:{total},asetpts=PTS-STARTPTS[a2];"
              f"[2:a]volume={SIGNATURE}dB[a1];[3:a]volume={SIGNATURE}dB[a3];"
              "[2:v]fps=24,format=yuv420p,setsar=1[v1];[3:v]fps=24,format=yuv420p,setsar=1[v3];[v0][a0][v1][a1][v2][a2][v3][a3]concat=n=4:v=1:a=1[v][a]")
    ffmpeg("-framerate", IPS, "-i", d / "i/%05d.jpg", "-i", d / "son.wav", "-i", SORTIE / "intro.mp4", "-i", SORTIE / "fin.mp4", "-filter_complex", filtre, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", 19, "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", 48000, "-movflags", "+faststart", film)


def instants(temps):
    """Les douze temps forts de la planche."""
    g, dans = gestes(temps), lambda k, x: temps[k][0] + (temps[k][1] - temps[k][0]) * x
    return [.5, dans(1, .6), dans(2, .9), temps[6][1] + 1.4, g[0]["av"][1] + .5, temps[7][1], g[1]["s"] + .5, temps[8][1], g[2]["s"] + .95, g[2]["av"][0] + .5, g[2]["av"][0] + 1.2, temps[10][1]]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true"); a.add_argument("--planche", action="store_true")
    a.add_argument("--son", action="store_true", help="refait seulement le son du film déjà monté")
    o = a.parse_args()
    signature = 1.5 + 2.625
    if o.dry_run:
        return print(f"prive/videos/{ID}.mp4 : {minutage()[2] + signature:.1f} s signature comprise, {len(TEMPS)} répliques")
    if manque := [f.name for f in (SORTIE / "intro.mp4", SORTIE / "fin.mp4") if not f.exists()]:
        raise SystemExit(f"lancer d'abord python3 video_intro.py (manque {', '.join(manque)})")
    if not o.planche: parler()
    temps, coupe, total = minutage()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        if o.son:
            son(temps, coupe, total, d); resonner(d, coupe, total, SORTIE / f"{ID}.mp4")
            return print("ok : son refait, image inchangée")
        L.dessiner(d)
        DA.peindre_ciel(d, 1080, 1920, 1300, (820, 2.3), False)
        (d / "page.html").write_text(page(temps, coupe, total), encoding="utf-8")
        if o.planche:
            L.photographier(d, instants(temps), (1080, 1920))
            ffmpeg("-i", d / "i/%05d.jpg", "-vf", "scale=400:-1,tile=6x2", "-frames:v", 1, SORTIE / f"{ID}-planche.jpg")
            return print(f"ok : planche ({total + signature:.1f} s)")
        with ThreadPoolExecutor(2) as ex:
            for x in [ex.submit(son, temps, coupe, total, d), ex.submit(L.photographier, d, [i / IPS for i in range(round(total * IPS))], (1080, 1920))]: x.result()
        film = SORTIE / f"{ID}.mp4"
        monter(d, coupe, total, film)
    decale = lambda x: x + (1.5 if x > coupe else 0)
    (SORTIE / f"{ID}.srt").write_text("".join(f"{k}\n{L.horloge(decale(x), True)} --> {L.horloge(decale(y), True)}\n{texte}\n\n" for k, ((x, y), (_, texte, _, _)) in enumerate(zip(temps, TEMPS), 1)), encoding="utf-8")
    print(f"ok : {film.name}, {total + signature:.1f} s, {film.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
