#!/usr/bin/env python3
"""Veille vidéo sans compte YouTube : page « Nouvelles vidéos » (nouvelles.html).

    python3 -I nouvelles_videos.py --dry-run               # affiche, n'écrit rien
    python3 -I nouvelles_videos.py                         # lit les chaînes connues (flux RSS publics), écrit assets/nouvelles-videos.json
    python3 -I nouvelles_videos.py --decouvrir [--dry-run] # cherche aussi de nouvelles chaînes (recherche publique, yt-dlp)

Ni compte, ni clé, ni abonnement. Le registre des chaînes est assets/veille-chaines.json, qui évolue tout seul avec --decouvrir :
  essai    chaîne trouvée par la recherche, avec au moins SEUIL vidéos de compétition en 45 jours et PART de ses vidéos Lorcana
  suivie   essai confirmé au bout de 30 jours, ou chaîne choisie à la main
  sommeil  rien d'utile depuis 120 jours ; relue à chaque découverte, réveillée si elle repart
  ecartee  hors sujet ; réexaminée au bout de 60 jours si la recherche la retrouve. « "manuel": true » : décision d'Alexandre, jamais changée
Les playlists de prive/playlists.tsv (hors de Git : identifiant<TAB>nom) sont lues aussi : une chaîne inconnue qui y apparaît est examinée comme les autres.
Les recherches fixes sont dans « requetes » ; celles des grands tournois se déduisent de calendrier.json.
"""
import argparse
import datetime
import html
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE))
from chaines import SENSIBLE  # noqa: E402

REGISTRE = RACINE / "assets" / "veille-chaines.json"
SORTIE = RACINE / "assets" / "nouvelles-videos.json"
JOURS, SEUIL, PART = 14, 2, .25       # jours affichés ; vidéos utiles et part des vidéos Lorcana pour entrer à l'essai
AUJ = datetime.date.today()
LORCANA = re.compile(r"lorcana|illumineer|illumineur", re.I)
# Hors sujet pour un site de compétition : ouvertures, collection, prix, concours, autres jeux
HORS = re.compile(r"advent|calendrier de l|pack ?opening|unbox|opening|ouverture|\bouvre|giveaway|rip ?'?n'? ?ship|pok[eé]mon|one piece|riftbound|star wars|\bswu\b|flesh and blood|"
                  r"market|buyout|cheap|\bbuy(ing)?\b|\bdeals?\b|undervalued|collect|enchant|iconic|\bpsa\b|graded|\bprix\b|price|invest|booster|display|\bbox\b|\btroves?\b|spoiler|reveal|#shorts", re.I)
_liste = RACINE / "prive" / "mots-interdits.txt"
INTERDITS = [m.strip().lower().lstrip("~") for m in _liste.read_text(encoding="utf-8").splitlines() if m.strip() and not m.startswith("#")] if _liste.exists() else []
FRANCAIS = re.compile(r"\b(le|les|des|une|du|avec|notre|et|est|pour|sur|mon|je|on|au|aux|contre)\b", re.I)
TYPES = [("tournoi", re.compile(r"\bdlc\b|challenge|\bccq|\bcq\b|champion|\bchamps?\b|finals?\b|finale|\bround|\bronde|\br\d{1,2}\b|\btop ?(4|8|16|32|64)\b|qualif|worlds?\b|mondiaux|tourn(oi|ament)|restream|recast|swiss", re.I)),
         ("deck", re.compile(r"\bdecks?\b|decklist|guide|match ?-?ups?|\bm[eé]ta|tier ?list|profile|gameplay|\bvs\b|versus|contre|mulligan|combo|aggro|midrange|contr[oô]le?|leviathan|detectives?|"
                             r"circle of life|retro|\b(amber|amethyst|emerald|ruby|sapphire|steel|ambre|améthyste|émeraude|rubis|saphir|acier)\b", re.I)),
         ("parler", re.compile(r"podcast|episode|épisode|debrief|discussion|let'?s talk|interview|\btalk\b|\btips?\b|conseils?|how to|comment ", re.I))]


def flux(cid: str) -> list:
    """Les 15 dernières vidéos d'une chaîne : (date, id, titre), sans les shorts."""
    req = urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", headers={"User-Agent": "lorcana-site-veille"})
    x = urllib.request.urlopen(req, timeout=20).read().decode()
    return [(re.search(r"<published>(.*?)<", v)[1][:10], re.search(r"<yt:videoId>(.*?)<", v)[1], html.unescape(re.search(r"<title>(.*?)<", v)[1]))
            for v in re.findall(r"<entry>(.*?)</entry>", x, re.S) if "/shorts/" not in v]


def competitif(titre: str) -> bool:
    return any(r.search(titre) for t, r in TYPES if t != "parler")


