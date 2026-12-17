"""Relève les tournois Lorcana de la région sur Lorcanahunter et les écrit dans assets/region.json.

    python3 -I tournois.py --dry-run    # affiche sans écrire
    python3 -I tournois.py              # puis : python3 -I site.py

Deux sources publiques : la page des championnats de set (avec coordonnées) et les événements à venir, ville par ville.
On ne copie que la région, pas leur base. Une pause sépare les requêtes.
Une entrée avec "manuel": true (recopiée de la newsletter) est gardée d'une fois sur l'autre.
"""
import argparse
import datetime
import html
import json
import math
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

SORTIE = Path(__file__).resolve().parent / "assets" / "region.json"
BASE = "https://lorcanahunter.com"
NOM = "Alpes et Suisse romande"
CENTRE, RAYON = (46.2, 6.14), 95                               # Genève ; kilomètres
VILLES = ["Annecy", "Sallanches", "Bonneville", "Thonon-les-Bains", "Chambéry", "Orbe"]       # pas « Fribourg » : le site désigne ainsi Freiburg, en Allemagne
PAUSE = 2


def lire(chemin: str) -> str:
    time.sleep(PAUSE)
    demande = urllib.request.Request(BASE + chemin, headers={"User-Agent": "lorcana-site/1.0 (site de fan)"})
    with urllib.request.urlopen(demande, timeout=40) as r:
        return r.read().decode("utf-8")


def propre(t: str) -> str:
    """Retire les balises, les emojis et les espaces en trop."""
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", t)).strip(" -")


def distance(lat: float, lng: float) -> float:
    a, b, c, d = map(math.radians, (*CENTRE, lat, lng))
    return 12742 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))


def championnats() -> list:
    page, trouves = lire("/championships"), []
    lignes = re.findall(r'(?s)<div class="ch-row"(.*?)(?=<div class="ch-row"|</section)', page)
    if not lignes:
        raise SystemExit("La page des championnats a changé de forme : rien n'a été écrit.")
    for x in lignes:
        champ = {k: html.unescape(v) for k, v in re.findall(r'data-(date|city|lat|lng)="([^"]*)"', x)}
        lien = re.search(r"https://tcg\.ravensburgerplay\.com/events/(\d+)", x)
        boutique = re.search(r'(?s)<a href="/tournament[^>]*>(.*?)</a>', x)
        if lien and boutique and champ.get("lat") and distance(float(champ["lat"]), float(champ["lng"])) <= RAYON:
            trouves.append({"id": lien[1], "debut": champ["date"], "nom": "Championnat de set", "boutique": propre(boutique[1]), "ville": champ["city"], "championnat": True})
    return trouves


def en_boutique(ville: str) -> list:
    page, trouves = lire("/future-events?" + urllib.parse.urlencode({"city": ville})), []
    for m in re.finditer(r'(?s)<a href="https://tcg\.ravensburgerplay\.com/events/(\d+)"[^>]*>(.*?)</a>', page):
        date = re.search(r"(\d\d)/(\d\d)/(\d{4})", m[2])
        nom, boutique = re.search(r"(?s)<h3[^>]*>(.*?)</h3>", m[2]), re.search(r"(?s)/store/[^>]*>(.*?)</span>", m[2])
        fmt = re.search(r"(Core|Infinity) Constructed|Sealed|Draft|Pack Rush", m[2])
        if date and nom and boutique:
            trouves.append({"id": m[1], "debut": f"{date[3]}-{date[2]}-{date[1]}", "nom": propre(nom[1]), "boutique": propre(boutique[1]), "ville": ville,
                            "format": (fmt[1] or fmt[0]) if fmt else ""})
    return trouves


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    aujourdhui = datetime.date.today().isoformat()
    ancien = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {"evenements": []}
    tous = {x["id"]: x for x in ancien["evenements"] if x.get("manuel")}
    for ville in VILLES:
        tous |= {x["id"]: x for x in en_boutique(ville)}
    tous |= {x["id"]: x for x in championnats()}               # en dernier : le nom « Championnat de set » l'emporte
    evenements = sorted((x for x in tous.values() if x["debut"] >= aujourdhui), key=lambda x: (x["debut"], x["ville"]))
    for x in evenements:
        print(x["debut"], x["ville"], "|", x["boutique"], "|", x["nom"])
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    SORTIE.write_text(json.dumps({"nom": NOM, "releve": aujourdhui, "evenements": evenements}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"ok : {len(evenements)} tournois")


if __name__ == "__main__":
    main()
