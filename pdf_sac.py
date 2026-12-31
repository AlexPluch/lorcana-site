#!/usr/bin/env python3
"""Checklist de tournoi en PDF, une page A4 à imprimer : assets/sac.json → assets/checklist/19lore-checklist-tournoi.pdf.

    python3 pdf_sac.py --dry-run   # dit ce qui serait fabriqué
    python3 pdf_sac.py             # la fabrique (Chrome), puis lancer site.py
"""
import argparse
import hashlib
import html
import json
import re
import subprocess
import tempfile
from pathlib import Path

import strips as S

ICI = Path(__file__).resolve().parent
SOURCE = ICI / "assets/sac.json"
SORTIE = ICI / "assets/checklist/19lore-checklist-tournoi.pdf"
G = S.gardiens
ENCRES = ("Ambre", "Améthyste", "Émeraude", "Rubis", "Saphir", "Acier")
COULEURS = ("Améthyste", "Émeraude", "Rubis")                 # une encre par groupe d'objets


def e(t: str) -> str:
    """Texte échappé, avec les espaces insécables du français."""
    return re.sub(r" ([:;!?»])", "\u00a0\\1", html.escape(t))


def groupe(g: dict, encre: str) -> str:
    objets = "".join(f'<li><i></i><div><b>{e(x["nom"])}</b>{f"<small>{e(x["detail"])}</small>" if x["detail"] else ""}</div></li>' for x in g["objets"])
    return f'<section style="--c:{G.TEINTES[encre][1]}"><h2>{e(g["nom"])}</h2><ul>{objets}</ul></section>'


def page(groupes: list) -> str:
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    blocs = [groupe(g, c) for g, c in zip(groupes, COULEURS, strict=True)]
    bande = "".join(f'<i style="background:{G.TEINTES[q][1]}"></i>' for q in ENCRES)
    libres = '<li><i></i><div class="ligne"></div></li>' * 6
    return f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Checklist de tournoi Disney Lorcana, 19 Lore</title><style>
@font-face {{ font-family: Manjari; src: url({police}); font-weight: 700; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; width: 210mm; height: 296.5mm; overflow: hidden; display: flex; flex-direction: column; font: 11.5pt/1.35 Ubuntu, "Segoe UI", sans-serif; color: #221c35; }}
h1, h2, header p, .marque {{ font-family: Manjari; font-weight: 700; margin: 0; }}
header {{ display: flex; align-items: center; gap: 8mm; height: 44mm; padding: 0 15mm; background: linear-gradient(105deg, #17112e 20%, #43204f 75%, #6b2a55); color: #fff1d2; }}
header svg {{ width: 27mm; height: 27mm; flex: none; }} h1 {{ font-size: 28pt; line-height: 1.1; padding-top: 2mm; }} header p {{ font-size: 13pt; color: #f1cf7a; }}
.bande {{ display: flex; height: 2mm; }} .bande i {{ flex: 1; }}
main {{ flex: 1; padding: 8mm 15mm 0; display: flex; flex-direction: column; gap: 7mm; }}
.champs {{ display: flex; gap: 6mm; color: #5e5672; }} .champs span {{ flex: 1; display: flex; gap: 2mm; align-items: end; white-space: nowrap; }} .champs span:first-child {{ flex: 2; }} .champs span::after {{ content: ""; flex: 1; border-bottom: .3mm solid #b8862a; }}
.colonnes {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 11mm; }} .colonnes > div {{ display: grid; gap: 7mm; align-content: start; }}
h2 {{ font-size: 16pt; line-height: 1.2; color: var(--c); border-bottom: .5mm solid var(--c); padding-bottom: .5mm; margin-bottom: 3mm; }}
ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 3.4mm; }} li {{ display: flex; gap: 3mm; }} li i {{ flex: none; width: 5mm; height: 5mm; border: .5mm solid var(--c); border-radius: 1mm; }}
b {{ font-weight: 600; display: block; }} small {{ display: block; font-size: 9.5pt; color: #5e5672; }}
.libres ul {{ grid-template-columns: repeat(3, 1fr); gap: 6mm; }} .ligne {{ flex: 1; border-bottom: .3mm solid #b8862a; }}
.pause {{ border: .4mm solid #c9a35a; border-radius: 3mm; background: #fffaf0; padding: 4mm 5mm; }} .pause h2 {{ border: 0; margin: 0 0 1mm; padding: 0; font-size: 13pt; }} .pause p {{ margin: 0; }}
footer {{ display: flex; justify-content: space-between; align-items: center; padding: 0 15mm 8mm; font-size: 9pt; color: #5e5672; }} footer a {{ color: #8d2d4b; font-weight: 600; text-decoration: none; }}
</style></head><body>
<header><svg viewBox="0 0 32 32">{S.LOGO}</svg><div><h1>Ma checklist de tournoi</h1><p>19 Lore, Disney Lorcana en français</p></div></header>
<div class="bande">{bande}</div>
<main><div class="champs"><span>Tournoi</span><span>Date</span><span>Première ronde</span></div>
<div class="colonnes"><div>{blocs[0]}</div><div>{"".join(blocs[1:])}</div></div>
<section class="libres" style="--c:#8a6420"><h2>À ajouter</h2><ul>{libres}</ul></section>
<section class="pause" style="--c:#43204f"><h2>Entre deux rondes</h2><p>Bois quelques gorgées. Mange un peu, loin des tables. Marche cinq minutes sans t'éloigner des annonces. Relis ton antisèche, puis range-la avant le match.</p></section></main>
<footer><a href="https://19lore.fr/se-preparer.html">19lore.fr/se-preparer.html</a><span>Site de fan gratuit et non officiel</span></footer>
</body></html>'''


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true", help="n'écrit rien")
    simulation = a.parse_args().dry_run
    brut = SOURCE.read_bytes()
    groupes = json.loads(brut)["groupes"]
    texte = page(groupes)
    print(f"{SORTIE.relative_to(ICI)} : A4, {sum(len(g['objets']) for g in groupes)} objets")
    if simulation:
        print("(simulation : rien n'a été écrit)")
        return
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "sac.html").write_text(texte, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", f"--user-data-dir={d}/profil", "--no-first-run", "--allow-file-access-from-files", "--no-pdf-header-footer",
                        f"--print-to-pdf={d}/sac.pdf", (d / "sac.html").as_uri()], check=True, capture_output=True, timeout=60)
        pdf = (d / "sac.pdf").read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b", pdf))
    if not pdf.startswith(b"%PDF") or pages != 1:
        raise SystemExit(f"PDF refusé : {pages} page(s) au lieu d'une. Raccourcir assets/sac.json ou la mise en page.")
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_bytes(pdf)
    (SORTIE.parent / "empreinte.txt").write_text(hashlib.sha256(brut).hexdigest()[:8] + "\n", encoding="utf-8")
    print(f"ok : {len(pdf) // 1024} Ko. Lancer ensuite python3 -I site.py")


if __name__ == "__main__":
    main()
