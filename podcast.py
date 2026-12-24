#!/usr/bin/env python3
"""Podcast du site : lit assets/podcast.json et fabrique le MP3 de chaque épisode avec Piper (voix locale, gratuite).

    python3 -I podcast.py --dry-run     # ce qui serait fait
    python3 -I podcast.py               # MP3 manquants, puis rangement
    python3 -I podcast.py --refaire ID  # régénère un épisode (texte corrigé)
    python3 -I site.py                  # ensuite : page podcast.html et flux podcast.xml

Pour chaque épisode : un WAV par chapitre (Piper), un silence entre les chapitres, puis un MP3 mono
avec ffmpeg, ses tags et ses chapitres. Écrit docs/podcast/<id>.mp3 et docs/podcast/<id>.json
(durée, taille, début de chaque chapitre), que site.py lit.
Seuls les GARDER derniers épisodes restent dans docs/ : les plus anciens MP3 vont dans
~/projets/archives/lorcana-podcast/ (déplacés, jamais effacés).

Piper : venv ~/.local/share/lorcana-podcast/venv (pip install piper-tts), voix fr_FR-upmc-medium
dans ~/.local/share/lorcana-podcast/voix. Autres chemins : PODCAST_PIPER, PODCAST_VOIX.

Moteur (PODCAST_MOTEUR) : « pocket » par défaut, Pocket TTS de Kyutai (podcast_pocket.py, lancé avec le Python
de ~/.local/share/lorcana-podcast/pocket-venv), plus naturel ; « piper » en secours, plus rapide.

Duo : un paragraphe qui commence par « Jessica : » ou « Pierre : » est lu par cette voix (ANIMATEURS) ;
sans nom, par la première. Le titre du chapitre est lu par la première voix.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SOURCE = RACINE / "assets" / "podcast.json"
SORTIE = RACINE / "docs" / "podcast"
ARCHIVES = Path.home() / "projets" / "archives" / "lorcana-podcast"
DONNEES = Path.home() / ".local" / "share" / "lorcana-podcast"
PIPER = Path(os.environ.get("PODCAST_PIPER", DONNEES / "venv" / "bin" / "piper"))
VOIX = Path(os.environ.get("PODCAST_VOIX", DONNEES / "voix" / "fr_FR-upmc-medium.onnx"))
ANIMATEURS = {"Jessica": "0", "Pierre": "1"}   # nom écrit dans le texte → locuteur de la voix upmc (Piper)
VOIX_POCKET = {"Jessica": "estelle", "Pierre": "jean"}   # voix du catalogue Pocket TTS
POCKET = Path(os.environ.get("PODCAST_POCKET", DONNEES / "pocket-venv" / "bin" / "python"))
MOTEUR = os.environ.get("PODCAST_MOTEUR", "pocket" if POCKET.exists() else "piper")
NOM = re.compile(r"^(" + "|".join(ANIMATEURS) + r") : ")
SILENCE_REPLIQUE = 0.25  # secondes entre deux répliques
GARDER = 4
VITESSE = "1.04"        # Piper : plus grand = plus lent
BRUIT = "0.72"           # Piper noise-scale : plus de variations d'intonation (défaut 0.667)
BRUIT_RYTHME = "0.92"    # Piper noise-w : durée des sons moins régulière, débit moins mécanique (défaut 0.8)
SILENCE_PHRASE = "0.42"  # secondes après chaque phrase
SILENCE_CHAPITRE = 0.5   # secondes de silence de part et d'autre du carillon entre deux chapitres
# Carillon d'encre : trois notes cristallines qui s'éteignent (synthétisées par ffmpeg, aucun son emprunté)
CARILLON = ("0.22*sin(2*PI*1318.5*t)*exp(-5*t)"
            "+0.18*sin(2*PI*1760*(t-0.11))*exp(-5*(t-0.11))*gte(t,0.11)"
            "+0.16*sin(2*PI*2637*(t-0.22))*exp(-4*(t-0.22))*gte(t,0.22)"
            "+0.05*sin(2*PI*3520*(t-0.22))*exp(-6*(t-0.22))*gte(t,0.22)")
# Voix plus chaude : coupe le grave inutile, un peu de corps, moins de sifflement, compression douce,
# une très petite pièce (réverbération courte) et le volume des podcasts (-16 LUFS)
MIXAGE = ("highpass=f=70,equalizer=f=200:t=q:w=1:g=2.5,equalizer=f=6500:t=q:w=1.2:g=-2.5,"
          "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,aecho=0.9:0.7:23|41:0.12|0.07,"
          "loudnorm=I=-16:TP=-1.5:LRA=9")
DEBIT = "56k"            # MP3 mono : la voix reste nette, environ 0,4 Mo par minute


def duree(fichier: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(fichier)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


ENCRES = "Ambre|Améthyste|Émeraude|Rubis|Saphir|Acier"
RETOUCHES = [   # pour la voix seulement : le texte de la page reste tel quel
    (re.compile(rf"\b({ENCRES}) ({ENCRES})\b"), r"\1 et \2"),   # « Rubis Émeraude » se fondait en un mot
    (re.compile(r"\b[Ll]e méta\b"), "le métagame"),                 # « méta » s'entendait « métal »
]


def pour_la_voix(texte: str) -> str:
    for motif, remplacement in RETOUCHES:
        texte = motif.sub(remplacement, texte)
    return texte


def repliques(titre: str, paragraphes: list) -> list:
    """[(animateur, texte)] : le titre puis les paragraphes, les répliques voisines du même animateur regroupées."""
    premier = next(iter(ANIMATEURS))
    sortie = [(premier, f"{titre}.")]
    for p in paragraphes:
        m = NOM.match(p)
        qui, texte = (m.group(1), p[m.end():]) if m else (premier, p)
        if sortie[-1][0] == qui:
            sortie[-1] = (qui, sortie[-1][1] + "\n" + texte)
        else:
            sortie.append((qui, texte))
    return sortie


def lire_chapitre(titre: str, paragraphes: list, wav: Path) -> None:
    morceaux = [wav.with_name(f"{wav.stem}-{n:02d}.wav") for n, _ in enumerate(repliques(titre, paragraphes))]
    if MOTEUR == "pocket":   # une seule fois le modèle par chapitre
        travail = [{"voix": VOIX_POCKET[qui], "texte": pour_la_voix(texte), "sortie": str(b)}
                   for (qui, texte), b in zip(repliques(titre, paragraphes), morceaux)]
        subprocess.run([str(POCKET), str(RACINE / "podcast_pocket.py")], input=json.dumps(travail), text=True,
                       check=True, capture_output=True)
    multi = MOTEUR == "piper" and "speaker_id_map" in json.loads(Path(f"{VOIX}.json").read_text(encoding="utf-8"))
    for (qui, texte), bout in zip(repliques(titre, paragraphes), morceaux):
        if MOTEUR == "pocket":
            continue
        subprocess.run([str(PIPER), "-m", str(VOIX), "-f", str(bout), "--length-scale", VITESSE,
                        "--noise-scale", BRUIT, "--noise-w-scale", BRUIT_RYTHME, "--sentence-silence", SILENCE_PHRASE]
                       + (["-s", ANIMATEURS[qui]] if multi else []),
                       input=pour_la_voix(texte), text=True, check=True, capture_output=True)
    entrees = sum((["-i", str(m)] for m in morceaux), [])
    filtre = "".join(f"[{i}]apad=pad_dur={SILENCE_REPLIQUE}[a{i}];" for i in range(len(morceaux)))
    filtre += "".join(f"[a{i}]" for i in range(len(morceaux))) + f"concat=n={len(morceaux)}:v=0:a=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entrees, "-filter_complex", filtre, "-c:a", "pcm_s16le", str(wav)], check=True)


def fabriquer(ep: dict) -> None:
    with tempfile.TemporaryDirectory(prefix="podcast-") as tmp:
        tmp = Path(tmp)
        silence = tmp / "silence.wav"
        morceaux, debuts, t = [], [], 0.0
        for i, ch in enumerate(ep["chapitres"]):
            wav = tmp / f"c{i:02d}.wav"
            lire_chapitre(ch["titre"], ch["texte"], wav)
            if i == 0:   # même format que la voix pour la concaténation : silence, puis carillon entouré de silence
                taux = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate", "-of", "csv=p=0", str(wav)],
                                      capture_output=True, text=True, check=True).stdout.strip()
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"atrim=0:0,apad=pad_dur={SILENCE_CHAPITRE}", str(silence)], check=True)
                carillon = tmp / "carillon.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc={CARILLON.replace(',', chr(92) + ',')}:s={taux}:d=1.4", "-ac", "1",
                                "-c:a", "pcm_s16le", str(carillon)], check=True)
                morceaux.append(carillon)   # le carillon ouvre aussi l'épisode
                t += duree(carillon)
            else:
                morceaux += [silence, carillon, silence]
                t += 2 * SILENCE_CHAPITRE + duree(carillon)
            debuts.append(round(t, 2))
            morceaux.append(wav)
            t += duree(wav)
            print(f"  chapitre {i + 1}/{len(ep['chapitres'])} : {ch['titre']} ({duree(wav):.0f} s)")
        liste = tmp / "liste.txt"
        liste.write_text("".join(f"file '{m}'\n" for m in morceaux), encoding="utf-8")
        meta = tmp / "meta.txt"   # chapitres ID3, lus par les applis de podcast
        lignes = [";FFMETADATA1"]
        fins = debuts[1:] + [round(t, 2)]
        for ch, d, f in zip(ep["chapitres"], debuts, fins):
            lignes += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(d * 1000)}", f"END={int(f * 1000)}", f"title={ch['titre']}"]
        meta.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        SORTIE.mkdir(parents=True, exist_ok=True)
        mp3 = SORTIE / f"{ep['id']}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), "-i", str(meta),
                        "-map_metadata", "1", "-map_chapters", "1", "-af", MIXAGE, "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", DEBIT,
                        "-id3v2_version", "3", "-metadata", f"title={ep['titre']}", "-metadata", "artist=19 Lore (19lore.fr)",
                        "-metadata", "album=L'Encre du lundi", "-metadata", f"date={ep['date'][:4]}", "-metadata", "genre=Podcast",
                        str(mp3)], check=True)
    info = {"duree": round(duree(mp3)), "octets": mp3.stat().st_size, "debuts": debuts}
    (SORTIE / f"{ep['id']}.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    print(f"  → {mp3.relative_to(RACINE)} : {info['duree'] // 60} min {info['duree'] % 60:02d} s, {info['octets'] / 1e6:.1f} Mo")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--refaire", metavar="ID", help="régénérer cet épisode même si son MP3 existe")
    a = p.parse_args()

    episodes = sorted(json.loads(SOURCE.read_text(encoding="utf-8"))["episodes"], key=lambda e: e["date"], reverse=True)
    if len({e["id"] for e in episodes}) != len(episodes):
        raise SystemExit("assets/podcast.json : deux épisodes ont le même id")
    if a.refaire and a.refaire not in {e["id"] for e in episodes}:
        raise SystemExit(f"épisode inconnu : {a.refaire}")
    gardes = episodes[:GARDER]
    a_faire = [e for e in gardes if a.refaire == e["id"] or not (SORTIE / f"{e['id']}.mp3").exists()]
    vieux = [f for f in sorted(SORTIE.glob("*.mp3")) if f.stem not in {e["id"] for e in gardes}] if SORTIE.exists() else []

    for e in a_faire:
        mots = sum(len(t.split()) for c in e["chapitres"] for t in c["texte"])
        print(f"à fabriquer : {e['id']} « {e['titre']} » ({mots} mots, environ {mots / 140:.0f} min)")
    for f in vieux:
        print(f"à archiver : {f.relative_to(RACINE)} → {ARCHIVES}")
    if not a_faire and not vieux:
        print("rien à faire : les MP3 sont à jour")
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    if a_faire and MOTEUR == "pocket":
        print(f"moteur : Pocket TTS ({', '.join(f'{k} = {v}' for k, v in VOIX_POCKET.items())}), environ 2,5 fois la durée de l'épisode")
    elif a_faire and not (PIPER.exists() and VOIX.exists()):
        raise SystemExit(f"Piper ou la voix manque : {PIPER}, {VOIX} (voir l'aide : python3 -I podcast.py -h)")
    for e in a_faire:
        print(f"{e['id']} :")
        fabriquer(e)
    for f in vieux:
        ARCHIVES.mkdir(parents=True, exist_ok=True)
        for x in (f, f.with_suffix(".json")):
            if x.exists():
                shutil.move(str(x), str(ARCHIVES / x.name))
        print(f"archivé : {f.name}")
    print("ensuite : python3 -I site.py")


if __name__ == "__main__":
    main()
