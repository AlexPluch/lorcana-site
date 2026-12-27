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
# nom du fichier : titre, sous-titre, gardien du deck (gardiens.py) ; mêmes noms que PARTAGES dans site.py
DECKS = {
    "leviathan": ("Leviathan Retro", "Rubis / Émeraude", "abysse"),
    "detectives": ("Detectives", "Ambre / Saphir", "vigie"),
    "circle": ("Circle of Life", "Ambre / Émeraude", "zenith"),
    "evasif": ("Émeraude/Acier", "Évasif", "rafale"),
    "amethyste-acier": ("Améthyste/Acier", "Milieu de gamme", "augure"),
    "ambre-amethyste": ("Ambre/Améthyste", "Milieu de gamme", "muse"),
    "retro": ("Rétro vert-violet", "Émeraude / Améthyste", "chronarque"),
    "princesses": ("Princesses aggro", "Ambre / Émeraude", "regente"),
    "tier-list": ("Tier list", "Les meilleurs decks du chapitre", ""),
}
G = S.gardiens


def rangee(y: float, k: float) -> str:
    """Les huit gardiens côte à côte."""
    return "".join(f'<g transform="translate({88 + 146.5 * i:.0f} {y}) scale({k})">{G.gardien(q, "e-" + q, None, v[5])}</g>' for i, (q, v) in enumerate(G.GARDIENS.items()))


def page(nom: str = "") -> str:
    police = (ICI / "assets/polices/manjari-bold.woff2").as_uri()
    milieu = 'text-anchor="middle"'
    if nom and DECKS[nom][2]:                                   # un deck : son gardien à droite, sur ses deux encres
        titre, sous, qui = DECKS[nom]
        (_, a, ao), (_, b, bo) = (G.TEINTES[x] for x in G.GARDIENS[qui][2])
        fond = (G.nuit("p", 1200, 630, 520, None, .2) + f'<path d="M800 0H1010L930 630H720Z" fill="{a}"/><path d="M1010 0H1200V630H930Z" fill="{b}"/><path d="M800 0L720 630M1010 0L930 630" stroke="{G.OR}" stroke-width="4"/>'
                f'<g transform="translate(965 372) scale(3.15)">{G.gardien(qui, "e", None, G.GARDIENS[qui][5])}</g>')
        n = min(104, int(1180 / len(titre)))
        haut = f'''{S.signature(190, 116, 48, "#ffe9a8")}<text x="64" y="318" font-size="{n}" fill="#fffaf0">{titre}</text>
<text x="66" y="384" font-size="42" fill="#ffe9a8">{sous}</text><text x="66" y="440" font-size="32" fill="#e9d9ef">Le guide Disney Lorcana en français</text>'''
        pied = '<text x="66" y="590" font-size="22" fill="#fffaf0">Site de fan gratuit et non officiel</text>'
    else:
        fond = G.nuit("p", 1200, 630, 500, (600, 1.25), .26) + rangee(492, 1.12)
        if nom:
            haut = f'''{S.signature(600, 84, 46, "#ffe9a8")}<text x="600" y="206" {milieu} font-size="116" fill="#fffaf0">{DECKS[nom][0]}</text><text x="600" y="266" {milieu} font-size="40" fill="#ffe9a8">Disney Lorcana : {DECKS[nom][1].lower()}</text>'''
        else:
            haut = f'''{S.signature(600, 164, 132, "#ffe9a8", nom_long=True)}<text x="600" y="236" {milieu} font-size="46" fill="#fffaf0">Disney Lorcana en français</text><text x="600" y="286" {milieu} font-size="30" fill="#e9d9ef">Decks, méta, règles et cartes</text>'''
        pied = f'<text x="600" y="608" {milieu} font-size="22" fill="#fffaf0">19lore.fr, site de fan gratuit et non officiel</text>'
    return f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Manjari;src:url({police});font-weight:700}}body{{margin:0}}text{{font-family:Manjari;font-weight:700}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630"><defs>{S.FILTRES}</defs>{fond}{haut}{pied}</svg>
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
