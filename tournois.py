"""Relève sur Ravensburger Play Hub les tournois de la page Boutiques (assets/championnats.json) : les championnats de set de France
et de Suisse romande, les avant-premières du prochain chapitre, plus les ligues et petits tournois autour de Genève.

    python3 -I tournois.py --dry-run    # affiche sans écrire
    python3 -I tournois.py              # puis : python3 -I site.py

API publique, sans compte (robots.txt : use=reference). On ne garde que la date, la boutique (nom, ville, région, position), les inscrits,
les places et l'identifiant du lien d'inscription. Une pause sépare les requêtes. La recherche par nom perd quelques championnats d'une page
à l'autre : on cherche « Champ » puis « Set » et on réunit les deux.
"""
import argparse
import concurrent.futures
import datetime
import html
import json
import math
import re
import time
import urllib.parse
import urllib.request
import zoneinfo
from pathlib import Path

CENTRE, RAYON = (46.2, 6.14), 95                               # Genève ; kilomètres
SUISSE = "Suisse romande"
QUALIFICATIFS = {1287230, 1044586, 1241203}                    # championnats suisses annoncés qualificatifs par la newsletter : Play Hub n'a pas de champ pour ça
PAUSE = 2
CHAMPIONNATS = Path(__file__).resolve().parent / "assets" / "championnats.json"
PLAYHUB = "https://api.cloudflare.ravensburgerplay.com/hydraproxy/api/v2/events/"
PHASE = "Participate in the preliminary rounds for the Disney Lorcana Set Champ"     # phase du modèle « championnat de set »

# Région d'après le département : le champ « state » de Play Hub est saisi par chaque boutique
REGIONS = {"Auvergne-Rhône-Alpes": "01 03 07 15 26 38 42 43 63 69 73 74", "Bourgogne-Franche-Comté": "21 25 39 58 70 71 89 90", "Bretagne": "22 29 35 56",
           "Centre-Val de Loire": "18 28 36 37 41 45", "Corse": "20", "Grand Est": "08 10 51 52 54 55 57 67 68 88", "Hauts-de-France": "02 59 60 62 80",
           "Île-de-France": "75 77 78 91 92 93 94 95", "Normandie": "14 27 50 61 76", "Nouvelle-Aquitaine": "16 17 19 23 24 33 40 47 64 79 86 87",
           "Occitanie": "09 11 12 30 31 32 34 46 48 65 66 81 82", "Pays de la Loire": "44 49 53 72 85", "Provence-Alpes-Côte d'Azur": "04 05 06 13 83 84"}
REGION_DE = {d: r for r, ds in REGIONS.items() for d in ds.split()}


def propre(t: str) -> str:
    """Retire les balises, les emojis et les espaces en trop."""
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", t)).strip(" -")


def fiche(s: dict) -> dict:
    """Ce qu'on garde d'une boutique de Play Hub : ni adresse complète, ni courriel."""
    codes = re.findall(r"\b\d{5}\b", s.get("full_address") or "")
    region = REGION_DE.get(codes[-1][:2]) if codes else None
    if not region and s.get("state") in REGIONS:
        region = s["state"]
    if s.get("country") == "CH":
        region = SUISSE
    ville = propre(re.sub(r"\(?\b\d{5}\b\)?", "", s.get("city") or ""))      # « QUIMPER (29000) »
    return {"nom": propre(s["name"]), "ville": "Genève" if ville == "Geneva" else ville.title() if ville.isupper() or ville.islower() else ville, "region": region or "Région non précisée",
            "lat": round(s["latitude"], 4) if s.get("latitude") else None, "lng": round(s["longitude"], 4) if s.get("longitude") else None}


def chercher(**filtres):
    """Tous les tournois Lorcana à venir qui répondent aux filtres, page par page."""
    page = 1
    while page:
        time.sleep(PAUSE)
        q = urllib.parse.urlencode({"game_slug": "disney-lorcana", "display_statuses": "upcoming", "ordering": "start_datetime", "page_size": 100, "page": page} | filtres)
        demande = urllib.request.Request(f"{PLAYHUB}?{q}", headers={"User-Agent": "lorcana-site/1.0 (site de fan)"})
        with urllib.request.urlopen(demande, timeout=40) as r:
            d = json.load(r)
        yield from d["results"]
        page = d.get("next")


def championnat(x: dict) -> bool:
    return any(p.get("phase_description", "").startswith(PHASE) for p in x.get("tournament_phases") or [])


def ligue(x: dict) -> bool:
    """Ligue ou petit tournoi construit : ni avant-première, ni quête de collection, ni simple liste de présence."""
    return ((x.get("gameplay_format") or {}).get("name") or "").startswith(("Core", "Infinity")) and "Player List Only" not in x["name"]


