#!/usr/bin/env python3
"""Ce qu'il faut mettre à jour sur le site : relevés trop vieux, chapitres sans histoire, liens morts.

Lecture seule : ne modifie aucun fichier (pas besoin de --dry-run). Affiche une liste de tâches.

    python3 -I verifier.py               # tout, liens compris (une requête HEAD par lien, environ 1 minute)
    python3 -I verifier.py --hors-ligne  # sans toucher au réseau
"""
import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent
ASSETS = RACINE / "assets"
UA = {"User-Agent": "Mozilla/5.0 (mini-site de fan, verifier.py)"}
# Sites qui refusent les robots : un 403 n'y veut pas dire que le lien est mort
REFUSENT = ("inkdecks.com", "cardmarket.com", "duels.ink", "reddit.com")


def lire(nom: str):
    return json.loads((ASSETS / nom).read_text(encoding="utf-8"))


def ages(aujourdhui: datetime.date) -> list:
    """(relevé, date, seuil en jours, comment le mettre à jour)"""
    base = json.loads((RACINE / "docs" / "cartes.json").read_text(encoding="utf-8"))
    actus, matchups, meta = lire("actus.json"), lire("matchups.json"), lire("meta.json")
    guides = [(f"Conseils de {f.name}", re.match(r"<!--maj:([\d-]+)", f.read_text(encoding="utf-8"))[1], 28,
               f"relire assets/{f.name} avec les derniers tournois et duels.json, puis changer la date de sa première ligne")
              for f in sorted((RACINE / "assets").glob("guide*-corps.html"))]
    return guides + [
        ("Conseils des matchups de Leviathan", matchups["maj"][0], 28, "relire assets/matchups.json, puis changer maj"),
        ("Prix Cardmarket", base["prix_du"], 7, "python3 -I donnees.py, puis site.py"),
        ("Données des cartes (LorcanaJSON)", base["cartes_du"], 60, "python3 -I donnees.py --forcer"),
        ("Actualités", actus["editions"][0]["date"], 9, "nouvelle édition en tête de assets/actus.json"),
        ("Chiffres Duels.ink", lire("tendances.json")["releve"], 9, "relevé à la main dans assets/tendances.json (voir sa _note)"),
        ("Part de chaque deck", meta["parts"]["releve"], 30, "assets/meta.json → parts et « part » de chaque archétype, après un grand tournoi"),
        ("Méta du chapitre", meta["releve"], 21, "assets/meta.json (palmarès, archétypes)"),
        ("Comparaison des listes", lire("listes.json")["releve"], 7, "python3 -I comparer_listes.py --dry-run, puis sans, puis site.py"),
        ("Tournois en boutique", lire("championnats.json")["releve"], 9, "python3 -I tournois.py"),
        ("Calendrier officiel", lire("calendrier.json")["verifie"], 30, "assets/calendrier.json, d'après la page officielle"),
        ("Format Coconut", lire("coconut.json")["verifie"], 60, "assets/coconut.json et coconut-corps.html : règles, cartes et interdictions sur disneylorcana.com, puis changer verifie"),
        ("À venir", "-".join(re.search(r"relue le (\d\d)/(\d\d)/(\d{4})", (RACINE / "assets/a-venir-corps.html").read_text(encoding="utf-8")).group(3, 2, 1)), 30, "assets/a-venir-corps.html : dates, boosters collector et jeu numérique sur disneylorcana.com, puis changer la date de relecture et date_page"),
        ("Cartes mal imprimées", lire("mal-imprimees.json")["verifie"], 90, "assets/mal-imprimees.json : relire lorcana-errata et les statuts, puis changer verifie"),
        ("Fuites et rumeurs", lire("fuites.json")["releve"], 14, "assets/fuites.json : relire chaque état ; une carte montrée par Ravensburger devient « confirmee »"),
        ("Replays de parties", lire("replays.json")["releve"], 14, "assets/replays.json : vidéos des derniers tournois (YouTube, rediffusions Twitch)"),
        ("Guides Metafy", lire("metafy.json")["verifie"], 45, "assets/metafy.json : ouvrir chaque lien, relire la date de mise à jour et le chapitre, puis changer verifie"),
        ("Nouvelles vidéos", lire("nouvelles-videos.json")["releve"], 9, "python3 -I nouvelles_videos.py --decouvrir, puis site.py"),
        ("Podcast", max(x["date"] for x in lire("podcast.json")["episodes"]), 9, "assets/podcast.json : un épisode par semaine, puis python3 -I podcast.py"),
    ]


