#!/usr/bin/env python3
"""Une mise à jour peut-elle partir en ligne sans relecture ? Publication automatique limitée (décision du 23/12/2026).

    python3 -I controle_publication.py            # contrôle les changements non commités, n'écrit rien
    python3 -I controle_publication.py --commit   # si tout passe, crée le commit local (ne pousse jamais)

Partent seuls : relevés, dates, replays et dernières vidéos (AUTORISES ci-dessous) et les pages régénérées.
Bloquent : tout autre fichier modifié, un verdict qui change, un texte de guide, un lien interne mort, une page
qui disparaît, un mot de prive/mots-interdits.txt, un commit local pas encore validé.
Dernière ligne : « PUBLIER: oui » ou « PUBLIER: non » (code de sortie 0 ou 1).
"""
import argparse
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

RACINE = Path(__file__).resolve().parent
DOCS = RACINE / "docs"
AUTORISES = {"assets/duels.json", "assets/tendances.json", "assets/replays.json", "assets/chaines-videos.json", "assets/calendrier.json",
             "assets/region.json", "assets/championnats.json", "assets/cartes.json", "assets/nouvelles-videos.json", "assets/veille-chaines.json"}
VERDICT = re.compile(r'class="verdict [^"]*"><b[^>]*>[^<]*</b> ([^<]*)')
# Listes publiques de boutiques et de tournois : un mot précédé de « ~ » dans mots-interdits.txt y est admis
LISTES = {"assets/region.json", "assets/championnats.json", "docs/tournois.html", "docs/boutiques.html", "docs/recherche.json"}
MESSAGE = """chore(lorcana-site): mettre à jour les relevés

Publication automatique limitée : relevés, dates, replays et vidéos.
Contrôles de controle_publication.py passés.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"""


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=RACINE, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {a[0]} : {r.stderr.strip()}\nPUBLIER: non")
    return r.stdout


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.liens = set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.liens.append(a["href"])


def compte(mot: str, texte: str) -> int:
    return len(re.findall(rf"(?<!\w){re.escape(mot)}", texte)) if mot in texte else 0


def liens_morts() -> list:
    pages = {}
    for f in DOCS.glob("*.html"):
        pages[f.name] = Page()
        pages[f.name].feed(f.read_text(encoding="utf-8"))
    morts = []
    for nom, p in pages.items():
        for h in p.liens:
            if re.match(r"[a-z]+:|//", h):
                continue
            chemin, _, ancre = h.partition("#")
            chemin = unquote(chemin.partition("?")[0]) or nom
            if nom == "404.html":
                chemin = chemin.removeprefix("/") or "index.html"
            if chemin in ("./", "/"):
                chemin = "index.html"
            if not (DOCS / chemin).exists() or (ancre and chemin in pages and "=" not in ancre and unquote(ancre) not in pages[chemin].ids):
                morts.append(f"{nom} → {h}")
    return morts


def controler() -> tuple:
    """(raisons de ne pas publier, fichiers changés)"""
    non = []
    if git("branch", "--show-current").strip() != "main":
        non.append("la branche n'est pas main")
    git("fetch", "-q", "origin", "main")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
        non.append("main et origin/main diffèrent : des commits attendent une validation")
    # Régénérer d'abord : les pages publiées doivent correspondre aux données
    r = subprocess.run([sys.executable, "-I", str(RACINE / "site.py")], cwd=RACINE, capture_output=True, text=True)
    if r.returncode:
        non.append("site.py a échoué : " + (r.stderr.strip().splitlines() or ["?"])[-1])
    if "à revoir :" in r.stderr:      # message exact de site.py ; « revoir » seul trouvait a-revoir.html
        non.append("site.py signale des verdicts à revoir")
    changes = [(x[:2], x[3:].strip('"')) for x in git("-c", "core.quotePath=false", "status", "--porcelain", "-uall").splitlines()]
    # Absent de HEAD : pas suivi (« ?? ») ou déjà indexé (« A », ce que laisse une fusion non commitée)
    nouveaux = {f for etat, f in changes if "?" in etat or "A" in etat}
    for etat, f in changes:
        if "U" in etat or etat in ("AA", "DD"):
            non.append(f"conflit de fusion à régler : {f}")
            continue
        if "D" in etat or "R" in etat:
            non.append(f"fichier supprimé ou renommé : {f}")
        elif not f.startswith("docs/") and f not in AUTORISES:
            non.append(f"à relire par Alexandre : {f}")
        elif f.endswith(".json"):
            json.loads((RACINE / f).read_text(encoding="utf-8"))
        if f.startswith("docs/") and f.endswith(".html") and "D" not in etat:
            if f in nouveaux:
                non.append(f"nouvelle page : {f}")
            elif VERDICT.findall(git("show", f"HEAD:{f}")) != VERDICT.findall((RACINE / f).read_text(encoding="utf-8")):
                non.append(f"un verdict change : {f}")
    non += [f"lien interne mort : {x}" for x in liens_morts()]
    interdits = RACINE / "prive" / "mots-interdits.txt"
    if not interdits.exists():
        non.append("prive/mots-interdits.txt manque")
    else:
        mots = [m.strip().lower() for m in interdits.read_text(encoding="utf-8").splitlines() if m.strip() and not m.startswith("#")]
        for etat, f in changes:
            if not (RACINE / f).is_file():
                continue
            apres = (RACINE / f).read_bytes().decode("utf-8", "replace").lower()
            avant = "" if f in nouveaux else git("show", f"HEAD:{f}").lower()
            # Compter par fichier, pas par ligne : recherche.json tient sur une seule ligne. Le mot n'est jamais affiché.
            if any(compte(m.lstrip("~"), apres) > compte(m.lstrip("~"), avant) for m in mots if not (m.startswith("~") and f in LISTES)):
                non.append(f"un mot de prive/mots-interdits.txt arrive dans {f}")
    if len((DOCS / "cartes.json").read_bytes()) < 0.95 * len(git("show", "HEAD:docs/cartes.json").encode()):
        non.append("cartes.json a perdu plus de 5 % de sa taille")
    return non, [f for _, f in changes]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--commit", action="store_true", help="créer le commit local si tout passe")
    a = p.parse_args()
    non, changes = controler()
    for x in non[:40]:
        print("  non :", x)
    if not changes:
        print("Aucun changement.\nPUBLIER: non")
        sys.exit(1)
    if non:
        print(f"{len(non)} raison(s) d'attendre.\nPUBLIER: non")
        sys.exit(1)
    if a.commit:
        git("add", "--", *changes)
        git("commit", "-q", "-m", MESSAGE)
    print(f"{len(changes)} fichier(s) : relevés seulement, contrôles passés.\nPUBLIER: oui")


if __name__ == "__main__":
    main()
