"""Relève les tournois Lorcana de la région sur Lorcanahunter (assets/region.json) et les championnats de set
de France sur Ravensburger Play Hub (assets/championnats.json, page des boutiques).

    python3 -I tournois.py --dry-run    # affiche sans écrire
    python3 -I tournois.py              # puis : python3 -I site.py

Deux sources publiques : la page des championnats de set (avec coordonnées) et les événements à venir, ville par ville.
On ne copie que la région, pas leur base. Une pause sépare les requêtes.
Une entrée avec "manuel": true (recopiée de la newsletter) est gardée d'une fois sur l'autre.
Play Hub : son API publique, sans compte (robots.txt : use=reference). On ne garde que les championnats de set
français à venir : date, boutique (nom, ville, région, position), inscrits, lien d'inscription. La recherche par nom en perd quelques-uns d'une
page à l'autre : on cherche « Champ » puis « Set » et on réunit les deux.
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
import zoneinfo
from pathlib import Path

SORTIE = Path(__file__).resolve().parent / "assets" / "region.json"
BASE = "https://lorcanahunter.com"
NOM = "Alpes et Suisse romande"
CENTRE, RAYON = (46.2, 6.14), 95                               # Genève ; kilomètres
VILLES = ["Annecy", "Sallanches", "Bonneville", "Thonon-les-Bains", "Chambéry", "Orbe"]       # pas « Fribourg » : le site désigne ainsi Freiburg, en Allemagne
PAUSE = 2
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
CHAMPIONNATS = SORTIE.parent / "championnats.json"
PLAYHUB = "https://api.cloudflare.ravensburgerplay.com/hydraproxy/api/v2/events/"
PHASE = "Participate in the preliminary rounds for the Disney Lorcana Set Champ"     # phase du modèle « championnat de set »

# Région d'après le département : le champ « state » de Play Hub est saisi par chaque boutique
REGIONS = {"Auvergne-Rhône-Alpes": "01 03 07 15 26 38 42 43 63 69 73 74", "Bourgogne-Franche-Comté": "21 25 39 58 70 71 89 90", "Bretagne": "22 29 35 56",
           "Centre-Val de Loire": "18 28 36 37 41 45", "Corse": "20", "Grand Est": "08 10 51 52 54 55 57 67 68 88", "Hauts-de-France": "02 59 60 62 80",
           "Île-de-France": "75 77 78 91 92 93 94 95", "Normandie": "14 27 50 61 76", "Nouvelle-Aquitaine": "16 17 19 23 24 33 40 47 64 79 86 87",
           "Occitanie": "09 11 12 30 31 32 34 46 48 65 66 81 82", "Pays de la Loire": "44 49 53 72 85", "Provence-Alpes-Côte d'Azur": "04 05 06 13 83 84"}
REGION_DE = {d: r for r, ds in REGIONS.items() for d in ds.split()}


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
    for x in re.findall(r'(?s)<article class="ev-it[ "].*?</article>', page):          # forme de la page depuis le 30/12/2026
        lien = re.search(r'(?s)<h3[^>]*>\s*<a href="https://tcg\.ravensburgerplay\.com/events/(\d+)"[^>]*>(.*?)</a>', x)
        date = re.search(r'(?s)<p class="when">[^<]*?(\d{1,2})(?:er)? (\w+) (\d{4})', x)
        boutique = re.search(r'(?s)<p>\s*<a href="/store/[^>]*>(.*?)</a>', x)
        fmt = re.search(r'(?s)class="ev-fmt">(.*?)<', x)
        if lien and date and boutique and date[2] in MOIS:
            trouves.append({"id": lien[1], "debut": f"{date[3]}-{MOIS.index(date[2]) + 1:02}-{int(date[1]):02}", "nom": propre(lien[2]), "boutique": propre(boutique[1]),
                            "ville": ville, "format": propre(fmt[1]) if fmt else ""})
    if not trouves and "ravensburgerplay.com/events/" in page:
        raise SystemExit(f"La page des événements de {ville} a changé de forme : rien n'a été écrit.")
    return trouves


def fiche(s: dict) -> dict:
    """Ce qu'on garde d'une boutique de Play Hub : ni adresse complète, ni courriel."""
    codes = re.findall(r"\b\d{5}\b", s.get("full_address") or "")
    region = REGION_DE.get(codes[-1][:2]) if codes else None
    if not region and s.get("state") in REGIONS:
        region = s["state"]
    ville = propre(re.sub(r"\(?\b\d{5}\b\)?", "", s.get("city") or ""))      # « QUIMPER (29000) »
    return {"nom": propre(s["name"]), "ville": ville.title() if ville.isupper() or ville.islower() else ville, "region": region or "Région non précisée",
            "lat": round(s["latitude"], 4) if s.get("latitude") else None, "lng": round(s["longitude"], 4) if s.get("longitude") else None}


def championnats_france() -> tuple:
    """(championnats, boutiques par identifiant) : championnats de set à venir en France, depuis l'API de Play Hub (centre de la France, 650 miles)."""
    trouves, boutiques, paris = {}, {}, zoneinfo.ZoneInfo("Europe/Paris")
    for mot in ("Champ", "Set"):
        page = 1
        while page:
            time.sleep(PAUSE)
            q = urllib.parse.urlencode({"game_slug": "disney-lorcana", "display_statuses": "upcoming", "latitude": 46.6, "longitude": 2.4, "num_miles": 650,
                                        "name": mot, "ordering": "start_datetime", "page_size": 100, "page": page})
            demande = urllib.request.Request(f"{PLAYHUB}?{q}", headers={"User-Agent": "lorcana-site/1.0 (site de fan)"})
            with urllib.request.urlopen(demande, timeout=40) as r:
                d = json.load(r)
            for x in d["results"]:
                if x["store"]["country"] == "FR" and any(p.get("phase_description", "").startswith(PHASE) for p in x.get("tournament_phases") or []):
                    debut = datetime.datetime.fromisoformat(x["start_datetime"]).astimezone(paris)
                    boutiques[str(x["store"]["id"])] = fiche(x["store"])
                    trouves[x["id"]] = {"id": x["id"], "debut": debut.date().isoformat(), "heure": debut.strftime("%H:%M"), "nom": x["name"].strip(),
                                        "boutique": x["store"]["id"], "inscrits": x.get("registered_user_count") or 0, "places": x.get("capacity") or 0}
            page = d.get("next")
    if not trouves:
        raise SystemExit("Play Hub n'a renvoyé aucun championnat de set français : rien n'a été écrit.")
    return sorted(trouves.values(), key=lambda x: (x["debut"], x["heure"])), dict(sorted(boutiques.items(), key=lambda b: int(b[0])))


