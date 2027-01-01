"""L'identité de la chaîne YouTube, la même que celle de 19lore.fr (28/12/2026) : à charger par toute nouvelle vidéo, rien à lancer.

Ciel de nuit aux six aurores et observatoire, logo hexagonal, gardiens d'encre (gardiens.py) et emblèmes de decks (emblemes.py), or et crème.
Présentateurs : Comète et Pigment (presentateurs.py), aux deux encres du deck.
Voix : Jessica (Pocket TTS « estelle ») et Nicolas (Chatterbox, « Pierre » jusqu'au 29/12/2026), par podcast.lire_repliques().
Jamais : une goutte, un deck à une seule encre, l'ancienne voix « jean », un visuel Disney dans le dépôt.
"""
import math, random, subprocess
import strips as S
from presentateurs import ACTEURS_JS, acteur, bouche_voix, duo      # Comète (voix Nicolas) et Pigment (voix Jessica) : mode d'emploi dans presentateurs.py

NUIT, PANNEAU, OR, CREME, GRIS = "#130d2a", "#2c2150", "#ffd268", "#fff3dc", "#d9cfe8"
JUSTE, FAUX = "#1f6e45", "#8a2d42"
ENCRE = {q.lower().replace("é", "e"): t[1] for q, t in S.gardiens.TEINTES.items()}   # ambre, amethyste, emeraude, rubis, saphir, acier
MENTION = "Site de fan, non affilié à Disney ni à Ravensburger"
ASTRE = "M0 -12C1 -4 4 -1 12 0C4 1 1 4 0 12C-1 4 -4 1 -12 0C-4 -1 -1 -4 0 -12Z"      # l'étoile à quatre branches du site, rayon 12


def peindre_ciel(d, l, h, sol, tour=None, table=True):
    """d/ciel.png, une fois pour toutes : redessiner les aurores à chaque image serait lent. tour : (x, échelle) de l'observatoire. table=False : sans la ligne d'or du premier plan, quand du texte passe dessus."""
    (d / "ciel.html").write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{l}" height="{h}">{S.gardiens.nuit("ciel", l, h, sol, tour, .34, table)}</svg>', encoding="utf-8")
    subprocess.run(["google-chrome", "--headless=new", f"--user-data-dir={d}/profil-ciel", "--hide-scrollbars", f"--window-size={l},{h}", f"--screenshot={d}/ciel.png", (d / "ciel.html").as_uri()], check=True, capture_output=True, timeout=90)


def ciel(l, h):
    return f'<image href="ciel.png" width="{l}" height="{h}"/>'


def logo(x, y, cote):
    """Le logo, centré sur (x, y)."""
    return f'<g transform="translate({x - cote / 2} {y - cote / 2}) scale({cote / 32:.4f})">{S.LOGO}</g>'


def astre(x, y, r, plus=""):
    return f'<path transform="translate({x} {y}) scale({r / 12:.3f})" d="{ASTRE}" {plus}/>'


def scintillement(l, h, n=16):
    """n étoiles qui battent doucement : les éléments, à animer par SCINTILLE(t)."""
    r = random.Random(20)
    return "".join(astre(round(r.uniform(30, l - 30)), round(r.uniform(30, h)), r.uniform(9, 20), f'class="astre" fill="{OR if k % 3 else CREME}" opacity="0"') for k in range(n))


SCINTILLE = "document.querySelectorAll('.astre').forEach((e,k)=>e.setAttribute('opacity',Math.max(0,Math.sin(t*(1.1+k%4*.27)+k*2.4))**3*.9));"