def genre(titre: str, dediee: bool) -> str:
    """tournoi, deck, parler, ou "" si la vidéo n'a pas sa place sur le site."""
    if re.search(r"disqualif|\bdq\b", titre, re.I) or HORS.search(titre) or SENSIBLE.search(titre) or not (dediee or LORCANA.search(titre)):
        return ""
    if re.search(r"podcast|\bpodcana\b|let'?s talk|interview|d[eé]brief", titre, re.I):      # un podcast sur un tournoi reste un podcast
        return "parler"
    return next((t for t, r in TYPES if r.search(titre)), "")


def prive(texte: str) -> bool:
    """Un mot de prive/mots-interdits.txt : la chaîne ou la vidéo est ignorée, sans l'afficher."""
    return any(re.search(rf"(?<!\w){re.escape(m)}", texte.lower()) for m in INTERDITS)


def lire(c: dict) -> tuple:
    for essai in range(2):
        try:
            return c, flux(c["id"]), None
        except Exception as ex:   # YouTube renvoie parfois une erreur passagère ; une chaîne en panne ne bloque pas les autres
            err = str(ex)
    return c, [], err


def jours(date: str) -> int:
    return (AUJ - datetime.date.fromisoformat(date)).days


def ytdlp(*a: str) -> list:
    r = subprocess.run(["yt-dlp", "--no-warnings", "--ignore-errors", *a], capture_output=True, text=True, timeout=90)
    return r.stdout.splitlines()


def langue(vid: str, titres: list) -> str:
    """Langue d'une chaîne : ses titres d'abord (YouTube se trompe sur certaines), puis celle que YouTube déclare."""
    if sum(bool(FRANCAIS.search(t)) for t in titres) * 2 > len(titres):
        return "fr"
    lue = (ytdlp("--skip-download", "--print", "%(language)s", f"https://www.youtube.com/watch?v={vid}") or ["NA"])[0]
    return "en" if lue in ("", "NA") else lue[:2]             # langue non déclarée : le plus souvent des matchs filmés en anglais


def recherches(doc: dict) -> list:
    """Recherches fixes, plus une par grand tournoi à moins de trois semaines."""
    agenda = json.loads((RACINE / "assets" / "calendrier.json").read_text(encoding="utf-8"))["evenements"]
    villes = [re.sub(r"^(Challenge|Qualification) (de |d')", "", x["nom"]) for x in agenda if abs(jours(x["debut"])) <= 21]
    return doc["requetes"] + [f"lorcana {v}" for v in villes]


