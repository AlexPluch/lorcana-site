#!/usr/bin/env python3
"""Vidéo longue de la chaîne (MP4 1920 × 1080) : deux voix de synthèse locales et des scènes animées dans la DA « Il manque un point ».

    python3 video_longue.py --dry-run          # durée estimée, rien n'est écrit
    python3 video_longue.py --voix             # les répliques (Pocket TTS, trois processus), gardées tant que le texte ne change pas
    python3 video_longue.py --planche          # une image par temps fort, pour contrôler
    python3 video_longue.py                    # la vidéo, les sous-titres (.srt), les chapitres et la miniature
Tout va dans prive/videos/ (hors Git). Texte et chiffres : video_quel_deck.py. Dessins : strips.py. Images : rendu.mjs. Notes : video.Piste.
"""
import argparse, hashlib, html, json, subprocess, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import podcast, strips as S, video_quel_deck as V
from video import F, IPS, Piste
from video_main_cachee import OUTILS_JS

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "prive" / "videos"
VOIX = SORTIE / f"{V.ID}-voix"
NUIT, OR, CREME = "#1b0f1c", "#ffc24a", "#fffaf0"
FOND = {"ambre": "#f2aa3d", "amethyste": "#5a2c91", "emeraude": "#1f6e45", "rubis": "#c43d24", "saphir": "#1f5a99", "acier": "#55616d"}
QUI = {"ambre": "muse", "amethyste": "augure", "emeraude": "rafale", "rubis": "abysse", "saphir": "vigie", "acier": "chronarque"}   # la vidéo publiée le 26/12 montre encore les anciens esprits
CASE_LORE = "M-30 -46H30A14 14 0 0 1 44 -32V32A14 14 0 0 1 30 46H-30A14 14 0 0 1 -44 32V-32A14 14 0 0 1 -30 -46Z"   # une case de la piste de score, 88 × 92 ; jamais une goutte (décision du 27/12)
DEPART, PAUSE, ENTRE_SCENES, FIN = .5, .3, 1.1, 2.2
e = lambda s: html.escape(str(s), quote=True)


def repliques():
    return [(i, j, qui, texte, vue) for i, (_, _, temps) in enumerate(V.SCENES) for j, (qui, texte, vue) in enumerate(temps)]


def fichier(qui, texte):
    return VOIX / (hashlib.sha256(f"{qui}|{texte}".encode()).hexdigest()[:14] + ".wav")


def parler():
    VOIX.mkdir(parents=True, exist_ok=True)
    travail = [{"voix": podcast.VOIX_POCKET[q], "texte": podcast.pour_la_voix(t), "sortie": str(fichier(q, t))} for _, _, q, t, _ in repliques() if not fichier(q, t).exists()]
    print(f"{len(travail)} répliques à lire")
    parts = [p for k in range(3) if (p := travail[k::3])]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda p: subprocess.run([str(podcast.POCKET), str(ICI / "podcast_pocket.py")], input=json.dumps(p), text=True, check=True, capture_output=True), parts))


def minutage(estime=False):
    """[(scène, temps, début, fin)] et durée totale, d'après la longueur réelle des répliques."""
    t, avant, sortie = DEPART, 0, []
    for i, j, qui, texte, _ in repliques():
        if i != avant:
            t, avant = t + ENTRE_SCENES, i
        d = len(texte.split()) / 2.75 if estime else podcast.duree(fichier(qui, texte))
        sortie.append((i, j, round(t, 3), round(t + d, 3)))
        t += d + PAUSE
    return sortie, t + FIN


def t_(x, y, s, n, c=CREME, a="start", plus=""):
    return f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}" text-anchor="{a}" {plus}>{e(s)}</text>'


def case_lore(x, y, k, plus):
    return f'<path transform="translate({x} {y}) scale({k})" d="{CASE_LORE}" {plus}/>'


HUMEURS, POSES, TREMBLES = ("fier", "malin", "surpris", "doux"), {"bas": (False, False), "haut": (True, True)}, 3
CASE = (160, 180, 5.6)   # largeur et hauteur en unités du dessin (de -80 à 80 et de -110 à 70), agrandissement


