#!/usr/bin/env python3
"""Sous-titres de vidéos YouTube en texte simple, un repère [min:s] par minute, pour lire une vidéo sans la regarder.

    python3 -I sous_titres.py --dossier /chemin/temporaire ID [ID ou lien...]
    python3 -I sous_titres.py --dossier /chemin/temporaire --dry-run ID

Prend les sous-titres dans la langue parlée (ceux écrits à la main, sinon les automatiques), jamais une traduction.
Écrit <ID>.txt (titre, chaîne, date, lien, description, puis le texte) dans le dossier donné : un dossier temporaire, jamais le dépôt.
Une vidéo à la fois, avec une pause : YouTube refuse les demandes trop rapprochées.
Dernière ligne : « SOUS-TITRES: n sur m ». Code 1 si une vidéo manque (direct en cours, pas de sous-titres, erreur) ; la raison est affichée.
"""
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent
PAUSE = 2


def identifiant(x: str) -> str:
    m = re.fullmatch(r"(?:https?://\S*?(?:youtu\.be/|v=|/shorts/|/live/))?([\w-]{11})(?:[?&#]\S*)?", x)
    if not m:
        raise argparse.ArgumentTypeError(f"identifiant ou lien YouTube illisible : {x}")
    return m[1]


def piste(infos: dict) -> tuple:
    """(code de langue, automatique ?) de la piste dans la langue parlée, ou (None, False)."""
    langue = (infos.get("language") or "").split("-")[0]
    main, auto = infos.get("subtitles") or {}, infos.get("automatic_captions") or {}
    for code in main:
        if langue and code.split("-")[0] == langue:
            return code, False
    originales = [c for c in auto if c.endswith("-orig")]           # une vidéo doublée en a plusieurs
    for code in originales:
        if not langue or code.split("-")[0] == langue:
            return code, True
    return (langue, True) if langue in auto else (None, False)


def nettoyer(vtt: str) -> str:
    """Le texte sans balises ni lignes répétées, avec un repère de temps par minute."""
    sortie, derniere, t, repere = [], "", 0, -60
    for ligne in vtt.splitlines():
        m = re.match(r"(?:(\d+):)?(\d+):(\d+)\.\d+ -->", ligne)
        if m:
            t = int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3])
            continue
        if ligne.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        texte = html.unescape(re.sub(r"<[^>]+>", "", ligne)).strip()
        if not texte or texte == derniere:
            continue
        derniere = texte
        if t - repere >= 60:
            sortie.append(f"\n[{t // 60}:{t % 60:02d}]")
            repere = t
        sortie.append(texte)
    return " ".join(sortie).strip()


def yt_dlp(*options: str) -> subprocess.CompletedProcess:
    return subprocess.run(["yt-dlp", "--no-warnings", "--skip-download", *options], capture_output=True, text=True, timeout=90)


def traiter(vid: str, dossier: Path, simulation: bool) -> str:
    """Écrit <vid>.txt ; rend une chaîne vide si tout va bien, sinon la raison de l'échec."""
    r = yt_dlp("-J", f"https://www.youtube.com/watch?v={vid}")
    if r.returncode or not r.stdout.strip():
        return (r.stderr.strip().splitlines() or ["yt-dlp n'a rien rendu"])[-1]
    infos = json.loads(r.stdout)
    titre = f'{infos.get("channel")} | {infos.get("title")} | {infos.get("duration_string") or "?"}'
    print(f"{vid} | {titre}")
    if infos.get("live_status") in ("is_live", "is_upcoming"):
        return "direct en cours ou à venir : à relire une fois terminé"
    code, auto = piste(infos)
    if not code:
        return "pas de sous-titres dans la langue parlée"
    print(f'  piste {code}{" (automatique)" if auto else ""}')
    if simulation:
        return ""
    with tempfile.TemporaryDirectory() as tmp:
        fiche = Path(tmp) / "infos.json"
        fiche.write_text(r.stdout, encoding="utf-8")
        r = yt_dlp("--load-info-json", str(fiche), "--write-auto-subs" if auto else "--write-subs", "--sub-langs", code, "--sub-format", "vtt", "-o", str(Path(tmp) / "v"))
        vtt = next(Path(tmp).glob("v*.vtt"), None)
        if not vtt:
            return (r.stderr.strip().splitlines() or ["sous-titres non reçus"])[-1]
        texte = nettoyer(vtt.read_text(encoding="utf-8"))
    d = infos.get("upload_date") or ""
    sortie = dossier / f"{vid}.txt"
    sortie.write_text(f'{titre}\n{d[:4]}-{d[4:6]}-{d[6:]} | https://youtu.be/{vid} | sous-titres {code}{", automatiques : noms de cartes et chiffres à vérifier" if auto else ""}\n\n'
                      f'## Description\n{infos.get("description") or ""}\n\n## Texte\n{texte}\n', encoding="utf-8")
    print(f"  {sortie} ({len(texte.split())} mots)")
    return ""


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("videos", nargs="+", type=identifiant, help="identifiants ou liens YouTube")
    p.add_argument("--dossier", required=True, type=Path, help="dossier temporaire où écrire les textes")
    p.add_argument("--dry-run", action="store_true", help="dit quelle piste serait lue, n'écrit rien")
    a = p.parse_args()
    dossier = a.dossier.resolve()
    if dossier.is_relative_to(RACINE) and not dossier.is_relative_to(RACINE / "prive"):
        p.error("le dossier est dans le dépôt : choisir un dossier temporaire")
    if not a.dry_run:
        dossier.mkdir(parents=True, exist_ok=True)
    reussies = 0
    for k, vid in enumerate(a.videos):
        if k:
            time.sleep(PAUSE)
        try:
            raison = traiter(vid, dossier, a.dry_run)
        except (subprocess.TimeoutExpired, ValueError) as erreur:
            raison = f"erreur : {erreur}"
        if raison:
            print(f"  MANQUE {vid} : {raison}")
        reussies += not raison
    print(f"SOUS-TITRES: {reussies} sur {len(a.videos)}")
    return 0 if reussies == len(a.videos) else 1


if __name__ == "__main__":
    sys.exit(main())
