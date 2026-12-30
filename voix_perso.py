"""Voix de Nicolas pour les Shorts : timbre « souriante » (30/12/2026), cloné en local par Chatterbox. Lancé par les video_*.py, avec le Python de essai-clonage-voix.

    echo '[{"texte": "…", "sortie": "/chemin.wav", "graine": 42}]' | ~/projets/essai-clonage-voix/.venv/bin/python -I voix_perso.py [--dry-run]
Une phrase = une génération ; les fins sont coupées par generer.py. L'enregistrement de référence reste sur ce PC, jamais dans Git.
"""
import json, os, sys, time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
sys.dont_write_bytecode = True
CLONE = Path(os.environ.get("VOIX_CLONE", Path.home() / "projets" / "essai-clonage-voix"))
REFERENCE = CLONE / "assets" / "reference-souriante.wav"
ENTRE_PHRASES = .22                      # secondes entre deux phrases d'une même réplique


def main():
    travail = json.load(sys.stdin)
    if "--dry-run" in sys.argv:
        return print("\n".join(x["texte"] for x in travail))
    sys.path.insert(0, str(CLONE))
    import generer as g
    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(6)
    r = g.REGLAGES["neutre"]
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    m.prepare_conditionals(str(REFERENCE), exaggeration=r["exaggeration"])
    for x in travail:
        t = time.time(); torch.manual_seed(x.get("graine", 42)); sons = []
        for p in g.phrases(x["texte"]):
            brut = m.generate(p, language_id="fr", **r).cpu()
            sons += [g.couper_fin(brut, m.sr, g.fin_du_texte(m)), torch.zeros(1, int(ENTRE_PHRASES * m.sr))]
        son = torch.cat(sons[:-1], -1)
        provisoire = x["sortie"] + ".tmp.wav"   # renommé une fois complet
        torchaudio.save(provisoire, son, m.sr, encoding="PCM_S", bits_per_sample=16)
        os.replace(provisoire, x["sortie"])
        print(f"LU {son.shape[-1] / m.sr:.1f} s en {time.time() - t:.0f} s : {x['texte']}", flush=True)


if __name__ == "__main__":
    main()