def dessiner(d):
    """Chaque esprit une fois pour toutes, en PNG transparents : humeurs × poses en colonnes, trois tremblements en lignes. Refaire ces filtres à chaque image prenait 20 fois plus de temps."""
    l, h, k = CASE
    tremble = "".join(S.FILTRES.split("</filter>")[0].replace('id="tremble"', f'id="tremble{g}"').replace('seed="4"', f'seed="{4 + g}"') + "</filter>" for g in range(TREMBLES))
    def un(qui):
        cases = ""
        for g in range(TREMBLES):
            for n, (p, hu) in enumerate((p, hu) for p in POSES for hu in HUMEURS):
                cases += f'<g transform="translate({n * l + 80} {g * h + 110})">{S.esprit(qui, f"{qui}{g}{n}", [("", hu)], POSES[p]).replace("url(#tremble)", f"url(#tremble{g})")}</g>'
        L, H = 8 * l, TREMBLES * h
        (d / f"{qui}.html").write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {H}" width="{L * k:.0f}" height="{H * k:.0f}"><defs>{S.FILTRES}{tremble}</defs>{cases}</svg>', encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", f"--user-data-dir={d}/profil-{qui}", "--default-background-color=00000000", "--hide-scrollbars", f"--window-size={L * k:.0f},{H * k:.0f}", f"--screenshot={d}/{qui}.png", (d / f"{qui}.html").as_uri()], check=True, capture_output=True, timeout=90)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", d / f"{qui}.png", "-vf", f"untile=8x{TREMBLES}", "-start_number", "0", d / f"{qui}-%02d.png"], check=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(un, QUI.values()))


def poupee(ident, qui):
    l, h, _ = CASE
    return "".join(f'<image id="{ident}-{n}" href="{qui}-{n:02d}.png" x="-80" y="-110" width="{l}" height="{h}" style="display:none"/>' for n in range(8 * TREMBLES))


def scene(i, genre, r, temps):
    c = ""
    if genre == "gros":
        a, b = r["encres"]
        sombre = a == "ambre"
        fort, clair = (NUIT, NUIT) if sombre else (OR, CREME)
        c += f'<rect width="1920" height="1080" fill="{FOND[a]}"/><path d="M1250 0H1930V1080H1050z" fill="{FOND[b]}"/>'
        for k, (encre, _, _) in enumerate(((b, 0, 0), (a, 0, 0))):
            c += f'<g id="p{i}-{1 - k}">{poupee(f"q{i}{1 - k}", QUI[encre])}</g>'
        x = 90
        if "rang" in r:
            c += f'<rect x="90" y="66" width="104" height="104" rx="22" fill="{NUIT}"/>{t_(142, 146, r["rang"], 84, OR, "middle")}'
            x = 226
        c += t_(x, 142, r["titre"], 76, clair)
        for j, (_, _, (gros, unite, l1, l2)) in enumerate(temps):
            n = 350 if len(gros) <= 4 else 290 if len(gros) <= 6 else 236
            c += (f'<g id="b{i}-{j}" opacity="0"><g id="g{i}-{j}">{t_(80, 500, gros, n, fort, "start", "letter-spacing=-14" if len(gros) < 7 else "letter-spacing=-6")}</g>{t_(92, 596, unite, 58, clair)}'
                  f'<g id="l{i}-{j}">{t_(92, 745, l1, 64, clair)}{t_(92, 825, l2, 64, clair)}</g></g>')
    else:
        c += f'<rect width="1920" height="1080" fill="#2b1730"/><path d="M1500 0H1930V1080H1330z" fill="#38203d"/>{t_(90, 150, r["titre"], 84, OR)}'
        n = len(r["lignes"])
        for k, (nom, detail, valeur, encre) in enumerate(r["lignes"]):
            if valeur is None:
                y = 330 + k * 200
                c += (f'<g id="r{i}-{k}" opacity="0">{case_lore(140, y - 6, 1.35, f"""fill="{FOND[encre]}" stroke="{CREME}" stroke-width="4" """)}{t_(140, y + 26, k + 1, 60, CREME, "middle")}'
                      f'{t_(240, y - 4, nom, 72)}{t_(240, y + 64, detail, 50, "#e9d9ea")}</g>')
            else:
                y = 208 + k * 88
                c += (f'<g id="r{i}-{k}" opacity="0"><rect x="90" y="{y}" width="60" height="60" rx="14" fill="{OR}"/>{t_(120, y + 47, detail, 48, NUIT, "middle")}{t_(176, y + 46, nom, 50)}'
                      f'<rect id="v{i}-{k}" x="640" y="{y + 4}" width="0" height="52" rx="12" fill="{FOND[encre]}" stroke="{CREME}" stroke-width="2"/><text id="n{i}-{k}" y="{y + 48}" font-size="54" fill="{CREME}"></text></g>')
        if "hote" in r:
            c += f'<g id="p{i}-h">{poupee(f"q{i}h", r["hote"])}</g>'
    return f'<g id="s{i}" opacity="0">{c}</g>'


