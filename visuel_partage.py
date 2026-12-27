#!/usr/bin/env python3
"""Images affichées quand on partage un lien du site (Discord, messageries) : assets/icones/partage.jpg et une par deck, partage-<nom>.jpg, 1200 × 630.

    python3 visuel_partage.py --dry-run   # dit ce qui serait fabriqué
    python3 visuel_partage.py             # la fabrique (Chrome, par rendu.mjs), puis lancer site.py
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import strips as S

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "assets/icones"
# nom du fichier : titre, sous-titre, esprits (un par encre du deck) ; mêmes noms que PARTAGES dans site.py
DECKS = {
    "leviathan": ("Leviathan Retro", "Rubis / Émeraude", ("flammeche", "zephyrine")),
    "detectives": ("Detectives", "Ambre / Saphir", ("aurore", "ondin")),
    "circle": ("Circle of Life", "Ambre / Émeraude", ("aurore", "zephyrine")),
    "evasif": ("Émeraude/Acier", "Évasif", ("zephyrine", "boulon")),
    "amethyste-acier": ("Améthyste/Acier", "Milieu de gamme", ("mirage", "boulon")),
    "ambre-amethyste": ("Ambre/Améthyste", "Milieu de gamme", ("aurore", "mirage")),
    "retro": ("Rétro vert-violet", "Émeraude / Améthyste", ("zephyrine", "mirage")),
    "princesses": ("Princesses aggro", "Ambre / Émeraude", ("aurore", "zephyrine")),
    "tier-list": ("Tier list", "Les meilleurs decks du chapitre", ("aurore", "mirage", "zephyrine", "flammeche", "ondin", "boulon")),
}
FOND = {"aurore": "#f2aa3d", "mirage": "#5a2c91", "zephyrine": "#1f6e45", "flammeche": "#c43d24", "ondin": "#1f5a99", "boulon": "#55616d"}
HUMEURS = {"aurore": "doux", "mirage": "malin", "zephyrine": "clin", "flammeche": "colere", "ondin": "fier", "boulon": "fier"}


def page(nom: str = "") -> str:
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    esprits = "".join(f'<g transform="translate({150 + 180 * i} 500) scale(1.5)">{S.esprit(q, "e-" + q, [("", h)], b)}</g>' for i, (q, h, b) in enumerate((
        ("aurore", "doux", (True, False)), ("mirage", "malin", (False, False)), ("zephyrine", "clin", (False, True)),
        ("flammeche", "colere", (False, False)), ("ondin", "fier", (False, False)), ("boulon", "fier", (False, False)))))
    haut = f'''{S.signature(600, 160, 130, "#ffe9a8", nom_long=True)}
<text x="600" y="232" text-anchor="middle" font-size="44" fill="#fffaf0">Disney Lorcana en français</text>
<text x="600" y="284" text-anchor="middle" font-size="30" fill="#e9d9ef">Decks, méta, règles et cartes</text>'''
    if nom:
        titre, sous, qui = DECKS[nom]
        pas, taille = (180, 1.5) if len(qui) > 2 else (300, 1.9)
        esprits = "".join(f'<g transform="translate({600 + pas * (i - (len(qui) - 1) / 2):.0f} {500 if len(qui) > 2 else 478}) scale({taille})">{S.esprit(q, "e-" + q, [("", HUMEURS[q])])}</g>' for i, q in enumerate(qui))
        haut = f'''{S.signature(600, 78, 44, "#ffe9a8")}
<text x="600" y="192" text-anchor="middle" font-size="98" fill="#fffaf0">{titre}</text>
<text x="600" y="256" text-anchor="middle" font-size="40" fill="#e9d9ef">{"Disney Lorcana : " + sous.lower() if nom == "tier-list" else "Guide Disney Lorcana, " + sous}</text>'''
    sol = '<rect width="1200" height="630" fill="url(#fond)"/><ellipse cx="600" cy="600" rx="720" ry="258" fill="#f3dcc0"/><rect y="566" width="1200" height="64" fill="url(#bois)"/>'
    if nom and len(DECKS[nom][2]) == 2:                         # un deck : ses deux encres sous ses deux esprits
        a, b = (FOND[q] for q in DECKS[nom][2])
        sol = f'<rect width="1200" height="630" fill="#1b0f1c"/><path d="M0 300H620L580 572H0z" fill="{a}"/><path d="M620 300H1200V572H580z" fill="{b}"/>'
    return f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police});font-weight:700}}body{{margin:0}}text{{font-family:Manjari;font-weight:700}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630"><defs>{S.FILTRES}
<linearGradient id="fond" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b1a45"/><stop offset="1" stop-color="#7a2a48"/></linearGradient>
<linearGradient id="bois" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#8a5631"/></linearGradient></defs>
{sol}
{haut}
{esprits}<text x="600" y="608" text-anchor="middle" font-size="22" fill="#fffaf0">19lore.fr · site de fan gratuit et non officiel</text></svg>
<script>document.fonts.load("700 20px Manjari"); window.rendu = () => {{}};</script>'''


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true", help="n'écrit rien")
    simulation = a.parse_args().dry_run
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for nom in ("", *DECKS):
            sortie = SORTIE / f"partage{'-' + nom if nom else ''}.jpg"
            if simulation:
                print(f"{sortie.relative_to(ICI)} : 1200 × 630")
                continue
            (d / "page.html").write_text(page(nom), encoding="utf-8")
            subprocess.run(["node", ICI / "rendu.mjs", d / "page.html", d, "1200", "630", "1", "1"], check=True, timeout=60, stdout=subprocess.DEVNULL)
            sortie.write_bytes((d / "0000.jpg").read_bytes())
            print(f"ok : {sortie.name}, {sortie.stat().st_size / 1e3:.0f} ko")


if __name__ == "__main__":
    main()
