"""Voix clonées du podcast et des vidéos : Chatterbox lit le texte avec le timbre du WAV reçu (TIMBRES de podcast.py).

Deux usages, lancés par podcast.py avec deux environnements Python à part :
    lire      liste JSON [{"texte", "sortie", "graine"}] sur l'entrée standard → un WAV par phrase
    ecouter   liste JSON [{"sortie"}] → les mots entendus par faster-whisper et leur minutage, en JSON sur la sortie standard
Le modèle peut sauter ou inventer des mots : podcast.py compare ce qui est entendu au texte et recommence si besoin.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")


def lire(travail: list, timbre: str) -> None:
    import torch
    import torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    sys.path.insert(0, str(Path(sys.prefix).parent))   # projet qui porte l'environnement Chatterbox
    from generer import couper_fin   # le modèle ajoute parfois un bruit après la phrase
    modele = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    modele.prepare_conditionals(timbre, exaggeration=0.5)
    for x in travail:
        torch.manual_seed(x["graine"])
        son = modele.generate(x["texte"], language_id="fr", exaggeration=0.5, cfg_weight=0.5).cpu()
        son = couper_fin(son, modele.sr)
        provisoire = x["sortie"] + ".tmp.wav"   # renommé une fois complet : un arrêt en cours ne laisse pas de fichier tronqué
        torchaudio.save(provisoire, son, modele.sr, encoding="PCM_S", bits_per_sample=16)
        os.replace(provisoire, x["sortie"])


def ecouter(travail: list) -> None:
    from faster_whisper import WhisperModel
    modele = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    entendu = []
    for x in travail:
        segments, _ = modele.transcribe(x["sortie"], language="fr", word_timestamps=True)
        entendu.append([[m.word.strip(), m.start, m.end] for s in segments for m in s.words])
    print(json.dumps(entendu, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "lire":
        lire(json.load(sys.stdin), sys.argv[2])
    else:
        ecouter(json.load(sys.stdin))
