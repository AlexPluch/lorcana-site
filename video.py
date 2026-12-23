"""Fabrique une vidéo verticale (MP4 1080 × 1920, 12 dessins par seconde) à partir d'un épisode dessiné par du code.

python3 video.py <épisode> [--dry-run] [--images 1,2.5,7]   → prive/videos/<épisode>.mp4 (hors Git)
Dessins, minutage et partition : un module video_*.py par épisode, photographiés par Chrome (rendu.mjs, Node). Sons : synthétisés ici, aucun échantillon extérieur. Assemblage : ffmpeg.
"""
import argparse, array, math, random, subprocess, tempfile, wave
from pathlib import Path
import video_hors_d_atteinte, video_main_cachee, video_pioche_parfaite

ICI = Path(__file__).resolve().parent
EPISODES = {m.ID: m for m in (video_main_cachee, video_pioche_parfaite, video_hors_d_atteinte)}
F, IPS = 44100, 12
hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)


class Piste:
    def __init__(self, duree):
        self.s = [0.0] * int(duree * F)
        self.h = random.Random(7)

    def poser(self, t, duree, onde, vol):
        """onde(x secondes, i) → [-1, 1]."""
        a = int(t * F)
        for i in range(min(int(duree * F), len(self.s) - a)):
            self.s[a + i] += vol * onde(i / F, i)

    def pizz(self, t, midi, vol=.16):
        f = hz(midi)
        self.poser(t, .42, lambda x, i: math.exp(-9 * x) * min(1, x * 400) * (math.sin(2 * math.pi * f * x) + .45 * math.sin(4 * math.pi * f * x) * math.exp(-8 * x) + .2 * math.sin(6 * math.pi * f * x) * math.exp(-14 * x)), vol)

    def plop(self, t, vol=.3, base=420):
        self.poser(t, .12, lambda x, i: math.exp(-28 * x) * math.sin(2 * math.pi * (base * x + 2600 * x * x)), vol)

    def souffle(self, t, duree, vol, grave=.12):
        """Bruit filtré (passe-bas à un pôle) en cloche : carte qui glisse."""
        e = [0.0]
        def onde(x, i):
            e[0] += grave * (self.h.uniform(-1, 1) - e[0])
            return e[0] * math.sin(math.pi * x / duree) ** 2 * .95
        self.poser(t, duree, onde, vol)

    def choc(self, t, vol=.6):
        self.poser(t, .22, lambda x, i: math.exp(-22 * x) * math.sin(2 * math.pi * (95 * x - 110 * x * x)) + .35 * math.exp(-90 * x) * self.h.uniform(-1, 1), vol)

    def voix(self, t, duree, midi, vol, bouche=(780, 1250, 2700), glisse=0.0):
        """Petite voix « la » : harmoniques pondérées par trois résonances, avec un vibrato."""
        f = hz(midi)
        n = [k for k in range(1, 16) if k * f < 7000]
        amp = [sum(g / (1 + ((k * f - c) / l) ** 2) for c, g, l in zip(bouche, (1, .6, .25), (140, 180, 300))) / k ** .4 + (.35 if k == 1 else 0) for k in n]
        total = sum(amp)
        ph = [0.0]
        def onde(x, i):
            ph[0] += 2 * math.pi * f * (1 + .012 * math.sin(2 * math.pi * 6 * x) * min(1, x * 5) + glisse * x) / F
            env = min(1, x * 30) * min(1, (duree - x) * 18)
            return env * sum(a * math.sin(k * ph[0]) for k, a in zip(n, amp)) / total * 1.8
        self.poser(t, duree, onde, vol)

    def toux(self, t, vol=.55):
        e = [0.0, 0.0]
        def onde(x, i):
            e[0] += .22 * (self.h.uniform(-1, 1) - e[0]); e[1] += .03 * (e[0] - e[1])
            return (e[0] - e[1]) * 2.4 * math.exp(-13 * x) * min(1, x * 160) + .5 * math.exp(-17 * x) * math.sin(2 * math.pi * (300 * x - 420 * x * x))
        self.poser(t, .27, onde, vol)

    def ecrire(self, chemin):
        crete = max(abs(x) for x in self.s)
        k = .89 / crete
        with wave.open(str(chemin), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(F)
            w.writeframes(array.array("h", (int(32767 * math.tanh(1.15 * x * k) / math.tanh(1.15) * .92) for x in self.s)).tobytes())


def pour_le_site(episode, sortie, simulation):
    dossier = ICI / "docs" / "videos"
    film, attente = dossier / sortie.name, dossier / (sortie.stem + ".jpg")
    print(f"{film.relative_to(ICI)} (720 × 1280) et {attente.name}")
    if simulation:
        return
    if not sortie.exists():
        raise SystemExit(f"lancer d'abord python3 video.py {episode.ID}")
    dossier.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", sortie, "-vf", "scale=720:-2:flags=lanczos", "-c:v", "libx264", "-crf", "24", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", film], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(episode.ATTENTE), "-i", sortie, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "5", attente], check=True)
    print(f"ok : {film.stat().st_size / 1e6:.1f} Mo, image {attente.stat().st_size / 1e3:.0f} ko")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("episode", choices=EPISODES, help="épisode à fabriquer")
    a.add_argument("--dry-run", action="store_true", help="dit ce qui serait fabriqué, n'écrit rien")
    a.add_argument("--site", action="store_true", help="prépare la version du site (MP4 allégé et image d'attente dans docs/videos/) à partir de la vidéo déjà fabriquée")
    a.add_argument("--images", help="planche de contrôle à ces secondes (1,2.5,7) au lieu de la vidéo")
    o = a.parse_args()
    episode = EPISODES[o.episode]
    sortie = ICI / "prive" / "videos" / f"{episode.ID}.mp4"
    cible = sortie.with_name("planche.jpg") if o.images else sortie
    if o.site:
        return pour_le_site(episode, sortie, o.dry_run)
    print(f"{cible.relative_to(ICI)} : {episode.DUREE:g} s, {round(episode.DUREE * IPS)} dessins")
    if o.dry_run:
        return
    cible.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "i").mkdir()
        (d / "page.html").write_text(episode.page((ICI / "assets/polices/manjari-bold.woff2").as_uri()), encoding="utf-8")
        rendu = subprocess.Popen(["node", ICI / "rendu.mjs", d / "page.html", d / "i", "1080", "1920", str(IPS), o.images or str(episode.DUREE)])
        if not o.images:
            piste = Piste(episode.DUREE)
            episode.bande_son(piste)
            piste.ecrire(d / "son.wav")
        if rendu.wait():
            raise SystemExit("le rendu des images a échoué")
        if o.images:
            n = len(o.images.split(","))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", d / "i/%04d.jpg", "-vf", f"scale=360:-1,tile={min(n, 6)}x{-(-n // 6)}", "-frames:v", "1", cible], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(IPS), "-i", d / "i/%04d.jpg", "-i", d / "son.wav", "-r", "24", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-af", "volume=5dB,alimiter=limit=0.8:level=false", "-ar", "44100", "-movflags", "+faststart", "-shortest", cible], check=True)
    print(f"ok : {cible.stat().st_size / 1e6:.1f} Mo")


if __name__ == "__main__":
    main()
