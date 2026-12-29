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
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CACHE = RACINE / "assets" / "cache"
SORTIE = RACINE / "docs" / "cartes.json"
COMPLEMENTS = RACINE / "assets" / "complements.json"           # promos et liens que LorcanaJSON n'a pas encore
MAL_IMPRIMEES = RACINE / "assets" / "mal-imprimees.json"        # cartes françaises dont le texte en carton change le jeu
SOURCES = {
    "fr.json": "https://lorcanajson.org/files/current/fr/allCards.json",
    "en.json": "https://lorcanajson.org/files/current/en/allCards.json",
    "prix.json": "https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_19.json",
}
UA = {"User-Agent": "Mozilla/5.0 (mini-site de fan, donnees.py)"}
AGE_MAX = 20 * 3600
IMAGES = "https://api.lorcana.ravensburger.com/images/"       # préfixe commun, retiré pour alléger
SPECIALES = {"Enchantée", "Épique", "Iconique", "Spécial"}    # versions alternatives : jamais l'image par défaut
ASIE = {"ja": "en japonais", "zh": "en chinois"}              # promos imprimées seulement dans ces langues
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


def mots_cles(c: dict) -> list:
    """Mots-clés de la carte. « Alter Duo », « Alter universel »… comptent comme Alter."""
    mots = [a["keyword"] for a in c.get("abilities") or [] if a.get("keyword")]
    return sorted({"Alter" if m.startswith("Alter") else m for m in mots})


def questions(versions: list) -> list:
    """Questions et réponses de règles, sans doublon entre les impressions : [[question, réponse], …]."""
    trouvees = []
    for brut in dict.fromkeys(q for v in versions for q in v.get("clarifications") or []):
        q, *rep = re.split(r"\n\s*[AR]\s*:\s*", re.sub(r"^Q\s*:\s*", "", texte(brut)), maxsplit=1)
        trouvees.append([" ".join(q.split()), " ".join(rep[0].split()) if rep else ""])
    return trouvees


def errata(versions: list) -> list:
    """Garde l'ancien et le nouveau texte, sans la formule de politesse."""
    bruts = dict.fromkeys(x for v in versions for x in v.get("errata") or [])
    return [x[max(x.find("Ancien"), 0):].replace("\\", "").strip() for x in map(texte, bruts)]


def bannie(versions: list) -> dict:
    """Formats où la carte est bannie aujourd'hui, avec la date. Une carte sortie par rotation n'est pas « bannie »."""
    return {f: x["bannedSinceDate"] for v in versions for f, x in v["allowedInFormats"].items()
            if f in ("Core", "Infinity") and x.get("bannedSinceDate") and not x["allowed"] and not x.get("allowedUntilDate")}


def prix(p: dict | None, suffixe: str = "") -> float | None:
    """Tendance Cardmarket. 0 ou null veut dire « pas de vente connue », pas « gratuit »."""
    tendance, moyenne, offre = ((p or {}).get(k + suffixe) or None for k in ("trend", "avg30", "low"))
    if tendance and moyenne and offre and tendance < offre / 10 and tendance < moyenne / 10:
        return min(moyenne, offre)                           # tendance absurde (Anna 17/P2 : 0,02 € pour une offre à 10,25 €)
    return tendance or moyenne


def prix_brillante(p: dict | None) -> float | None:
    """Le plus bas entre l'offre la moins chère et la moyenne des ventes sur 30 jours.

    La tendance s'emballe sur une carte peu vendue (Mickey iconique, 29/12/2026 : 7 433 € pour une offre à 1 300 €).
    Elle ne sert plus que si les deux autres chiffres manquent."""
    connus = [x for x in ((p or {}).get("low-foil"), (p or {}).get("avg30-foil")) if x]
    return min(connus) if connus else prix(p, "-foil")