def page(temps, total):
    corps = "".join(scene(i, *s) for i, s in enumerate(V.SCENES))
    jauge = "".join(case_lore(116 + k * 59, 1008, .62, f'id="j{k}" fill="{OR}" opacity=".18"') for k in range(19))
    jauge += case_lore(116 + 19 * 59, 1008, .62, f'id="jv" fill="none" stroke="{CREME}" stroke-width="6"') + case_lore(116 + 19 * 59, 1008, .62, f'id="j19" fill="{OR}" opacity="0"')
    donnees = {"T": temps, "total": total, "genres": [s[0] for s in V.SCENES], "vues": [[x[2] if s[0] == "barres" else 0 for x in s[2]] for s in V.SCENES],
               "voix": [[x[0] == V.P for x in s[2]] for s in V.SCENES], "hote": ["hote" in s[1] for s in V.SCENES], "val": [[l[2] for l in s[1]["lignes"]] if s[0] == "barres" else [] for s in V.SCENES],
               "max": [s[1].get("max", 1) for s in V.SCENES], "unite": [s[1].get("unite", "") for s in V.SCENES]}
    js = OUTILS_JS + f"const D={json.dumps(donnees, ensure_ascii=False)};" + r'''
const debut=D.genres.map((_,i)=>D.T.find(b=>b[0]===i)[2]-(i?.75:9));
// une scène cachée sort du dessin : sinon Chrome recalcule ses filtres à chaque image
const montre=(i,v)=>{ $(i).style.display=v?'':'none'; };
window.rendu=t=>{
  const im=Math.round(t*12); const g=Math.floor(im/3)%3, joue=(q,h,p)=>{ const n=g*8+(p==='haut'?4:0)+['fier','malin','surpris','doux'].indexOf(h); for(let k=0;k<24;k++) montre(`${q}-${k}`,k===n); };
  let s=0; debut.forEach((d,i)=>{ if(t>=d) s=i; });
  const u=t-debut[s], b=D.T.filter(x=>x[0]===s&&t>=x[2]-.12).at(-1)??D.T.find(x=>x[0]===s), j=b[1], v=t-b[2]+.12;
  D.genres.forEach((_,i)=>{ const vu=i===s||(i===s-1&&u<.5); op('s'+i,1); montre('s'+i,vu); if(vu) tr('s'+i,`translate(${i===s&&s?K(u,[[0,1940],[.5,0]]):0} 0)`); });
  if(D.genres[s]==='gros'){
    D.T.filter(x=>x[0]===s).forEach(x=>{ const k=x[1], ici=k===j; op(`b${s}-${k}`,ici?1:0); if(!ici) return;
      const z=K(v,[[0,.72],[.2,1.06],[.34,1]]); tr(`g${s}-${k}`,`translate(80 500) scale(${z}) translate(-80 -500)`);
      op(`l${s}-${k}`,K(v,[[.35,0],[.6,1]])); tr(`l${s}-${k}`,`translate(${K(v,[[.35,-50],[.7,0]])} 0)`); });
    const parle=t<b[3]&&t>=b[2], p=D.voix[s][j]?1:0;
    [0,1].forEach(k=>{ const actif=parle&&k===p, h=actif?-Math.abs(Math.sin(t*5.2))*16:0, q=1+.02*Math.sin(t*3.6+k*2);
      tr(`p${s}-${k}`,`translate(${k?1735:1335} ${690+h}) rotate(${(k?5:-4)+(actif?2*Math.sin(t*5.2):0)}) scale(${5.2/q} ${5.2*q})`);
      joue(`q${s}${k}`,actif?(j%2?'malin':'fier'):(v<1.1&&k!==p?'surpris':'doux'),actif&&v<1.6?'haut':'bas'); });
  } else {
    if(D.hote[s]){ const q=1+.02*Math.sin(t*3.6), a=t<b[3]&&t>=b[2]; tr(`p${s}-h`,`translate(1640 ${680-(a?Math.abs(Math.sin(t*5.2))*16:0)}) rotate(4) scale(${5.6/q} ${5.6*q})`); joue(`q${s}h`,a?(j%2?'malin':'fier'):'doux',v<1.6?'haut':'bas'); }
    const n=D.vues[s][j], avant=j?D.vues[s][j-1]:0;
    D.val[s].forEach((x,k)=>{ const w=k<avant?9:v-(k-avant)*.28, vu=k<n&&w>0; op(`r${s}-${k}`,vu?K(w,[[0,0],[.25,1]]):0); if(!vu) return;
      tr(`r${s}-${k}`,`translate(${K(w,[[0,-60],[.35,0]])} 0)`);
      if(x!==null){ const m=K(w,[[.15,0],[1.0,x]]), l=m/D.max[s]*920; $(`v${s}-${k}`).setAttribute('width',Math.max(1,l)); const e=$(`n${s}-${k}`); e.setAttribute('x',660+l); e.textContent=Math.round(m)+D.unite[s]; } });
  }
  const der=D.T.at(-1)[2], av=t/der*19;
  for(let k=0;k<19;k++) op('j'+k,Math.max(.18,Math.min(1,av-k)));
  const f=t-der-(D.T.at(-1)[3]-der)*.72; op('j19',f>0?1:0); op('jv',f>0?0:1);
  if(f>0) tr('j19',`translate(${116+19*59} 1008) scale(${K(f,[[0,.1],[.25,1.1],[.5,.62]])})`);
};
rendu(0);'''
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    return (f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police}) format("woff2");font-weight:700}}body{{margin:0;background:{NUIT}}}svg{{display:block}}'
            f'text{{font-family:Manjari,sans-serif;font-weight:700}}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080"><defs>{S.FILTRES}</defs>{corps}'
            f'<rect y="936" width="1920" height="144" fill="{NUIT}"/>{jauge}{t_(1840, 1030, "19 Lore", 60, OR, "end")}</svg><script>{js}</script>')


