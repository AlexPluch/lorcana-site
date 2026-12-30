#!/usr/bin/env python3
"""Joueurs en forme en DLC (page forme-dlc.html) : calcule les paliers et écrit assets/forme-dlc.json.

    python3 -I outils/forme_dlc.py <dossier des résultats> --dry-run
    python3 -I outils/forme_dlc.py <dossier des résultats>

Le dossier (prive/classement-dlc, hors Git) contient resultats.json, les Top 32 relevés sur Lorcanahunter et
corrigés par places.py (place = 1, 2, 4, 8, 16 ou 32, d'après le score de phase finale), et au besoin
masques.txt, un pseudo par ligne à ne jamais montrer. Sept calculs différents : un palier garde le PIRE rang de chaque joueur, pour
ne rien affirmer qui dépende du barème. Aucun rang ni aucun point dans le fichier écrit. Puis python3 -I site.py.
"""
import argparse
import datetime
import json
import pathlib
import re
from collections import defaultdict

RACINE = pathlib.Path(__file__).resolve().parent.parent
COURT = [("World Championship", "Mondiaux"), ("European Championship", "Championnat d'Europe"), ("North American", "Championnat d'Amérique du Nord"), ("Championship Brazil", "Championnat du Brésil"),
         ("Bologna", "Bologne"), ("Milwaukee", "Milwaukee"), ("Richmond", "Richmond"), ("Melbourne", "Melbourne"), ("Ghent 1", "Gand 1"), ("Ghent 2", "Gand 2"), ("2º", "São Paulo 2"), ("São Paulo", "São Paulo 1"),
         ("Dortmund 1", "Dortmund 1"), ("Dortmund 2", "Dortmund 2"), ("Indianapolis", "Indianapolis"), ("Manila", "Manille"), ("Bangkok", "Bangkok"), ("London: Main Event 1", "Londres"), ("Nanjing", "Nankin"),
         ("Friday Main Event 1", "Tampa")]
PALIERS = (("legendaires", 10), ("super-rares", 20), ("rares", 40))       # pire rang admis, sur les sept calculs


def court(t):
    return next(c for m, c in COURT if m in t["nom"])


def place(k):
    return next(p for m, p in ((1, 100), (2, 80), (4, 60), (8, 40), (16, 20), (32, 10)) if k <= m)


