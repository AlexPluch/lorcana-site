#!/usr/bin/env python3
"""Image affichée quand on partage un lien du site (Discord, messageries) : assets/icones/partage.jpg, 1200 × 630.

    python3 visuel_partage.py --dry-run   # dit ce qui serait fabriqué
    python3 visuel_partage.py             # la fabrique (Chrome, par rendu.mjs), puis lancer site.py
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import strips as S

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "assets/icones/partage.jpg"


def page() -> str:
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    esprits = "".join(f'<g transform="translate({150 + 180 * i} 500) scale(1.5)">{S.esprit(q, "e-" + q, [("", h)], b)}</g>' for i, (q, h, b) in enumerate((
        ("aurore", "doux", (True, False)), ("mirage", "malin", (False, False)), ("zephyrine", "clin", (False, True)),
        ("flammeche", "colere", (False, False)), ("ondin", "fier", (False, False)), ("boulon", "fier", (False, False)))))
    return f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police});font-weight:700}}body{{margin:0}}text{{font-family:Manjari;font-weight:700}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630"><defs>{S.FILTRES}
<linearGradient id="fond" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b1a45"/><stop offset="1" stop-color="#7a2a48"/></linearGradient>
<linearGradient id="bois" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#8a5631"/></linearGradient></defs>
<rect width="1200" height="630" fill="url(#fond)"/><ellipse cx="600" cy="600" rx="720" ry="258" fill="#f3dcc0"/><rect y="566" width="1200" height="64" fill="url(#bois)"/>
{S.signature(600, 160, 130, "#ffe9a8", nom_long=True)}
<text x="600" y="232" text-anchor="middle" font-size="44" fill="#fffaf0">Disney Lorcana en français</text>
<text x="600" y="284" text-anchor="middle" font-size="30" fill="#e9d9ef">Decks, méta, règles et cartes</text>
{esprits}<text x="600" y="608" text-anchor="middle" font-size="22" fill="#fffaf0">19lore.fr · site de fan gratuit et non officiel</text></svg>
<script>document.fonts.load("700 20px Manjari"); window.rendu = () => {{}};</script>'''


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true", help="n'écrit rien")
    print(f"{SORTIE.relative_to(ICI)} : 1200 × 630")
    if a.parse_args().dry_run:
        return
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "page.html").write_text(page(), encoding="utf-8")
        subprocess.run(["node", ICI / "rendu.mjs", d / "page.html", d, "1200", "630", "1", "1"], check=True, timeout=60)
        SORTIE.write_bytes((d / "0000.jpg").read_bytes())
    print(f"ok : {SORTIE.stat().st_size / 1e3:.0f} ko")


if __name__ == "__main__":
    main()