def avant_premiere(x: dict) -> bool:
    """Avant-première d'un chapitre : scellé ou Pack Rush, reconnue à son nom (Play Hub n'a pas de champ pour ça)."""
    return (x.get("gameplay_format") or {}).get("name") in ("Sealed", "Pack Rush") and bool(re.search(r"pre-?release|avant[- ]?premi|\bAP\b|inkdark|encre ?sombre", x["name"], re.I))


def releve() -> tuple:
    """(tournois, boutiques par identifiant)."""
    trouves, boutiques, heure = {}, {}, zoneinfo.ZoneInfo("Europe/Paris")          # même heure en Suisse

    def garder(x, genre):
        debut = datetime.datetime.fromisoformat(x["start_datetime"]).astimezone(heure)
        boutiques[str(x["store"]["id"])] = fiche(x["store"])
        trouves[x["id"]] = {"id": x["id"], "debut": debut.date().isoformat(), "heure": debut.strftime("%H:%M"), "nom": x["name"].strip(), "boutique": x["store"]["id"],
                            "inscrits": x.get("registered_user_count") or 0, "places": x.get("capacity") or 0} | ({"genre": genre} if genre else {})
        if genre == "avant-premiere":
            trouves[x["id"]] |= {"format": "Pack Rush" if x["gameplay_format"]["name"] == "Pack Rush" else "Scellé"}
            if x.get("cost_in_cents") and x.get("currency") in ("EUR", "CHF"):    # 0 : prix non renseigné, pas gratuit
                trouves[x["id"]] |= {"prix": x["cost_in_cents"] / 100, "monnaie": x["currency"]}

    france = {"latitude": 46.6, "longitude": 2.4, "num_miles": 650}
    proches = {"latitude": CENTRE[0], "longitude": CENTRE[1], "num_miles": math.ceil(RAYON / 1.609)}
    # À chaque chapitre : changer « Inkdark » et « Encre » pour ses noms anglais et français
    recherches = {mot: france | {"name": mot} for mot in ("Prerelease", "Inkdark", "Set", "Champ", "Avant", "Encre")} | {"région": proches}
    with concurrent.futures.ThreadPoolExecutor(3) as fils:     # trois recherches à la fois, chacune avec sa pause
        lus = dict(zip(recherches, fils.map(lambda f: list(chercher(**f)), recherches.values())))
    for mot in ("Champ", "Set"):
        for x in lus[mot]:
            if x["store"]["country"] == "FR" and championnat(x):
                garder(x, "")
    if not trouves:
        raise SystemExit("Play Hub n'a renvoyé aucun championnat de set français : rien n'a été écrit.")
    for mot in ("Prerelease", "Avant", "Inkdark", "Encre"):
        for x in lus[mot]:
            if x["store"]["country"] == "FR" and avant_premiere(x):
                garder(x, "avant-premiere")
    for x in lus["région"]:
        if x["store"]["country"] not in ("FR", "CH") or x["id"] in trouves:
            continue
        if championnat(x):
            dit = re.search(r"local qualifier|qualif\w* (pour|for) local|qualificatif", f'{x["name"]} {x.get("description") or ""}', re.I)
            garder(x, "qualificatif" if x["id"] in QUALIFICATIFS or (dit and x["store"]["country"] == "CH") else "")
        elif avant_premiere(x):
            garder(x, "avant-premiere")
        elif ligue(x):
            garder(x, "ligue" if re.search(r"ligue|league|weekly", x["name"], re.I) else "tournoi")
    return sorted(trouves.values(), key=lambda x: (x["debut"], x["heure"], x["id"])), dict(sorted(boutiques.items(), key=lambda b: int(b[0])))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    tournois, boutiques = releve()
    champs = [x for x in tournois if x.get("genre", "qualificatif") == "qualificatif"]
    suisses = sum(boutiques[str(x["boutique"])]["region"] == SUISSE for x in champs)
    print(f"Play Hub : {len(champs)} championnats de set, dont {suisses} en {SUISSE}, {sum(x.get("genre") == "avant-premiere" for x in tournois)} avant-premières et {sum(x.get("genre") in ("ligue", "tournoi") for x in tournois)} ligues ou tournois, "
          f"du {tournois[0]['debut']} au {tournois[-1]['debut']}, dans {len(boutiques)} boutiques")
    for b in boutiques.values():
        if b["region"] not in (*REGIONS, SUISSE) or not b["ville"] or b["lat"] is None:
            print("  fiche incomplète :", b)
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    CHAMPIONNATS.write_text(json.dumps({"source": "Ravensburger Play Hub", "releve": datetime.date.today().isoformat(), "boutiques": boutiques, "evenements": tournois}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
