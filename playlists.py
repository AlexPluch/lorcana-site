#!/usr/bin/env python3
"""Nouveautés des playlists YouTube d'Alexandre : les vidéos ajoutées depuis le dernier passage, et l'état de leur chaîne.

    python3 -I playlists.py            # affiche les vidéos jamais examinées, n'écrit rien
    python3 -I playlists.py --noter    # les marque comme examinées, une fois le tri fait

Lit prive/playlists.tsv (identifiant<TAB>nom) avec yt-dlp, sans compte. Mémoire : prive/connaissances/playlists-vues.tsv (identifiant<TAB>date), hors de Git.
« CHAÎNE À EXAMINER » : chaîne absente de la veille, ou écartée par une règle automatique ; l'ajouter à assets/veille-chaines.json si elle est utile.
Dernière ligne : « PLAYLISTS: oui » (des vidéos à examiner), « PLAYLISTS: non », ou « PLAYLISTS: panne » (code 1 : une playlist illisible, rien n'est noté).
"""
import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
LISTE = RACINE / "prive" / "playlists.tsv"
VUES = RACINE / "prive" / "connaissances" / "playlists-vues.tsv"
REGISTRE = RACINE / "assets" / "veille-chaines.json"


def lignes(f: Path) -> list:
    return [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")] if f.exists() else []


def lire(pid: str) -> list:
    """[identifiant, chaîne (id), chaîne (nom), durée, titre] de chaque vidéo ; liste vide si la playlist est illisible."""
    r = subprocess.run(["yt-dlp", "--no-warnings", "--ignore-errors", "--flat-playlist", "--print", "%(id)s\t%(channel_id)s\t%(channel)s\t%(duration_string)s\t%(title)s",
                        "https://www.youtube.com/playlist?list=" + pid], capture_output=True, text=True, timeout=120)
    return [x.split("\t", 4) for x in r.stdout.splitlines() if x.count("\t") >= 4]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--noter", action="store_true", help="marque les vidéos affichées comme examinées")
    a = p.parse_args()
    vues = {x.split("\t")[0] for x in lignes(VUES)}
    chaines = {c["id"]: c for c in json.loads(REGISTRE.read_text(encoding="utf-8"))["chaines"]}
    playlists = [x.partition("\t")[::2] for x in lignes(LISTE)]
    neuves, panne = {}, not playlists
    for pid, nom in playlists:
        videos = lire(pid.strip())
        panne = panne or not videos
        nouvelles = [v for v in videos if v[0] not in vues and v[0] not in neuves]
        print(f"{nom.strip()} : {len(videos)} vidéos, {len(nouvelles)} à examiner")
        for vid, cid, chaine, duree, titre in nouvelles:
            neuves[vid] = titre
            c = chaines.get(cid, {})
            statut = c.get("statut", "inconnue")
            suivie = statut in ("suivie", "essai") or c.get("manuel")
            print(f'  {chaine} [{statut}] | {titre} | {duree} | https://youtu.be/{vid}' + ("" if suivie else f"\n    CHAÎNE À EXAMINER : {cid}"))
    if panne:
        print("PLAYLISTS: panne (une playlist ne répond pas : rien n'est noté)")
        return 1
    if a.noter and neuves:
        with VUES.open("a", encoding="utf-8") as f:
            f.writelines(f"{v}\t{datetime.date.today()}\n" for v in neuves)
        print(f"{len(neuves)} vidéos notées comme examinées")
    print("PLAYLISTS:", "oui" if neuves else "non")
    return 0


if __name__ == "__main__":
    sys.exit(main())