def championnats_suisse() -> list:
    """Championnats de set suisses à moins de RAYON km, depuis Play Hub : Lorcanahunter en oublie."""
    trouves = {}
    for mot in ("Champ", "Set", "Qualif"):
        time.sleep(PAUSE)
        q = urllib.parse.urlencode({"game_slug": "disney-lorcana", "display_statuses": "upcoming", "latitude": CENTRE[0], "longitude": CENTRE[1],
                                    "num_miles": math.ceil(RAYON / 1.609), "name": mot, "ordering": "start_datetime", "page_size": 100})
        demande = urllib.request.Request(f"{PLAYHUB}?{q}", headers={"User-Agent": "lorcana-site/1.0 (site de fan)"})
        with urllib.request.urlopen(demande, timeout=40) as r:
            d = json.load(r)
        for x in d["results"]:
            if x["store"]["country"] == "CH" and any(p.get("phase_description", "").startswith(PHASE) for p in x.get("tournament_phases") or []):
                debut = datetime.datetime.fromisoformat(x["start_datetime"]).astimezone(zoneinfo.ZoneInfo("Europe/Zurich"))
                # Play Hub n'a pas de champ « qualificatif » : seul le texte de la boutique le dit
                qualif = re.search(r"local qualifier|qualif\w* (pour|for) local|qualificatif", f'{x["name"]} {x.get("description") or ""}', re.I)
                trouves[str(x["id"])] = {"id": str(x["id"]), "debut": debut.date().isoformat(), "nom": "Championnat de set" + (" qualificatif" if qualif else ""),
                                         "boutique": propre(x["store"]["name"]), "ville": {"Geneva": "Genève"}.get(x["store"]["city"], x["store"]["city"]), "championnat": True}
    return list(trouves.values())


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
    tous |= {x["id"]: x for x in championnats_suisse() if not tous.get(x["id"], {}).get("manuel")}     # une entrée vérifiée à la main garde son nom
    evenements = sorted((x for x in tous.values() if x["debut"] >= aujourdhui), key=lambda x: (x["debut"], x["ville"]))
    for x in evenements:
        print(x["debut"], x["ville"], "|", x["boutique"], "|", x["nom"])
    champs, boutiques = championnats_france()
    print(f"Play Hub : {len(champs)} championnats de set en France, du {champs[0]['debut']} au {champs[-1]['debut']}, dans {len(boutiques)} boutiques")
    for b in boutiques.values():
        if b["region"] not in REGIONS or not b["ville"] or b["lat"] is None:
            print("  fiche incomplète :", b)
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    SORTIE.write_text(json.dumps({"nom": NOM, "releve": aujourdhui, "evenements": evenements}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    CHAMPIONNATS.write_text(json.dumps({"source": "Ravensburger Play Hub", "releve": aujourdhui, "boutiques": boutiques, "evenements": champs}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"ok : {len(evenements)} tournois de la région, {len(champs)} championnats de set en France")


if __name__ == "__main__":
    main()