def son(temps, total, d):
    """Voix posées à leur seconde, un accord pincé à chaque changement de scène ; volume des plateformes (-14 LUFS)."""
    piste = Piste(total)
    vues = set()
    for i, _, a, _ in temps:
        if i not in vues:
            vues.add(i)
            for k, m in enumerate((60, 64, 67, 72) if i % 2 == 0 else (57, 60, 64, 69)):
                piste.pizz(max(0, a - .85) + k * .1, m, .2)
            if i: piste.souffle(max(0, a - .8), .4, .5)
    a = temps[-1][2] + (temps[-1][3] - temps[-1][2]) * .72
    for k, m in enumerate((72, 76, 79, 84)): piste.pizz(a + k * .07, m, .2)
    piste.ecrire(d / "notes.wav")
    entrees, filtre = ["-i", d / "notes.wav"], "[0]volume=0.3[n];"
    for k, ((_, _, a, _), (_, _, qui, texte, _)) in enumerate(zip(temps, repliques()), 1):
        entrees += ["-i", fichier(qui, texte)]
        filtre += f"[{k}]aresample={F},adelay={int(a * 1000)}[v{k}];"
    n = len(temps)
    filtre += "".join(f"[v{k}]" for k in range(1, n + 1)) + f"amix=inputs={n}:normalize=0,{podcast.MIXAGE.rsplit(',loudnorm', 1)[0]}[v];[v][n]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,apad"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *entrees, "-filter_complex", filtre, "-t", str(total), "-ar", "48000", "-ac", "2", d / "son.wav"], check=True)


