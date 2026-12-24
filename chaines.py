#!/usr/bin/env python3
"""Dernière vidéo Lorcana de chaque chaîne mise en avant (page « Les Illumineurs à suivre »).

    python3 -I chaines.py --dry-run   # affiche, n'écrit rien
    python3 -I chaines.py             # écrit assets/chaines-videos.json, puis lancer site.py

Lit assets/chaines.json et le flux RSS public de chaque chaîne (15 dernières vidéos, sans compte ni clé).
Une chaîne qui parle aussi d'autres jeux ("dediee": false) : seules les vidéos dont le titre dit « Lorcana » comptent.
Une chaîne en panne garde sa vidéo du relevé précédent.
"""
import argparse
import datetime
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))
from veille_videos import ECARTER, videos  # noqa: E402

SORTIE = RACINE / "assets" / "chaines-videos.json"
# Titres jamais repris sur le site : accusations, arnaques, fuites
SENSIBLE = re.compile(r"trich|cheat|banni|\bban\b|scandale|arnaque|scam|fake|drama|leak|fuite|accus|mise au point", re.I)


def derniere(c: dict) -> tuple:
    """(id de la chaîne, [date, id, titre] ou None, erreur ou None)"""
    try:
        for date, vid, titre in sorted(videos(c["id"]), reverse=True):
            if (c["dediee"] or "lorcana" in titre.lower()) and not ECARTER.search(titre) and not SENSIBLE.search(titre):
                return c["id"], [date, vid, titre], None
        return c["id"], None, None
    except Exception as ex:   # une chaîne en panne ne bloque pas les autres
        return c["id"], None, str(ex)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="n'écrit rien")
    a = p.parse_args()
    chaines = json.loads((RACINE / "assets" / "chaines.json").read_text(encoding="utf-8"))["chaines"]
    avant = json.loads(SORTIE.read_text(encoding="utf-8"))["videos"] if SORTIE.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        lus = list(pool.map(derniere, chaines))
    sortie = {}
    for c, (cid, v, err) in zip(chaines, lus):
        v = v or avant.get(cid)
        if v:
            sortie[cid] = v
        print(f'{c["nom"]} : {" | ".join(v) if v else "aucune vidéo retenue"}{" (erreur : " + err + ")" if err else ""}')
    if sum(1 for x in lus if x[2]) > len(chaines) // 2:
        raise SystemExit("Plus de la moitié des chaînes en erreur : rien n'est écrit.")
    if not a.dry_run:
        SORTIE.write_text(json.dumps({"releve": datetime.date.today().isoformat(), "videos": sortie}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
