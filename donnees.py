#!/usr/bin/env python3
"""Télécharge les cartes (LorcanaJSON) et les prix (Cardmarket), puis écrit docs/cartes.json.

Usage : python3 -I donnees.py [--dry-run] [--forcer]
  --dry-run  dit ce qui serait téléchargé et écrit, sans rien faire
  --forcer   retélécharge même si le cache a moins de 20 h

Les fichiers bruts restent dans assets/cache/ (hors git). Le fichier final regroupe toutes
les impressions d'une même carte (rééditions, enchantées, promos) sous une seule entrée.
"""
import argparse
import collections
import datetime
import json
import os
import time
import unicodedata
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CACHE = RACINE / "assets" / "cache"
SORTIE = RACINE / "docs" / "cartes.json"
SOURCES = {
    "fr.json": "https://lorcanajson.org/files/current/fr/allCards.json",
    "en.json": "https://lorcanajson.org/files/current/en/allCards.json",
    "prix.json": "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_19.json",
}
UA = {"User-Agent": "Mozilla/5.0 (mini-site de fan, donnees.py)"}
AGE_MAX = 20 * 3600
IMAGES = "https://api.lorcana.ravensburger.com/images/"       # préfixe commun, retiré pour alléger
SPECIALES = {"Enchantée", "Épique", "Iconique", "Spécial"}    # versions alternatives : jamais l'image par défaut
SYMBOLES = {"⬡": "encre", "¤": "force", "⛉": "volonté", "◊": "Lore"}


def a_jour(f: Path) -> bool:
    return f.exists() and time.time() - f.stat().st_mtime < AGE_MAX


def telecharger(url: str, cible: Path) -> None:
    """Écrit dans un fichier temporaire puis renomme : une coupure ne laisse pas de fichier tronqué."""
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        contenu = r.read()
    json.loads(contenu)                                       # refuse une page d'erreur HTML
    tmp = cible.with_suffix(".tmp")
    tmp.write_bytes(contenu)
    os.replace(tmp, cible)


def cle(nom: str) -> str:
    """« Tod – Clever Fox » et « Tod - Clever Fox » donnent la même clé."""
    plat = unicodedata.normalize("NFD", nom.casefold())
    return "".join(c for c in plat if c.isalnum())


def texte(brut: str) -> str:
    for symbole, mot in SYMBOLES.items():
        brut = brut.replace(symbole, mot)
    return brut


def prix(p: dict | None, suffixe: str = "") -> float | None:
    """Tendance Cardmarket. 0 ou null veut dire « pas de vente connue », pas « gratuit »."""
    return (p or {}).get(f"trend{suffixe}") or (p or {}).get(f"avg30{suffixe}") or None


def impression(c: dict, guide: dict) -> dict:
    liens, p = c["externalLinks"], guide.get(c["externalLinks"].get("cardmarketId"))
    return {
        "id": c["id"], "set": c["setCode"], "num": c["number"], "rarete": c["rarity"],
        "img": c["images"]["full"].removeprefix(IMAGES),
        "mini": c["images"]["thumbnail"].removeprefix(IMAGES),
        "prix": prix(p), "foil": prix(p, "-foil"), "cm": liens.get("cardmarketUrl"),
    }


def ordre(c: dict) -> tuple:
    """Version normale d'abord, puis la plus récente."""
    return (c["rarity"] in SPECIALES, not c["setCode"].isdigit(), -int(c["setCode"].lstrip("Q")), c["number"])


def regrouper(fr: list, en: list, guide: dict) -> list:
    noms_en = {c["id"]: c["fullName"] for c in en}
    groupes = collections.defaultdict(list)
    for c in fr:
        groupes[cle(noms_en.get(c["id"], c["fullName"]))].append(c)
    cartes = []
    for k, versions in groupes.items():
        versions.sort(key=ordre)
        c = versions[0]
        imp = [impression(v, guide) for v in versions]
        connus = [x for i in imp for x in (i["prix"], i["foil"]) if x]
        cartes.append({
            "cle": k, "nom": c["fullName"], "en": noms_en.get(c["id"], c["fullName"]),
            "cout": c["cost"], "encres": [x for x in c["color"].split("-") if x], "encrable": c["inkwell"],
            "type": c["type"], "sous": c.get("subtypes") or [], "univers": c.get("story") or "",
            "force": c.get("strength"), "volonte": c.get("willpower"), "lore": c.get("lore"), "depl": c.get("moveCost"),
            "texte": texte(c["fullText"]), "max": next((v["maxCopiesInDeck"] or 99 for v in versions if "maxCopiesInDeck" in v), 4),   # null : sans limite
           
            "core": any(v["allowedInFormats"]["Core"]["allowed"] for v in versions),
            "prix": min(connus) if connus else None, "imp": imp,
        })
    return sorted(cartes, key=lambda c: (c["cout"], cle(c["nom"])))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--forcer", action="store_true")
    a = p.parse_args()

    a_faire = {n: u for n, u in SOURCES.items() if a.forcer or not a_jour(CACHE / n)}
    for n in SOURCES:
        print(f"{n} : " + (f"téléchargement de {SOURCES[n]}" if n in a_faire else "cache récent, gardé"))
    if a.dry_run:
        print("écriture : docs/cartes.json\n(simulation : rien n'a été téléchargé ni écrit)")
        return
    CACHE.mkdir(parents=True, exist_ok=True)
    for n, u in a_faire.items():
        telecharger(u, CACHE / n)

    fr, en, guide = (json.loads((CACHE / n).read_text(encoding="utf-8")) for n in SOURCES)
    cartes = regrouper(fr["cards"], en["cards"], {x["idProduct"]: x for x in guide["priceGuides"]})
    sortie = {
        "cartes_du": fr["metadata"]["generatedOn"][:10], "prix_du": guide["createdAt"][:10],
        "fait_le": datetime.date.today().isoformat(), "images": IMAGES,
        "sets": {k: v["name"] for k, v in fr["sets"].items() if any(c["setCode"] == k for c in fr["cards"])},
        "cartes": cartes,
    }
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sans = sum(c["prix"] is None for c in cartes)
    print(f"ok : {len(cartes)} cartes ({len(fr['cards'])} impressions), {sans} sans prix, {SORTIE.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