def horloge(t, virgule=False):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(s % 1 * 1000):03d}" if virgule else f"{h * 60 + m}:{int(s):02d}"


def textes(temps):
    """Sous-titres (une à deux phrases courtes à la fois, réparties selon leur longueur) et chapitres pour la description."""
    srt, n = "", 0
    for (_, _, a, b), (_, _, _, texte, _) in zip(temps, repliques()):
        bouts, ligne = [], ""
        for mot in texte.split():
            if len(ligne) + len(mot) > 74 or (ligne.endswith((".", "?", "!")) and len(ligne) > 24):
                bouts.append(ligne); ligne = ""
            ligne = f"{ligne} {mot}".strip()
        bouts.append(ligne)
        long, t = sum(map(len, bouts)), a
        for x in bouts:
            fin = t + (b - a) * len(x) / long; n += 1
            srt += f"{n}\n{horloge(t, True)} --> {horloge(fin, True)}\n{x}\n\n"; t = fin
    (SORTIE / f"{V.ID}.srt").write_text(srt, encoding="utf-8")
    debuts = {}
    for i, _, a, _ in temps: debuts.setdefault(i, a)
    return "\n".join(f"{horloge(0 if i == 0 else a - .75)} {V.SCENES[i][1]['chapitre']}" for i, a in debuts.items())


def photographier(d, instants, taille=(1920, 1080)):
    """Trois Chrome en parallèle, chacun une tranche des images."""
    (d / "i").mkdir()
    parts = [instants[k * len(instants) // 3:(k + 1) * len(instants) // 3] for k in range(3)] if len(instants) > 60 else [instants]
    def une(k):
        (d / f"t{k}").mkdir()
        subprocess.run(["node", ICI / "rendu.mjs", d / "page.html", d / f"t{k}", *map(str, taille), str(IPS), ",".join(f"{x:.4f}" for x in parts[k])], check=True, capture_output=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(une, range(len(parts))))
    n = 0
    for k, p in enumerate(parts):
        for i in range(len(p)): (d / f"t{k}" / f"{i:04d}.jpg").rename(d / "i" / f"{n:05d}.jpg"); n += 1


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for o in ("dry-run", "voix", "planche"): a.add_argument(f"--{o}", action="store_true")
    o = a.parse_args()
    if o.dry_run:
        _, total = minutage(estime=True)
        return print(f"prive/videos/{V.ID}.mp4 : environ {total / 60:.1f} min, {len(repliques())} répliques")
    if o.voix:
        return parler()
    if not o.planche: parler()
    temps, total = minutage(estime=o.planche and not all(fichier(q, t).exists() for _, _, q, t, _ in repliques()))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        dessiner(d)
        (d / "page.html").write_text(page(temps, total), encoding="utf-8")
        if o.planche:
            instants = [min(y - .05, x + 2.6) for _, _, x, y in temps]
            photographier(d, instants)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", d / "i/%05d.jpg", "-vf", f"scale=480:-1,tile=6x{-(-len(instants) // 6)}", "-frames:v", "1", SORTIE / f"{V.ID}-planche.jpg"], check=True)
            return print("ok : planche")
        with ThreadPoolExecutor(2) as ex:
            taches = [ex.submit(son, temps, total, d), ex.submit(photographier, d, [i / IPS for i in range(round(total * IPS))])]
            for x in taches: x.result()
        film = SORTIE / f"{V.ID}.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(IPS), "-i", d / "i/%05d.jpg", "-i", d / "son.wav", "-r", "24", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", film], check=True)
    (SORTIE / f"{V.ID}-chapitres.txt").write_text(textes(temps) + "\n", encoding="utf-8")
    print(f"ok : {film.name}, {total / 60:.1f} min, {film.stat().st_size / 1e6:.0f} Mo")


if __name__ == "__main__":
    main()
