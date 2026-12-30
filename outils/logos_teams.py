#!/usr/bin/env python3
"""Logo d'une team (page teams.html) : recadre, met sur fond de nuit et réduit à 144 px dans assets/logos-teams/.

    python3 outils/logos_teams.py IINK ~/Images/logo.png --dry-run
    python3 outils/logos_teams.py IINK ~/Images/logo.png

Puis python3 -I site.py. Aucun logo qui reprend un personnage ou un visuel Disney : la page dessine alors un blason au tag.
"""
import argparse
import json
import pathlib
import re

from PIL import Image

RACINE = pathlib.Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "assets/logos-teams"
COTE, NUIT = 144, (26, 20, 51, 255)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tag")
    p.add_argument("image", type=pathlib.Path)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    source = RACINE / "assets/teams.json"
    lignes = source.read_text(encoding="utf-8").split("\n")
    ici = [k for k, l in enumerate(lignes) if l.startswith(f'  {{"tag": {json.dumps(a.tag, ensure_ascii=False)},')]
    if len(ici) != 1:
        raise SystemExit(f"{len(ici)} team(s) avec le tag {a.tag} dans teams.json")
    nom = re.sub(r"[^a-z0-9_]+", "-", a.tag.lower()).strip("-") + ".webp"
    im = Image.open(a.image).convert("RGBA")
    transparent = im.getchannel("A").getextrema()[0] < 255
    if transparent:
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
    marge = 10 if transparent else 0                      # un logo détouré respire dans son cadre, un logo plein le remplit
    im.thumbnail((COTE - 2 * marge,) * 2, Image.LANCZOS)
    fond = NUIT if transparent else im.getpixel((0, 0))
    carre = Image.new("RGBA", (COTE, COTE), fond)
    carre.alpha_composite(im, ((COTE - im.width) // 2, (COTE - im.height) // 2))
    print(f"{a.tag} : {a.image.name} → assets/logos-teams/{nom}{' (simulation)' if a.dry_run else ''}")
    if a.dry_run:
        return
    DOSSIER.mkdir(exist_ok=True)
    carre.convert("RGB").save(DOSSIER / nom, quality=86, method=6)
    t = json.loads(lignes[ici[0]].strip().rstrip(","))
    t["logo"] = nom
    lignes[ici[0]] = "  " + json.dumps(t, ensure_ascii=False) + ("," if lignes[ici[0]].endswith(",") else "")
    source.write_text("\n".join(lignes), encoding="utf-8")


if __name__ == "__main__":
    main()
