#!/usr/bin/env python3
"""Ajoute un match au journal privé (prive/journal.json, jamais dans Git).

Usage : python3 -I journal.py <adversaire> <parties...> [options]

Une partie = l'ordre de jeu puis le résultat :
  1 = je joue premier, 2 = je joue second ; G = gagnée, P = perdue

Exemples :
  python3 -I journal.py detectives 1G 2P 1G --liste leviathan-standard
  python3 -I journal.py emeraude-acier 2P --contexte "en ligne" --note "Toulouse au mauvais moment"
  python3 -I journal.py --adversaires      affiche les adversaires connus

La liste jouée est retenue d'un match à l'autre. Pour corriger une erreur, modifier
prive/journal.json à la main. Le journal n'apparaît que dans la version locale du site (prive/site/).
"""
import argparse
import datetime
import difflib
import json
import os
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
JOURNAL = ASSETS.parent / "prive" / "journal.json"


def adversaires() -> dict:
    m = json.loads((ASSETS / "matchups.json").read_text(encoding="utf-8"))
    return {x["id"]: x["nom"] for x in m["matchups"]} | {"autre": "Autre deck (à préciser dans la note)"}


def listes() -> list:
    return sorted(f.stem.removeprefix("deck-") for f in ASSETS.glob("deck-*.json"))


def partie(t: str) -> dict:
    m = re.fullmatch(r"([12])([GP])", t.upper())
    if not m:
        raise argparse.ArgumentTypeError(f"« {t} » : attendu 1G, 1P, 2G ou 2P")
    return {"premier": m[1] == "1", "gagnee": m[2] == "G"}


def jour(t: str) -> str:
    try:
        d = datetime.date.fromisoformat(t)
    except ValueError:
        raise argparse.ArgumentTypeError(f"« {t} » : date attendue au format AAAA-MM-JJ")
    if d > datetime.date.today():
        raise argparse.ArgumentTypeError(f"« {t} » est dans le futur")
    return d.isoformat()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("adversaire", nargs="?")
    p.add_argument("parties", nargs="*", type=partie, metavar="partie")
    p.add_argument("--liste", choices=listes(), help="par défaut : celle du dernier match")
    p.add_argument("--date", type=jour, default=datetime.date.today().isoformat(), help="AAAA-MM-JJ, par défaut aujourd'hui")
    p.add_argument("--contexte", default="", help="boutique, tournoi, en ligne…")
    p.add_argument("--note", default="", help="ce que tu retiens")
    p.add_argument("--adversaires", action="store_true", help="affiche les adversaires connus")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    connus = adversaires()
    if a.adversaires or not a.adversaire:
        print("\n".join(f"{i:20} {n}" for i, n in connus.items()))
        return
    if a.adversaire not in connus:
        # D'abord les adversaires dont le nom contient le mot tapé (« circle » → les deux Circle of Life), sinon l'orthographe la plus proche
        mot = a.adversaire.casefold().replace("-", " ")
        proches = [i for i, n in connus.items() if mot in n.casefold() or mot in i.replace("-", " ")] or difflib.get_close_matches(a.adversaire, connus, cutoff=0.4)
        p.error(f"adversaire inconnu : {a.adversaire}." + (f" Tu voulais dire {' ou '.join(proches)} ?" if proches else " Voir --adversaires."))
    if not a.parties:
        p.error("il manque les parties, par exemple : 1G 2P 1G")
    if a.adversaire == "autre" and not a.note:
        p.error("avec « autre », précise le deck dans --note")

    journal = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []
    liste = a.liste or (journal[-1]["liste"] if journal else None)
    if not liste:
        p.error(f"premier match : indique --liste ({' ou '.join(listes())})")
    match = {"date": a.date, "liste": liste, "adversaire": a.adversaire, "contexte": a.contexte, "parties": a.parties, "note": a.note}
    g = sum(x["gagnee"] for x in a.parties)
    print(f"{a.date}, {liste} contre {connus[a.adversaire]} : {g}-{len(a.parties) - g}")
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    journal.append(match)
    # Un match par ligne : lisible, facile à corriger, et un diff git clair.
    texte = "[\n" + ",\n".join(json.dumps(m, ensure_ascii=False) for m in journal) + "\n]\n"
    JOURNAL.parent.mkdir(exist_ok=True)
    tmp = JOURNAL.with_suffix(".tmp")
    tmp.write_text(texte, encoding="utf-8")
    os.replace(tmp, JOURNAL)
    print(f"ok : {len(journal)} match(s) au journal. Pour mettre le site à jour : python3 -I site.py")


if __name__ == "__main__":
    main()
