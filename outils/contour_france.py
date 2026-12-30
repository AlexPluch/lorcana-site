"""Contour des régions pour la carte des boutiques : GeoJSON → assets/france.json (tracés SVG).

    python3 -I outils/contour_france.py regions-version-simplifiee.geojson --dry-run

Source : https://github.com/gregoiredavid/france-geojson (tracés IGN Admin Express 2018, noms INSEE).
À relancer seulement si les régions changent. La projection est écrite dans le fichier : site.py place les boutiques avec.
"""
import argparse
import json
import math
from pathlib import Path

SORTIE = Path(__file__).resolve().parent.parent / "assets" / "france.json"
OUEST, NORD, ECHELLE = -5.4, 51.45, 95                         # degrés, degrés, unités par degré de latitude
KX = round(ECHELLE * math.cos(math.radians(46.6)), 4)          # un degré de longitude est plus court qu'un degré de latitude


def trace(anneau: list) -> str:
    pts = []
    for lng, lat in anneau:
        p = (round((lng - OUEST) * KX * 10), round((NORD - lat) * ECHELLE * 10))      # en dixièmes : les frontières communes restent jointives
        if not pts or p != pts[-1]:
            pts.append(p)
    if len(pts) < 5:
        return ""
    n = lambda v: f"{v / 10:g}"
    return f"M{n(pts[0][0])} {n(pts[0][1])}l" + " ".join(f"{n(b[0] - a[0])} {n(b[1] - a[1])}" for a, b in zip(pts, pts[1:-1])) + "z"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("geojson", type=Path)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    regions = {}
    for f in json.loads(a.geojson.read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        regions[f["properties"]["nom"]] = "".join(trace(r) for poly in polys for r in poly)
    if len(regions) != 13:
        raise SystemExit(f"13 régions attendues, {len(regions)} trouvées : rien n'a été écrit.")
    texte = json.dumps({"source": "IGN Admin Express 2018, via github.com/gregoiredavid/france-geojson", "ouest": OUEST, "nord": NORD, "kx": KX, "ky": ECHELLE,
                        "largeur": 1000, "hauteur": 975, "regions": dict(sorted(regions.items()))}, ensure_ascii=False, indent=1) + "\n"
    print(f"{len(regions)} régions, {len(texte) // 1024} Ko")
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    SORTIE.write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    main()
