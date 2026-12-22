"""Voix Pocket TTS (Kyutai) du podcast : lancé par podcast.py avec le Python de son environnement à part.

Lit sur l'entrée standard une liste JSON [{"voix": "estelle", "texte": "…", "sortie": "/chemin.wav"}]
et écrit un WAV 16 bits par réplique. Le modèle français est chargé une seule fois.
Environnement : ~/.local/share/lorcana-podcast/pocket-venv (pip install pocket-tts "tokenizers<1").
"""
import json
import sys

import numpy as np
import scipy.io.wavfile as wavfile
from pocket_tts import TTSModel


def main() -> None:
    travail = json.load(sys.stdin)
    modele = TTSModel.load_model(language="french_24l")
    etats = {}
    for r in travail:
        if r["voix"] not in etats:
            etats[r["voix"]] = modele.get_state_for_audio_prompt(r["voix"])
        son = modele.generate_audio(etats[r["voix"]], r["texte"]).numpy()
        wavfile.write(r["sortie"], modele.sample_rate, (np.clip(son, -1, 1) * 32767).astype(np.int16))


if __name__ == "__main__":
    main()