def liens() -> list:
    """(où, adresse) de tous les liens externes tenus à la main"""
    trouves = []
    for g in lire("ressources.json"):
        trouves += [(f"ressources.json, {g['titre']}", x["url"]) for x in g["liens"]]
    trouves += [(f"replays.json, {x['titre']}", x["url"]) for x in lire("replays.json")["replays"]]
    trouves += [(f"moments.json, {x['titre']}", f"https://www.youtube.com/watch?v={x['video']}") for x in lire("moments.json")["moments"]]
    trouves += [(f"podcast.json, {v['titre']}", f"https://www.youtube.com/watch?v={v['id']}") for x in lire("podcast.json")["episodes"] for v in x["sources"]]
    trouves += [(f"metafy.json, {x['titre']}", x["url"]) for x in lire("metafy.json")["guides"]]
    chro = lire("chroniques.json")
    trouves += [("chroniques.json", x["url"]) for x in list(chro["chapitres"].values()) + chro["a_venir"]]
    site = (RACINE / "site.py").read_text(encoding="utf-8")
    trouves += [(f"site.py, {nom}", url) for nom, url in re.findall(r'^(REGLES_FR|TOURNOI_FR|BANS_FR) = "([^"]+)"', site, re.M)]
    for x in lire("actus.json")["editions"][0]["retenir"]:
        trouves.append(("actus.json, dernière édition", x["url"]))
    vus, uniques = set(), []
    for ou, url in trouves:
        if url not in vus:
            vus.add(url)
            uniques.append((ou, url))
    return uniques


def tester(url: str) -> str:
    """'' si le lien répond, sinon la raison"""
    if not url.startswith(("http://", "https://")):   # page du site : elle doit exister dans docs/
        return "" if (RACINE / "docs" / url.split("#")[0]).is_file() else "page absente de docs/"
    for methode in ("HEAD", "GET"):   # certains serveurs refusent HEAD
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=methode), timeout=15) as r:
                return "" if r.status < 400 else str(r.status)
        except urllib.error.HTTPError as x:
            if x.code in (403, 429) and any(d in url for d in REFUSENT):
                return ""
            if methode == "GET" or x.code not in (403, 405, 501):
                return f"HTTP {x.code}"
        except Exception as x:   # délai, DNS, certificat
            if methode == "GET":
                return type(x).__name__
    return "?"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--hors-ligne", action="store_true", help="ne pas tester les liens")
    a = p.parse_args()
    aujourdhui = datetime.date.today()
    taches = []

    print("Âge des relevés")
    for nom, iso, seuil, comment in ages(aujourdhui):
        jours = (aujourdhui - datetime.date.fromisoformat(iso)).days
        vieux = jours > seuil
        print(f"  {'✗' if vieux else '✓'} {nom} : {iso} (il y a {jours} j, seuil {seuil} j)")
        if vieux:
            taches.append(f"{nom} : {comment}")

    print("Chapitres")
    base = json.loads((RACINE / "docs" / "cartes.json").read_text(encoding="utf-8"))
    chro = lire("chroniques.json")
    for c in base["chapitres"]:
        if c["code"] not in chro["chapitres"]:
            taches.append(f"Chapitre {c['code']} ({c['nom']}) : résumé à écrire dans assets/chroniques.json (site.py s'arrête sinon)")
    sortis = [c for c in base["chapitres"] if c["sortie"] <= aujourdhui.isoformat()]
    if sortis and lire("meta.json")["chapitre"] != sortis[-1]["code"]:
        taches.append(f"Le chapitre {sortis[-1]['code']} est sorti : refaire assets/meta.json pour son méta")
    print(f"  {len(base['chapitres'])} chapitres connus, dernier sorti : {sortis[-1]['code']}. {sortis[-1]['nom']}")

    print("Calendrier")
    for x in lire("calendrier.json")["evenements"]:
        debut = datetime.date.fromisoformat(x["debut"])
        if 0 <= (debut - aujourdhui).days <= 14:
            print(f"  → {x['nom']} le {debut:%d/%m} : prévoir les actualités et, ensuite, le méta")

    if not a.hors_ligne:
        tous = liens()
        print(f"Liens ({len(tous)})")
        with ThreadPoolExecutor(8) as pool:
            for (ou, url), raison in zip(tous, pool.map(lambda x: tester(x[1]), tous)):
                if raison:
                    print(f"  ✗ {raison} : {url} ({ou})")
                    taches.append(f"Lien à corriger ({raison}) : {url}, dans {ou}")
        print("  (les autres répondent)")

    print()
    if taches:
        print(f"À faire ({len(taches)}) :")
        for t in taches:
            print(f"  - [ ] {t}")
    else:
        print("Rien à faire : tout est à jour.")
    sys.exit(1 if taches else 0)


if __name__ == "__main__":
    main()
