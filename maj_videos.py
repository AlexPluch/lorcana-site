#!/usr/bin/env python3
"""Mise à jour quotidienne des vidéos, publiée sans relecture (accord d'Alexandre du 24/12/2026).

    python3 -I maj_videos.py --dry-run   # lit les chaînes et dit ce qui serait fait, n'écrit rien
    python3 -I maj_videos.py             # relevé, contrôle, commit et push
    python3 -I maj_videos.py --forcer    # même si le relevé du jour est déjà en ligne

Lancé par lorcana-videos.timer (systemd utilisateur). Une fois par semaine, cherche aussi de nouvelles chaînes.
Ne touche qu'à FICHIERS et aux pages générées ; controle_publication.py garde le dernier mot.
S'abstient si le dossier est en cours d'usage (autre branche, fichier modifié, commit en attente) : le passage suivant réessaie.
Si un contrôle ou le push échoue, le dossier revient à l'état d'avant. Codes : 0 fait ou rien à faire, 1 échec.
"""
import argparse
import datetime
import fcntl
import json
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent
FICHIERS = ["assets/nouvelles-videos.json", "assets/veille-chaines.json", "assets/chaines-videos.json"]
AUJ = datetime.date.today()


def git(*a: str, stop: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", *a], cwd=RACINE, capture_output=True, text=True, timeout=120)
    if stop and r.returncode:
        raise SystemExit(f"git {a[0]} : {r.stderr.strip()}")
    return r


def script(nom: str, *a: str) -> subprocess.CompletedProcess:
    r = subprocess.run([sys.executable, "-I", str(RACINE / nom), *a], cwd=RACINE, capture_output=True, text=True, timeout=300)
    print(f"--- {nom} {' '.join(a)}\n" + "\n".join((r.stdout + r.stderr).strip().splitlines()[-12:])[-3000:])
    return r


def occupe() -> str:
    """Raison de ne pas toucher au dossier maintenant, ou ""."""
    if git("branch", "--show-current").stdout.strip() != "main":
        return "une autre branche est ouverte"
    if git("status", "--porcelain").stdout.strip():
        return "des fichiers sont en cours de modification"
    if git("rev-list", "origin/main..HEAD").stdout.strip():
        return "un commit local attend d'être publié"
    return ""


def remettre() -> None:
    """Annule nos écritures : le dossier était propre au départ, et seuls ces chemins ont été écrits."""
    git("restore", "--staged", "--worktree", "--", *FICHIERS, "docs")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--forcer", action="store_true")
    a = p.parse_args()
    verrou = open(RACINE / ".git" / "maj-videos.lock", "w")
    try:
        fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Un autre passage est en cours.")
        return 0
    git("fetch", "-q", "origin", "main")
    if raison := occupe():
        print(f"Rien fait : {raison}. Nouvel essai au prochain passage.")
        return 0
    if git("rev-list", "HEAD..origin/main").stdout.strip():
        if a.dry_run:
            print("origin/main a de l'avance : elle serait récupérée d'abord.")
        else:
            git("merge", "-q", "--ff-only", "origin/main")
    if not a.forcer and json.loads((RACINE / FICHIERS[0]).read_text(encoding="utf-8"))["releve"] == AUJ.isoformat():
        print("Le relevé du jour est déjà en ligne.")
        return 0
    derniere = json.loads((RACINE / FICHIERS[1]).read_text(encoding="utf-8")).get("decouverte", "2000-01-01")
    options = ["--decouvrir"] if (AUJ - datetime.date.fromisoformat(derniere)).days >= 7 else []
    if a.dry_run:
        ok = not script("nouvelles_videos.py", "--dry-run", *options).returncode and not script("chaines.py", "--dry-run").returncode
        print("(simulation : rien n'a été écrit ni publié)")
        return 0 if ok else 1
    avant = git("rev-parse", "HEAD").stdout.strip()
    try:
        if options and script("nouvelles_videos.py", *options).returncode:
            options = []                    # la recherche est un bonus : sans elle, lire quand même les chaînes connues
            suite = script("nouvelles_videos.py").returncode
        else:
            suite = 0 if options else script("nouvelles_videos.py").returncode
        if suite or script("chaines.py").returncode:
            raise RuntimeError("un relevé a échoué")
        # Le relevé a pris du temps : personne d'autre ne doit avoir modifié le dossier entre-temps
        autres = [x[3:] for x in git("status", "--porcelain").stdout.splitlines() if x[3:] not in FICHIERS]
        if autres or git("rev-parse", "HEAD").stdout.strip() != avant or git("branch", "--show-current").stdout.strip() != "main":
            git("restore", "--worktree", "--", *FICHIERS)
            print("Rien publié : le dossier a commencé à servir à autre chose. Nouvel essai au prochain passage.")
            return 0
        if not git("status", "--porcelain").stdout.strip():
            print("Rien de nouveau depuis le dernier relevé.")
            return 0
        if script("controle_publication.py", "--commit").returncode:
            raise RuntimeError("le contrôle refuse la publication")
    except (RuntimeError, SystemExit, subprocess.TimeoutExpired) as ex:
        remettre()
        print(f"ÉCHEC : {ex}. Dossier remis comme avant, rien n'est publié.")
        return 1
    for essai in range(3):
        r = git("push", "-q", "origin", "main", stop=False)
        if not r.returncode:
            print("PUBLIÉ :", git("log", "--oneline", "-1").stdout.strip())
            return 0
        time.sleep(20)
    git("reset", "-q", "--keep", avant)      # notre commit seulement : HEAD valait origin/main au départ
    print(f"ÉCHEC : push refusé ({r.stderr.strip()[-300:]}). Commit local annulé.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