def taille(t):
    return 1.5 if t["id"] == "19241" else 1.25 if court(t) in ("Championnat d'Europe", "Championnat d'Amérique du Nord") else 1 if t["n"] >= 1000 else .7 if t["n"] >= 400 else .5


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dossier", type=pathlib.Path)
    p.add_argument("--releve", default="2026-12-30", help="date du relevé (AAAA-MM-JJ)")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    jour = datetime.date.fromisoformat(a.releve)
    un_an = jour.replace(year=jour.year - 1).isoformat()
    T = [t for t in json.loads((a.dossier / "resultats.json").read_text(encoding="utf-8"))["tournois"] if not t["ecarte"]]
    f = a.dossier / "masques.txt"
    masques = {x.strip().casefold() for x in f.read_text(encoding="utf-8").splitlines() if x.strip()} if f.exists() else set()

    def age(t):
        mois = (jour - datetime.date.fromisoformat(t["date"])).days / 30.4
        return 1 if mois <= 6 else .75 if mois <= 12 else .5

    def rangs(place=place, taille=taille, age=age, meilleurs=5, depuis=""):
        par = defaultdict(list)
        for t in T:
            for k, i, _, _ in t["top"]:
                if t["date"] >= depuis and k <= t["n"] // 2:
                    par[i].append(place(k) * taille(t) * age(t))
        total = {i: round(sum(sorted(v, reverse=True)[:meilleurs]), 6) for i, v in par.items()}
        return {i: 1 + sum(y > x for y in total.values()) for i, x in total.items()}
    essais = [rangs(), rangs(taille=lambda t: 1), rangs(age=lambda t: 1), rangs(depuis=un_an), rangs(meilleurs=3), rangs(place=lambda k: k ** -.5), rangs(place=lambda k: 1 / k)]

    pseudo, res = {}, defaultdict(list)
    for t in sorted(T, key=lambda t: t["date"]):
        for k, i, n, _ in t["top"]:
            pseudo[i] = re.sub(r"\s+", " ", n).strip()
            if k <= t["n"] // 2:
                res[i].append((place(k) * taille(t), k, t["id"]))
    visibles = [i for i in res if pseudo[i].casefold() not in masques]
    pire = {i: max(x.get(i, 9999) for x in essais) for i in visibles}

    par_id = {t["id"]: t for t in T}
    titres = {"Mondiaux": "Titre mondial", "Championnat d'Europe": "Titre européen", "Championnat d'Amérique du Nord": "Titre nord-américain", "Championnat du Brésil": "Titre brésilien"}

    def exploit(i):
        """[icône, texte] : le fait le plus marquant de tous les résultats du joueur. Mots neutres : on ne connaît pas son genre."""
        gagnes = [court(par_id[t]) for _, k, t in res[i] if k == 1]
        titre = next((x for c, x in titres.items() if c in gagnes), None)
        continents = {"Amérique du Sud" if "Brésil" in court(par_id[t]) else par_id[t]["cont"] for _, _, t in res[i]} - {"Monde"}
        mieux = min(k for _, k, _ in res[i])
        if titre:
            return ["crown", titre + (f" et {len(gagnes) - 1} victoire{'s' * (len(gagnes) > 2)}" if len(gagnes) > 1 else "")]
        if gagnes:
            return ["flamme", f"{len(gagnes)} victoires"] if len(gagnes) > 1 else ["trophy", "Une victoire"]
        if mieux == 2:
            n = sum(k == 2 for _, k, _ in res[i])
            return ["medaille", f"{n} finales" if n > 1 else "Une finale"]
        if len(continents) >= 3:
            return ["globe", f"{len(continents)} continents"]
        return ["etoile", f"Un top {mieux}" if len(res[i]) == 1 else f"{len(res[i])} fois dans le top 32"]

    def fiche(i, nombre=5):
        return {"nom": pseudo[i], "exploit": exploit(i), "resultats": [[k, t] for _, k, t in sorted(res[i], key=lambda x: (-x[0], x[1]))[:nombre]]}
    alpha = lambda i: re.sub(r"[^a-z0-9]", "", re.sub(r"^\[[^\]]+\]", "", pseudo[i]).lower())
    paliers, bas = [], 0
    for ident, seuil in PALIERS:
        paliers.append({"id": ident, "seuil": seuil, "joueurs": [fiche(i) for i in sorted((i for i in visibles if bas < pire[i] <= seuil), key=alpha)]})
        bas = seuil
    tags = {t["tag"].strip(" ~").lower(): t["nom"] for t in json.loads((RACINE / "assets/teams.json").read_text(encoding="utf-8"))["teams"] if not t.get("arretee")}
    equipes = defaultdict(list)
    for i in sorted(visibles, key=alpha):
        m = re.match(r"\[([^\]]+)\]|([^\s_~-]+)\s*[_~-]", pseudo[i])
        nom = m and tags.get((m[1] or m[2]).strip().lower())
        if nom and min(k for _, k, _ in res[i]) <= 16:
            equipes[nom].append(fiche(i, 3))
    doc = {"_note": "Page forme-dlc.html. Écrit par outils/forme_dlc.py : ne pas modifier à la main. Ni rang ni points. Noms : ceux que les joueurs ont donnés en tournoi.",
           "releve": a.releve, "joueurs": len(res),
           "tournois": {t["id"]: {"nom": court(t), "date": t["date"], "n": t["n"], "url": t["url"], "vainqueur": pseudo[t["top"][0][1]] if t["top"][0][1] in visibles else ""} for t in sorted(T, key=lambda t: t["date"], reverse=True)},
           "paliers": paliers, "equipes": [{"nom": n, "joueurs": j} for n, j in sorted(equipes.items(), key=lambda x: x[0].casefold())]}
    for x in paliers:
        print(f"{x['id']} (jamais au-delà de {x['seuil']}) : " + ", ".join(j["nom"] for j in x["joueurs"]))
    print(f"teams francophones : {sum(len(x['joueurs']) for x in doc['equipes'])} joueurs, {len(doc['equipes'])} teams ; {len(T)} tournois, {len(res)} joueurs")
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
    else:
        (RACINE / "assets/forme-dlc.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
