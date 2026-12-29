"""Compare les listes des grands decks entre deux tournois, et relève les résultats par carte sur 30 jours (assets/listes.json).

    python3 -I comparer_listes.py --dry-run             # affiche sans écrire
    python3 -I comparer_listes.py                       # chaque semaine ; puis : python3 -I site.py
    python3 -I comparer_listes.py --pages /tmp/pages    # garde les pages lues dans ce dossier, et relit celles qui y sont

Source : les pages publiques de Lorcanahunter (deux tournois, neuf archétypes), une pause entre deux requêtes. Jamais InkDecks.
Chaque semaine, seuls les résultats sur 30 jours bougent : le script affiche ce qui change depuis le relevé précédent.
Après un grand tournoi : changer TOURNOIS (l'ancien « après » devient « avant », s'il a au moins MINI listes par deck).

Limite de la source : la page d'un tournoi ne liste que ses 150 cartes les plus jouées. Une carte absente de ce tableau
n'est donc pas à 0 % : sa part est inconnue (null ici, « hors top 150 » sur le site).
"""
import argparse
import datetime
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SORTIE = RACINE / "assets" / "listes.json"
BASE = "https://lorcanahunter.com"
TOURNOIS = [
    {"nom": "Bangkok", "date": "2026-10-31", "chemin": "/tournament/18082/saka-saka-disney-lorcana-tcg-challenge-bangkok-2026-main-event"},
    {"nom": "Tampa", "date": "2026-12-18", "chemin": "/tournament/19987/pastimes-events-disney-lorcana-challenge-friday-main-event-1"},
]
# guide : (numéro de la page de l'archétype, nom du deck dans la page d'un tournoi)
DECKS = {
    "detectives": (7958, "Detective (Ambre / Saphir)"), "circle": (7939, "Reanimator (Ambre / Émeraude)"),
    "evasif": (7940, "Émeraude / Acier"), "princesses": (7938, "Aggro (Ambre / Émeraude)"),
    "amethyste-acier": (7945, "Améthyste / Acier"), "ambre-amethyste": (7935, "Améthyste / Ambre"),
    "leviathan": (7942, "Émeraude / Rubis"), "retro": (7941, "Rétro-Fusil (Améthyste / Émeraude)"),
    "ambre-acier": (7950, "Ambre / Acier"),
}
MINI = 20          # listes par tournoi : en dessous, un pourcentage ne veut rien dire
PAUSE = 2          # secondes entre deux pages
SEMAINES = 12      # relevés hebdomadaires gardés