def decouvrir(doc: dict) -> bool:
    """Met le registre à jour ; False si la recherche n'a rien renvoyé (à refaire au prochain passage)."""
    connues = {c["id"]: c for c in doc["chaines"]}
    vues = {}

    def chercher(q):
        return q, ytdlp("--flat-playlist", "--playlist-end", "40", "--print", "%(channel_id)s\t%(channel)s",
                        "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q, "sp": "EgIIBA=="}))
    with ThreadPoolExecutor(4) as pool:
        for q, lignes in pool.map(chercher, recherches(doc)):
            print(f"  recherche « {q} » : {len(lignes)} vidéos")
            for li in lignes:
                cid, _, nom = li.partition("\t")
                if cid.startswith("UC"):
                    vues.setdefault(cid, (nom, q))
    mes_chaines = {}                            # chaînes des playlists d'Alexandre
    liste = RACINE / "prive" / "playlists.tsv"
    for li in liste.read_text(encoding="utf-8").splitlines() if liste.exists() else []:
        if not li.strip() or li.startswith("#"):
            continue
        pid, _, nom = li.partition("\t")
        lignes = ytdlp("--flat-playlist", "--print", "%(channel_id)s\t%(channel)s\t%(id)s", "https://www.youtube.com/playlist?list=" + pid.strip())
        print(f"  playlist « {nom.strip()} » : {len(lignes)} vidéos")
        for x in lignes:
            cid, chaine, vid = x.split("\t")
            if not cid.startswith("UC"):        # vidéo à plusieurs chaînes : seule sa page donne l'auteur principal
                cid, _, chaine = (ytdlp("--skip-download", "--print", "%(channel_id)s\t%(channel)s", f"https://www.youtube.com/watch?v={vid}") or [""])[0].partition("\t")
                print(f"  vidéo à plusieurs chaînes, invités à vérifier à la main : https://youtu.be/{vid}")
            if cid.startswith("UC"):
                vues.setdefault(cid, (chaine, "playlist"))
                mes_chaines[cid] = chaine
    if not vues:
        print("  aucune réponse de la recherche : registre inchangé")
        return False
    # À examiner : les inconnues, les écartées d'il y a longtemps, les essais arrivés à terme, les chaînes en sommeil
    examen = [{"id": i, "nom": n, "origine": q} for i, (n, q) in vues.items() if i not in connues]
    for c in doc["chaines"]:
        if not c.get("manuel") and ((c["statut"] == "ecartee" and c["id"] in vues and jours(c["depuis"]) >= 60) or (c["statut"] == "essai" and jours(c["depuis"]) >= 30)
                                    or c["statut"] in ("sommeil", "suivie")):
            examen.append(c)
    with ThreadPoolExecutor(6) as pool:
        lus = list(pool.map(lire, examen))
    essais = []
    for c, v, err in lus:
        if err or prive(c["nom"]):
            continue
        part = sum(bool(LORCANA.search(t)) for _, _, t in v) / len(v) if v else 0
        ancien = c.get("statut")
        if ancien is None:
            c["dediee"] = part >= .7
        utiles = [x for x in v if genre(x[2], c["dediee"]) and (competitif(x[2]) or ancien in ("suivie", "sommeil"))]
        recentes = [x for x in utiles if jours(x[0]) <= 45]
        if ancien in ("suivie", "sommeil"):
            statut = "suivie" if any(jours(x[0]) <= 120 for x in utiles) else "sommeil"
        elif len(recentes) >= SEUIL and len(utiles) >= PART * sum(c["dediee"] or bool(LORCANA.search(x[2])) for x in v):
            statut = "suivie" if ancien == "essai" else "essai"
        else:
            statut = "ecartee"
        if ancien is None:
            c["langue"] = ""
            doc["chaines"].append(c)
            if statut == "essai":
                essais.append((c, recentes[0][1], [x[2] for x in v]))
        if statut != ancien:
            c["statut"], c["depuis"] = statut, AUJ.isoformat()
            if statut != "ecartee" or ancien:
                print(f'  {c["nom"]} : {ancien or "nouvelle"} → {statut} ({len(recentes)} vidéos utiles en 45 jours)')
    with ThreadPoolExecutor(4) as pool:
        for (c, *_), lue in zip(essais, pool.map(lambda x: langue(x[1], x[2]), essais)):
            c["langue"] = lue
            if lue not in ("fr", "en"):
                c["statut"] = "ecartee"
                print(f'  {c["nom"]} : écartée, langue {lue}')
    statuts = {c["id"]: c["statut"] for c in doc["chaines"]}
    for cid, chaine in mes_chaines.items():     # à relire : l'écart vient d'une règle, pas d'un choix d'Alexandre
        if statuts.get(cid) not in ("suivie", "essai"):
            print(f"  dans tes playlists mais pas suivie : {chaine} ({statuts.get(cid, 'illisible')})")
    return True


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="n'écrit rien")
    p.add_argument("--decouvrir", action="store_true", help="cherche aussi de nouvelles chaînes et met le registre à jour")
    a = p.parse_args()
    doc = json.loads(REGISTRE.read_text(encoding="utf-8"))
    if a.decouvrir and decouvrir(doc):
        doc["decouverte"] = AUJ.isoformat()
    actives = [c for c in doc["chaines"] if c["statut"] in ("suivie", "essai")]
    with ThreadPoolExecutor(6) as pool:
        lus = list(pool.map(lire, actives))
    erreurs = [(c["nom"], err) for c, _, err in lus if err]
    for cause, n in Counter(err[:120] for _, err in erreurs).most_common(3):      # lu dans le journal du service, même quand on s'arrête
        print(f"erreur sur {n} chaînes : {cause}")
    if len(erreurs) > len(actives) // 2:
        raise SystemExit(f"Plus de la moitié des chaînes en erreur ({len(erreurs)} sur {len(actives)}) : rien n'est écrit.")
    noms = {c["id"]: c for c in actives}
    # Un flux ne garde que 15 vidéos : on repart du relevé précédent pour ne rien perdre
    avant = json.loads(SORTIE.read_text(encoding="utf-8"))["videos"] if SORTIE.exists() else []
    videos = {x["id"]: x for x in avant if x["chaine"] in noms}
    for c, v, _ in lus:
        for date, vid, titre in v:
            videos[vid] = {"id": vid, "date": date, "titre": titre, "chaine": c["id"]}
    garde = []
    for x in videos.values():
        c = noms[x["chaine"]]
        g = genre(x["titre"], c["dediee"])
        if g and jours(x["date"]) <= JOURS and not prive(x["titre"]) and (c["statut"] != "essai" or competitif(x["titre"])):
            garde.append(x | {"nom": c["nom"], "langue": c["langue"], "type": g})
    garde.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    garde = list({(x["chaine"], x["titre"]): x for x in reversed(garde)}.values())      # direct coupé puis relancé : garder le dernier
    garde.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    connus = {x["id"] for x in avant}
    nouveaux = [x for x in garde if x["id"] not in connus]
    for x in nouveaux[:60]:
        print(f'{x["date"]} {x["type"]:8} {x["langue"]} {x["nom"]} | {x["titre"]}')
    print(f"{len(garde)} vidéos sur {JOURS} jours, dont {len(nouveaux)} nouvelles ; {len(actives)} chaînes lues, {len(erreurs)} en erreur")
    if a.dry_run:
        print("(simulation : rien n'a été écrit)")
        return
    if a.decouvrir:
        REGISTRE.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    SORTIE.write_text(json.dumps({"releve": AUJ.isoformat(), "chaines": len(actives), "videos": garde}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