def completer(fr: list, en: list, plus: dict) -> None:
    """Ajoute à fr et en les promos absentes de LorcanaJSON, et le produit Cardmarket qui manque à certaines cartes."""
    ids = {c["id"] for c in fr + en}
    def asiatique(langue):                                    # un même numéro peut exister en japonais et en chinois (25/P1)
        return langue.lower() if langue.lower() in ASIE else ""
    codes = {(c["promoGrouping"], c["number"], asiatique((c["fullIdentifier"].split(" • ") + [""])[1])) for c in fr + en if c.get("promoGrouping")}
    bases = {"fr": {c["id"]: c for c in fr}, "en": {c["id"]: c for c in en}}
    normales = [c for c in en if c["number"] and not c.get("promoGrouping")]
    par_nom = {cle(c["fullName"]): c["id"] for c in sorted(normales, key=ordre, reverse=True)}   # la dernière écrite gagne : la version normale
    inutiles = []
    for p in plus["promos"]:
        if p["id"] in ids or (p["promo"], p["num"], asiatique(p["langue"])) in codes:
            inutiles.append(f'{p["num"]}/{p["promo"]}')
            continue
        numero = par_nom.get(cle(p["carte"]))
        if numero is None:
            raise SystemExit(f'complements.json : carte inconnue « {p["carte"]} »')
        lien = "https://www.cardmarket.com/fr/Lorcana/Products/Search?" + urllib.parse.urlencode({"searchString": p["carte"].replace(" - ", " ")})
        for langue, cartes in (("en", en), ("fr", fr)):
            if langue == "fr" and p["langue"] != "fr":
                continue
            base = bases[langue][numero]
            neuve = base | {
                "id": p["id"], "number": p["num"], "setCode": p["set"], "rarity": "Special", "promoGrouping": p["promo"],
                "fullIdentifier": f'{p["num"]}/{p["promo"]}', "foilTypes": ["Promo"] if p["brillante"] else ["None"],
                "images": {"full": p["img"], "thumbnail": p["mini"]} if "img" in p else {k: base["images"][k] for k in ("full", "thumbnail")},
                "externalLinks": {"cardmarketId": p["cardmarket"], "cardmarketUrl": lien},
            }
            if "img" not in p:
                neuve["sansVisuel"] = True
            if p["langue"] in ASIE:
                neuve["langueVo"] = ASIE[p["langue"]]
            cartes.append(neuve)
    for c in fr + en:
        if (produit := plus["liens"].get(str(c["id"]))) and not c["externalLinks"].get("cardmarketId"):
            c["externalLinks"]["cardmarketId"] = produit
    print(f'compléments : {len(plus["promos"]) - len(inutiles)} promos ajoutées' + (f', déjà dans LorcanaJSON, à retirer de complements.json : {", ".join(inutiles)}' if inutiles else ""))


def impression(c: dict, guide: dict) -> dict:
    liens, p = c["externalLinks"], guide.get(c["externalLinks"].get("cardmarketId"))
    i = {
        "id": c["id"], "set": c["setCode"], "num": c["number"], "rarete": c["rarity"].replace("Special", "Spécial"),
        "img": c["images"]["full"].removeprefix(IMAGES),
        "mini": c["images"]["thumbnail"].removeprefix(IMAGES),
        "prix": prix(p), "foil": prix_brillante(p), "cm": liens.get("cardmarketUrl"),
    }
    # Champs rares : masque (en blanc, les zones qui brillent), brillante (pas de version normale), code de la série promo
    if "foilMask" in c["images"]:
        i["masque"] = c["images"]["foilMask"].removeprefix(IMAGES)
    if c.get("foilTypes") and "None" not in c["foilTypes"]:
        if i["foil"]:                                        # brillante seulement : le prix « normal » de Cardmarket ne veut rien dire
            i["prix"] = None
            i["cote"] = [p.get("low-foil") or None, p.get("avg30-foil") or None]   # offre la moins chère, moyenne sur 30 jours
            if not prix(p, "-foil"):                         # jamais vendue : une offre seule (125 000 €) n'est pas un prix
                i["foil"] = None
        i["brillante"] = True
    elif c.get("foilTypes") == ["None"] and not prix(p, "-foil"):
        i["foil"] = None                                     # n'existe pas en brillant : une offre jamais vendue est une erreur de vendeur
    if c.get("promoGrouping"):
        i["promo"] = c["promoGrouping"]
    if c.get("sansVisuel"):
        i["sansVisuel"] = True                               # l'image est celle de la version normale
    return i


def ordre(c: dict) -> tuple:
    """Version normale d'abord, puis la plus récente."""
    return (c["rarity"] in SPECIALES, not c["setCode"].isdigit(), -int(c["setCode"].lstrip("Q")), c["number"])