def page(chemin: str, dossier) -> str:
    f = dossier / (re.sub(r"\W+", "-", chemin).strip("-")[:60] + ".html") if dossier else None
    if f and f.exists():
        return f.read_text(encoding="utf-8")
    req = urllib.request.Request(BASE + chemin, headers={"User-Agent": "Mozilla/5.0 (site de fan, lecture hebdomadaire)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        t = r.read().decode("utf-8")
    time.sleep(PAUSE)
    if f:
        f.write_text(t, encoding="utf-8")
    return t


def plat(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def texte(h: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", "", h, flags=re.S)))).strip()


def tournoi(t: str, connues: dict) -> tuple:
    """({deck: (nombre de listes, {carte: %})}, cartes du tableau)"""
    noms = {}
    for i, ligne in re.findall(r'<tr class="[^"]*" data-id="(\d+)"(.*?)</tr>', t, re.S):
        x = re.search(r'cs-name">(.*?)</td>', ligne, re.S)
        nom = texte(x[1]) if x else ""
        noms[i] = connues.get(plat(nom)) or sys.exit(f"carte inconnue de docs/cartes.json : {nom!r}")
    decks = [texte(x) for x in re.findall(r'<option value="\d+">([^<]*·[^<]*)', t)]
    brut = re.search(r"data-cs-groups[^>]*>(.*?)</script>", t, re.S) or sys.exit("tableau des cartes introuvable : la page du tournoi a changé")
    groupes = json.loads(html.unescape(brut[1]))
    if len(decks) != len(groupes) or len(noms) < 100:
        sys.exit(f"page de tournoi inattendue : {len(decks)} decks, {len(groupes)} groupes, {len(noms)} cartes")
    return ({re.sub(r" · \d+$", "", d): (g["decks"], {noms[i]: round(100 * n / g["decks"]) for i, n in g["cards"].items() if i in noms})
             for d, g in zip(decks, groupes)}, set(noms.values()))


def archetype(t: str, connues: dict) -> tuple:
    """(listes sur 30 jours, phases finales, {carte: [présence %, taux de phase finale rapporté à la moyenne du deck]})"""
    t = re.sub(r"\s+", " ", t)
    seul, cartes = texte(t), {}
    n, k = re.search(r"Decks joués (\d+)", seul), re.search(r"(\d+) top cuts?", seul)
    for nom, bloc in re.findall(r'data-cat="[a-z]+" title="([^"]+)" class="bico-card(.*?)</a>', t, re.S):
        c = re.search(r"(\d+)%\s+(\d+\.\d\d)x", texte(bloc))
        if c and plat(html.unescape(nom)) in connues:
            cartes.setdefault(connues[plat(html.unescape(nom))], [int(c[1]), float(c[2])])
    if not (n and k and len(cartes) >= 20):
        sys.exit("page d'archétype inattendue : elle a sans doute changé")
    return int(n[1]), int(k[1]), cartes


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="affiche sans écrire")
    p.add_argument("--pages", type=Path, help="dossier où garder et relire les pages")
    a = p.parse_args()
    if a.pages:
        a.pages.mkdir(parents=True, exist_ok=True)
    connues = {plat(c["en"]): c["en"] for c in json.loads((RACINE / "docs" / "cartes.json").read_text(encoding="utf-8"))["cartes"]}
    ancien = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {"historique": []}
    (avant, vues_a), (apres, vues_b) = (tournoi(page(x["chemin"], a.pages), connues) for x in TOURNOIS)
    aujourdhui, decks, semaine = datetime.date.today().isoformat(), {}, {}
    veille = next((h for h in ancien["historique"] if h["date"] < aujourdhui), None)
    for slug, (num, nom) in DECKS.items():
        n30, finales, resultats = archetype(page(f"/archetype/{num}", a.pages), connues)
        (na, ca), (nb, cb) = avant.get(nom, (0, {})), apres.get(nom, (0, {}))
        d = {"archetype": num, "listes30": n30, "finales30": finales, "resultats": {c: v for c, v in resultats.items() if v[0] >= 10}}
        if min(na, nb) >= MINI:
            d |= {"listes": [na, nb], "cartes": {c: [ca.get(c, 0) if c in vues_a else None, cb.get(c, 0) if c in vues_b else None]
                                                for c in sorted(set(ca) | set(cb)) if max(ca.get(c, 0), cb.get(c, 0)) >= 10}}
        decks[slug] = d
        semaine[slug] = {c: v[0] for c, v in d["resultats"].items()}
        print(f"{slug} : {na} listes à {TOURNOIS[0]['nom']}, {nb} à {TOURNOIS[1]['nom']}" + ("" if "cartes" in d else f" (moins de {MINI} : pas de comparaison)")
              + f" ; sur 30 jours, {n30} listes et {finales} phases finales")
        if veille and slug in veille["decks"]:
            v = veille["decks"][slug]
            bouge = sorted(((semaine[slug].get(c, 0) - v.get(c, 0), c) for c in set(v) | set(semaine[slug])), key=lambda x: -abs(x[0]))
            for ecart, c in [x for x in bouge if abs(x[0]) >= 10][:6]:
                print(f"    depuis le {veille['date']} : {c} {ecart:+d} points")
    sortie = {"_note": "Écrit par comparer_listes.py. cartes : % des listes à chaque tournoi, null = hors des 150 cartes les plus jouées (part inconnue). "
                       "resultats : [présence %, taux de phase finale rapporté à la moyenne du deck] sur 30 jours.",
              "releve": aujourdhui, "tournois": [{"nom": x["nom"], "date": x["date"], "url": BASE + x["chemin"]} for x in TOURNOIS], "decks": decks,
              "historique": ([{"date": aujourdhui, "decks": semaine}] + [h for h in ancien["historique"] if h["date"] != aujourdhui])[:SEMAINES]}
    if a.dry_run:
        print("--dry-run : rien n'est écrit")
        return
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"') + "\n", encoding="utf-8")
    print(f"écrit : {SORTIE.relative_to(RACINE)}, puis python3 -I site.py")


if __name__ == "__main__":
    main()
