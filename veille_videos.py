#!/usr/bin/env python3
"""Veille du podcast : liste les vidéos Lorcana publiées depuis le dernier épisode (lecture seule).

    python3 -I veille_videos.py            # depuis la date du dernier épisode de assets/podcast.json
    python3 -I veille_videos.py --depuis 2026-12-20

Lit assets/veille-chaines.json (chaînes « suivie » et « essai », tenues par nouvelles_videos.py) et le flux RSS public de chaque chaîne
(15 dernières vidéos, sans compte ni clé). Écarte les vidéos sans rapport avec le jeu compétitif
(ouvertures de boosters, calendriers de l'Avent, shorts). N'écrit rien.
Dernière ligne : « EPISODE: oui » si au moins SEUIL vidéos utiles, sinon « EPISODE: non ».
"""
import argparse
import html
import json
import re
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CHAINES = RACINE / "assets" / "veille-chaines.json"
SEUIL = 4
ECARTER = re.compile(r"#shorts|advent|avent|pack ?opening|unboxing|giveaway|rip ?'?n'? ?ship|pok[eé]mon|calendrier", re.I)


def videos(cid: str) -> list:
    req = urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", headers={"User-Agent": "lorcana-site-veille"})
    x = urllib.request.urlopen(req, timeout=20).read().decode()
    out = []
    for ent in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        out.append((re.search(r"<published>(.*?)<", ent).group(1)[:10], re.search(r"<yt:videoId>(.*?)<", ent).group(1),
                    html.unescape(re.search(r"<title>(.*?)<", ent).group(1))))
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--depuis", help="date AAAA-MM-JJ (exclue) ; défaut : date du dernier épisode")
    a = p.parse_args()
    depuis = a.depuis or json.loads((RACINE / "assets" / "podcast.json").read_text(encoding="utf-8"))["episodes"][0]["date"]
    utiles, ecartees, erreurs = [], 0, []
    for c in json.loads(CHAINES.read_text(encoding="utf-8"))["chaines"]:
        if c["statut"] not in ("suivie", "essai"):
            continue
        nom, cid = c["nom"], c["id"]
        try:
            for date, vid, titre in videos(cid):
                if date <= depuis:
                    continue
                if ECARTER.search(titre) or not (c["dediee"] or "lorcana" in titre.lower()):
                    ecartees += 1
                else:
                    utiles.append((date, nom, vid, titre))
        except Exception as ex:   # une chaîne en panne ne bloque pas les autres
            erreurs.append(f"{nom} : {ex}")
    for date, nom, vid, titre in sorted(utiles, reverse=True):
        print(f"{date}  {nom} | {titre} | https://www.youtube.com/watch?v={vid}")
    print(f"\n{len(utiles)} vidéo(s) depuis le {depuis}, {ecartees} écartée(s), {len(erreurs)} chaîne(s) en erreur")
    for err in erreurs:
        print("  erreur", err)
    print("EPISODE:", "oui" if len(utiles) >= SEUIL else "non")


if __name__ == "__main__":
    main()