def regrouper(fr: list, en: list, guide: dict) -> list:
    noms_en = {c["id"]: c["fullName"] for c in en}
    groupes = collections.defaultdict(list)
    for c in fr:
        groupes[cle(noms_en.get(c["id"], c["fullName"]))].append(c)
    # Promos jamais imprimées en français (C1, C2, D23…) : ajoutées à la carte française, sans compter dans son prix
    connues, anglaises = {c["id"] for c in fr}, collections.defaultdict(list)
    for c in en:
        if c["id"] not in connues:
            anglaises[cle(c["fullName"]).replace("vaiana", "moana")].append(impression(c, guide) | {"vo": c.get("langueVo", True)})
    partages = collections.Counter(c["fullName"] for c in (v[0] for v in groupes.values()))
    cartes = []
    for k, versions in groupes.items():
        versions.sort(key=ordre)
        c = versions[0]
        imp = [impression(v, guide) for v in versions]
        # Prix de la carte (budget des decks) : une version normale aussi vendue en brillant y garde sa tendance,
        # sinon une brillante abîmée à quelques centimes ferait baisser le prix des decks
        connus = [x for v, i in zip(versions, imp)
                  for x in (i["prix"], i["foil"] if i.get("brillante") else prix(guide.get(v["externalLinks"].get("cardmarketId")), "-foil")) if x]
        imp += sorted(anglaises.pop(k, []), key=lambda i: (i.get("promo", ""), i["num"] or 0))
        cartes.append({
            "cle": k, "nom": c["fullName"], "en": noms_en.get(c["id"], c["fullName"]),
            "cout": c["cost"], "encres": [x for x in c["color"].split("-") if x], "encrable": c["inkwell"],
            "type": c["type"], "sous": c.get("subtypes") or [], "univers": c.get("story") or "",
            "force": c.get("strength"), "volonte": c.get("willpower"), "lore": c.get("lore"), "depl": c.get("moveCost"),
            "texte": texte(c["fullText"]), "mots": mots_cles(c), "max": next((v["maxCopiesInDeck"] or 99 for v in versions if "maxCopiesInDeck" in v), 4),   # null : sans limite
           
            "core": any(v["allowedInFormats"]["Core"]["allowed"] for v in versions),
            "prix": min(connus) if connus else None, "imp": imp,
        })
        if partages[c["fullName"]] > 1:
            cartes[-1]["homonyme"] = True               # deux cartes ont ce nom français : l'écrire en anglais dans un deck
        # Champs rares : présents seulement s'ils servent, pour garder un fichier léger
        for champ, valeur in (("faq", questions(versions)), ("errata", errata(versions)), ("ban", bannie(versions))):
            if valeur:
                cartes[-1][champ] = valeur
    if anglaises:
        print(f"cartes sans version française, ignorées : {', '.join(sorted(anglaises))}")
    return sorted(cartes, key=lambda c: (c["cout"], cle(c["nom"])))


def signaler(cartes: list, brut: dict) -> None:
    """Ajoute à chaque carte mal imprimée le champ « imprime » : versions touchées, texte en carton, bon texte, conséquence."""
    par_numero = {(i["set"], i["num"]): (c, i["id"]) for c in cartes for i in c["imp"] if not i.get("promo")}
    commun = {k: v for k, v in brut["rempart"].items() if k != "cartes"} | {"groupe": "rempart"}
    for x in [commun | c for c in brut["rempart"]["cartes"]] + brut["cartes"]:
        trouvees = [par_numero.get((x["set"], n)) for n in (x["num"], *x.get("aussi", []))]
        if None in trouvees or len({c["cle"] for c, _ in trouvees}) > 1:
            raise SystemExit(f'mal-imprimees.json : carte inconnue ou mélangée, n° {x["num"]} du chapitre {x["set"]}')
        c = trouvees[0][0]
        c.setdefault("imprime", []).append({"ids": [i for _, i in trouvees]} | {k: x[k] for k in ("imprime", "lire", "effet", "statut", "preuve", "groupe") if k in x})


def totaux(cartes: list) -> dict:
    """Le « 204 » de « 82/204 », tel qu'il est imprimé sur les cartes de chaque chapitre ou quête (promos à part)."""
    vus = {}
    for c in cartes:
        if m := re.match(r"\d+[a-z]?/(\d+)\b", c.get("fullIdentifier", "")):
            vus.setdefault(c["setCode"], collections.Counter())[int(m[1])] += 1
    return {k: v.most_common(1)[0][0] for k, v in vus.items()}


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
    completer(fr["cards"], en["cards"], json.loads(COMPLEMENTS.read_text(encoding="utf-8")))
    cartes = regrouper(fr["cards"], en["cards"], {x["idProduct"]: x for x in guide["priceGuides"]})
    signaler(cartes, json.loads(MAL_IMPRIMEES.read_text(encoding="utf-8")))
    sortie = {
        "cartes_du": fr["metadata"]["generatedOn"][:10], "prix_du": guide["createdAt"][:10],
        "fait_le": datetime.date.today().isoformat(), "images": IMAGES,
        "sets": {k: v["name"] for k, v in fr["sets"].items() if any(c["setCode"] == k for c in fr["cards"])},
        "totaux": totaux(fr["cards"]),
        "chapitres": [{"code": k, "nom": v["name"], "avant": v.get("prereleaseDate"), "sortie": v["releaseDate"], "core": v["allowedInFormats"]["Core"]["allowed"]}
                      for k, v in fr["sets"].items() if k.isdigit() and v.get("releaseDate")],
        "cartes": cartes,
    }
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sans = sum(c["prix"] is None for c in cartes)
    print(f"ok : {len(cartes)} cartes ({len(fr['cards'])} impressions), {sans} sans prix, {SORTIE.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
