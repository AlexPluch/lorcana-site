#!/usr/bin/env python3
"""Veille du podcast : liste les vidéos Lorcana publiées depuis le dernier épisode (lecture seule).

    python3 -I veille_videos.py            # depuis la date du dernier épisode de assets/podcast.json
    python3 -I veille_videos.py --depuis 2026-12-20

Lit assets/veille-chaines.json (chaînes « suivie » et « essai », tenues par nouvelles_videos.py) et le flux RSS public de chaque chaîne
(15 dernières vidéos, sans compte ni clé). Écarte les vidéos sans rapport avec le jeu compétitif
(ouvertures de boosters, calendriers de l'Avent, shorts). N'écrit rien.
Une chaîne en erreur est relue deux fois, après une pause : YouTube a des pannes passagères.
Dernière ligne :
  « EPISODE: oui »    au moins SEUIL vidéos utiles, même si des chaînes manquent ;
  « EPISODE: non »    chaînes lues, pas assez de vidéos ;
  « EPISODE: panne »  plus d'un quart des chaînes illisibles : on ne sait pas, relancer plus tard (code de sortie 1).
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent
CHAINES = RACINE / "assets" / "veille-chaines.json"
SEUIL = 4
PAUSES = (15, 30)      # secondes avant de relire les chaînes en erreur
ECARTER = re.compile(r"#shorts|advent|avent|pack ?opening|unboxing|giveaway|rip ?'?n'? ?ship|pok[eé]mon|calendrier", re.I)


def videos(cid: str) -> list:
    req = urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", headers={"User-Agent": "lorcana-site-veille"})
    x = urllib.request.urlopen(req, timeout=20).read().decode()
    out = []
    for ent in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        out.append((re.search(r"<published>(.*?)<", ent).group(1)[:10], re.search(r"<yt:videoId>(.*?)<", ent).group(1),
                    html.unescape(re.search(r"<title>(.*?)<", ent).group(1))))
    return out


def lire(c: dict) -> tuple:
    """(chaîne, vidéos, erreur ou None) : une chaîne en panne ne bloque pas les autres."""
    try:
        return c, videos(c["id"]), None
    except Exception as ex:
        return c, [], str(ex)


def lire_tout(chaines: list) -> list:
    """Lit toutes les chaînes, puis relit seulement celles en erreur après chaque pause."""
    lus, reste = [], chaines
    with ThreadPoolExecutor(4) as pool:
        for pause in (0, *PAUSES):
            time.sleep(pause)
            tour = list(pool.map(lire, reste))
            lus += [x for x in tour if not x[2]]
            rates = [x for x in tour if x[2]]
            reste = [c for c, _, _ in rates]
            if not reste:
                break
    return lus + rates


def verdict(utiles: int, erreurs: int, chaines: int) -> str:
    if utiles >= SEUIL:
        return "oui"
    return "panne" if not chaines or erreurs * 4 > chaines else "non"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--depuis", help="date AAAA-MM-JJ (exclue) ; défaut : date du dernier épisode")
    a = p.parse_args()
    depuis = a.depuis or json.loads((RACINE / "assets" / "podcast.json").read_text(encoding="utf-8"))["episodes"][0]["date"]
    utiles, ecartees, erreurs = [], 0, []
    chaines = [c for c in json.loads(CHAINES.read_text(encoding="utf-8"))["chaines"] if c["statut"] in ("suivie", "essai")]
    for c, vues, err in lire_tout(chaines):
        if err:
            erreurs.append(f'{c["nom"]} : {err}')
        for date, vid, titre in vues:
            if date <= depuis:
                continue
            if ECARTER.search(titre) or not (c["dediee"] or "lorcana" in titre.lower()):
                ecartees += 1
            else:
                utiles.append((date, c["nom"], vid, titre))
    for date, nom, vid, titre in sorted(utiles, reverse=True):
        print(f"{date}  {nom} | {titre} | https://www.youtube.com/watch?v={vid}")
    print(f"\n{len(utiles)} vidéo(s) depuis le {depuis}, {ecartees} écartée(s), {len(erreurs)} chaîne(s) en erreur sur {len(chaines)}")
    for err in erreurs:
        print("  erreur", err)
    v = verdict(len(utiles), len(erreurs), len(chaines))
    if v == "panne":
        print("EPISODE: panne (YouTube ne répond pas : ce n'est pas « rien de nouveau ». Relancer plus tard et le signaler à Alexandre)")
        sys.exit(1)
    print("EPISODE:", v)


if __name__ == "__main__":
    main()
