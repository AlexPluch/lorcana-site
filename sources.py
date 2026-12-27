#!/usr/bin/env python3
"""Les sources du site dans une page locale : les voir toutes, en ajouter, en modifier, en masquer, en supprimer.

    python3 sources.py                 # ouvre http://127.0.0.1:8819 (rien n'est accessible depuis un autre appareil)
    python3 sources.py --dry-run       # la même page, mais « Enregistrer » n'écrit rien et dit ce qui changerait
    python3 sources.py --liste         # l'inventaire dans le terminal
    python3 sources.py --verifier      # essaie chaque lien et liste ceux qui ne répondent plus

Quatre registres : assets/sources.json (données du site), ressources.json (sites utiles), chaines.json (chaînes françaises affichées),
veille-chaines.json (chaînes lues chaque jour par nouvelles_videos.py). Avant chaque écriture, l'ancienne version va dans prive/sources-sauvegardes/.
Rien n'est publié : après un enregistrement, « Refaire le site » lance site.py ici, puis c'est à toi de commiter et de pousser.
"""
import argparse
import datetime
import hashlib
import http.server
import json
import os
import re
import secrets
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

RACINE = Path(__file__).resolve().parent
ASSETS, SAUVEGARDES = RACINE / "assets", RACINE / "prive" / "sources-sauvegardes"
PORT = 8819
REGISTRES = {"sources": "sources.json", "ressources": "ressources.json", "chaines": "chaines.json", "veille": "veille-chaines.json"}
STATUTS = ("suivie", "essai", "sommeil", "ecartee")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) site de fan, verification de liens", "Accept-Language": "fr"}
REFUSENT = {401, 403, 405, 429, 503}                           # le site répond, mais refuse les robots : le lien n'est pas mort
AUJ = lambda: datetime.date.today().isoformat()


def chemin(registre: str) -> Path:
    return ASSETS / REGISTRES[registre]


def empreinte(registre: str) -> str:
    return hashlib.sha256(chemin(registre).read_bytes()).hexdigest()[:16]


def lire(registre: str):
    return json.loads(chemin(registre).read_text(encoding="utf-8"))


def ecrire_json(registre: str, doc) -> str:
    """Le même rangement que les fichiers d'origine (une source par ligne) : les différences restent lisibles dans Git."""
    ligne = lambda x: json.dumps(x, ensure_ascii=False)
    if registre == "ressources":
        return "[\n" + ",\n".join(f' {{"titre": {ligne(g["titre"])}, "liens": [\n' + ",\n".join("  " + ligne(x) for x in g["liens"]) + "]}" for g in doc) + "\n]\n"
    if registre == "sources":
        return (f'{{\n "_note": {ligne(doc["_note"])},\n "familles": [\n'
                + ",\n".join(f'  {{"titre": {ligne(g["titre"])}, "sources": [\n' + ",\n".join("   " + ligne(x) for x in g["sources"]) + "]}" for g in doc["familles"]) + "\n ]\n}\n")
    return json.dumps(doc, ensure_ascii=False, indent=1) + "\n"


def elements(registre: str, doc) -> list:
    """[(groupe, source)] d'un registre."""
    if registre == "ressources":
        return [(g["titre"], x) for g in doc for x in g["liens"]]
    if registre == "sources":
        return [(g["titre"], x) for g in doc["familles"] for x in g["sources"]]
    return [("", x) for x in doc["chaines"]]


def adresse(x: dict) -> str:
    return x.get("url") or f'https://www.youtube.com/channel/{x["id"]}'


def controler(registre: str, doc, avant) -> list:
    """Les raisons de refuser l'enregistrement, en clair ; liste vide : tout va bien."""
    ennuis, vus = [], {}
    try:
        tous = elements(registre, doc)
    except (KeyError, TypeError):
        return ["Le contenu envoyé n'a pas la forme attendue."]
    for groupe, x in tous:
        nom = str(x.get("nom", "")).strip()
        if not nom:
            ennuis.append("Une source n'a pas de nom.")
            continue
        if registre in ("chaines", "veille"):
            if not re.fullmatch(r"UC[\w-]{22}", str(x.get("id", ""))):
                ennuis.append(f"{nom} : l'identifiant YouTube doit commencer par UC et compter 24 caractères.")
            if registre == "veille" and x.get("statut") not in STATUTS:
                ennuis.append(f"{nom} : statut inconnu.")
            if registre == "chaines" and not str(x.get("quoi", "")).strip():
                ennuis.append(f"{nom} : il manque la phrase qui dit de quoi parle la chaîne.")
        else:
            u = urllib.parse.urlparse(str(x.get("url", "")))
            if u.scheme not in ("http", "https") or "." not in u.netloc or re.search(r"[\s\"<>]", x.get("url", "")):
                ennuis.append(f"{nom} : l'adresse doit commencer par https:// et ne contenir ni espace ni guillemet.")
            if not str(x.get("quoi", "")).strip():
                ennuis.append(f"{nom} : il manque la phrase qui dit à quoi elle sert.")
            if x.get("langue") not in ("fr", "en"):
                ennuis.append(f"{nom} : langue fr ou en.")
        cle = adresse(x).rstrip("/").lower()
        if cle in vus:
            ennuis.append(f"{nom} : déjà présente sous le nom « {vus[cle]} ».")
        vus[cle] = nom
    if registre == "sources":                                   # une source lue par un script ne disparaît pas de la page : les données du site en viendraient encore
        reste = {x.get("utilise") and (x["utilise"], x["nom"]) for _, x in tous}
        for _, x in elements(registre, avant):
            if x.get("utilise") and (x["utilise"], x["nom"]) not in reste:
                ennuis.append(f'{x["nom"]} : {x["utilise"]} s\'en sert encore. Masque-la, ou change d\'abord ce fichier.')
    return ennuis


def changements(registre: str, avant, apres) -> dict:
    a, b = ({adresse(x): (g, x) for g, x in elements(registre, d)} for d in (avant, apres))
    return {"ajoutees": [b[u][1]["nom"] for u in b if u not in a], "retirees": [a[u][1]["nom"] for u in a if u not in b], "modifiees": [b[u][1]["nom"] for u in b if u in a and a[u] != b[u]]}


def enregistrer(registre: str, doc, vue: str, simulation: bool) -> dict:
    if registre not in REGISTRES:
        return {"erreurs": ["Registre inconnu."]}
    if vue != empreinte(registre):
        return {"erreurs": ["Ce fichier a changé depuis l'ouverture de la page (la veille du jour est passée, sans doute). Recharge la page, puis refais ta modification."]}
    avant = lire(registre)
    if erreurs := controler(registre, doc, avant):
        return {"erreurs": erreurs}
    bilan = changements(registre, avant, doc)
    if simulation:
        return {"simulation": True, "bilan": bilan, "empreinte": vue}
    f = chemin(registre)
    SAUVEGARDES.mkdir(parents=True, exist_ok=True)
    (SAUVEGARDES / f"{f.stem}-{datetime.datetime.now():%Y-%m-%d-%H%M%S-%f}.json").write_bytes(f.read_bytes())
    attente = f.with_suffix(".json.attente")
    attente.write_text(ecrire_json(registre, doc), encoding="utf-8")
    os.replace(attente, f)                                      # écriture en une fois : jamais de fichier à moitié écrit
    return {"bilan": bilan, "empreinte": empreinte(registre)}


def essayer(url: str) -> tuple:
    """(url, état, détail) : ok, refus (le site bloque les robots) ou mort."""
    for methode in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=methode), timeout=12) as r:
                return url, "ok", str(r.status)
        except urllib.error.HTTPError as x:
            if methode == "GET":
                return url, "refus" if x.code in REFUSENT else "mort", str(x.code)
        except Exception as x:                                  # noqa: BLE001  réseau, certificat, délai
            if methode == "GET":
                return url, "mort", type(x).__name__
    return url, "mort", ""


def connues() -> set:
    return {adresse(x) for r in REGISTRES for _, x in elements(r, lire(r))}


def verifier(urls) -> list:
    with ThreadPoolExecutor(12) as ex:
        return list(ex.map(essayer, urls))


def trouver_chaine(texte: str) -> dict:
    """Nom et identifiant d'une chaîne, depuis son adresse (youtube.com/@nom, /channel/…, ou une de ses vidéos)."""
    texte = texte.strip()
    if re.fullmatch(r"@[\w.\-·]+", texte):
        texte = "https://www.youtube.com/" + urllib.parse.quote(texte, safe="@")
    u = urllib.parse.urlparse(texte if "//" in texte else "https://" + texte)
    if u.scheme not in ("http", "https") or u.netloc.lower().removeprefix("www.").removeprefix("m.") not in ("youtube.com", "youtu.be"):
        return {"erreurs": ["Colle une adresse YouTube : la chaîne (youtube.com/@nom) ou une de ses vidéos."]}
    try:
        req = urllib.request.Request(urllib.parse.urlunparse(u._replace(scheme="https")), headers=UA | {"Cookie": "SOCS=CAI"})
        page = urllib.request.urlopen(req, timeout=15).read(3_000_000).decode("utf-8", "replace")
    except Exception as x:                                      # noqa: BLE001
        return {"erreurs": [f"YouTube ne répond pas ({type(x).__name__})."]}
    video = "/watch" in u.path or u.netloc.endswith("youtu.be") or "/shorts/" in u.path
    ident = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', page) if not video else re.search(r'"channelId":"(UC[\w-]{22})"', page)
    nom = re.search(r'"ownerChannelName":"((?:[^"\\]|\\.)*)"', page) if video else re.search(r'<meta property="og:title" content="([^"]*)"', page)
    if not ident:
        return {"erreurs": ["Je n'ai pas trouvé la chaîne sur cette page."]}
    return {"id": ident[1], "nom": unescape(json.loads(f'"{nom[1]}"') if video else nom[1]) if nom else ""}


def citations() -> list:
    """Chaque lien externe des pages publiées : {site, liens: [{url, texte, pages}]}. Lu dans docs/, donc fidèle à ce que voient les visiteurs."""
    trouve = {}
    for f in sorted((RACINE / "docs").glob("*.html")):
        t = f.read_text(encoding="utf-8")
        for url, texte in re.findall(r'<a [^>]*?href="(https?://[^"]+)"[^>]*>(.*?)</a>', t[t.find("<main"):t.rfind("</main>")], re.S):
            x = trouve.setdefault(unescape(url), {"texte": unescape(re.sub(r"<[^>]+>|\s+", " ", texte)).strip()[:90], "pages": set()})
            x["pages"].add(f.name)
    sites = {}
    for url, x in trouve.items():
        site = urllib.parse.urlparse(url).netloc.removeprefix("www.").replace("youtu.be", "youtube.com")
        sites.setdefault(site, []).append({"url": url, "texte": x["texte"], "pages": sorted(x["pages"])})
    return [{"site": s, "liens": l} for s, l in sorted(sites.items(), key=lambda k: -len(k[1]))]


def etat_git() -> str:
    r = subprocess.run(["git", "status", "--porcelain", "--", "assets"], cwd=RACINE, capture_output=True, text=True)
    return "\n".join(x for x in r.stdout.splitlines() if any(x.endswith(f) for f in REGISTRES.values()))


class Page(http.server.BaseHTTPRequestHandler):
    jeton, simulation = secrets.token_urlsafe(24), False

    def log_message(self, *a): pass

    def repondre(self, corps, genre="application/json; charset=utf-8", code=200):
        corps = corps if isinstance(corps, bytes) else json.dumps(corps, ensure_ascii=False).encode()
        self.send_response(code)
        for k, v in (("Content-Type", genre), ("Content-Length", str(len(corps))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
                     ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corps)

    def permis(self, ecriture=False) -> bool:
        """Seule cette page, ouverte sur cet ordinateur, peut parler au serveur : ni un autre site (Host, Origin), ni une page sans le jeton."""
        ici = {f"{h}:{self.server.server_port}" for h in ("127.0.0.1", "localhost")}
        origine = self.headers.get("Origin")
        ok = self.headers.get("Host") in ici and (origine is None or origine.removeprefix("http://") in ici)
        ok = ok and (not ecriture or secrets.compare_digest(self.headers.get("X-Jeton", ""), self.jeton))
        if not ok:
            self.repondre({"erreurs": ["Demande refusée."]}, code=403)
        return ok

    def do_GET(self):
        if not self.permis():
            return
        if self.path == "/":
            t = (RACINE / "outils" / "sources.html").read_text(encoding="utf-8").replace("__JETON__", self.jeton).replace("__SIMULATION__", "true" if self.simulation else "false")
            return self.repondre(t.encode(), "text/html; charset=utf-8")
        if self.path == "/manjari.woff2":
            return self.repondre((ASSETS / "polices/manjari-bold.woff2").read_bytes(), "font/woff2")
        if self.path == "/api/tout":
            return self.repondre({"registres": {r: {"doc": lire(r), "empreinte": empreinte(r)} for r in REGISTRES}, "citations": citations(), "git": etat_git(), "pages": sorted(f.name for f in (RACINE / "docs").glob("*.html"))})
        self.repondre({"erreurs": ["Page inconnue."]}, code=404)

    def do_POST(self):
        if not self.permis(ecriture=True):
            return
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            return self.repondre({"erreurs": ["Trop de données."]}, code=413)
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self.repondre({"erreurs": ["Demande illisible."]}, code=400)
        if self.path == "/api/enregistrer":
            r = enregistrer(d.get("registre", ""), d.get("doc"), d.get("empreinte", ""), self.simulation)
            return self.repondre(r | {"git": etat_git()})
        if self.path == "/api/verifier":
            permises = connues() | {x["url"] for s in citations() for x in s["liens"]}
            return self.repondre({"etats": verifier([u for u in d.get("urls", [])[:400] if u in permises])})
        if self.path == "/api/chaine":
            return self.repondre(trouver_chaine(str(d.get("adresse", ""))[:300]))
        if self.path == "/api/refaire":
            r = subprocess.run([sys.executable, "-I", str(RACINE / "site.py")] + (["--dry-run"] if self.simulation else []), cwd=RACINE, capture_output=True, text=True, timeout=180)
            return self.repondre({"ok": r.returncode == 0, "message": (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]})
        self.repondre({"erreurs": ["Action inconnue."]}, code=404)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--dry-run", action="store_true", help="« Enregistrer » n'écrit rien")
    a.add_argument("--liste", action="store_true", help="affiche l'inventaire et s'arrête")
    a.add_argument("--verifier", action="store_true", help="essaie chaque lien et s'arrête")
    a.add_argument("--port", type=int, default=PORT)
    a.add_argument("--sans-ouvrir", action="store_true", help="ne lance pas le navigateur")
    o = a.parse_args()
    if o.liste:
        for r in REGISTRES:
            print(f"\n{REGISTRES[r]}")
            for g, x in elements(r, lire(r)):
                print(f'  {g or x.get("statut", "affichée"):<32.32} {x["nom"]:<40.40} {adresse(x)}')
        c = citations()
        return print(f"\n{sum(len(s['liens']) for s in c)} liens cités dans les pages, vers {len(c)} sites")
    if o.verifier:
        etats = verifier(sorted(connues()))
        for u, e, d in etats:
            if e != "ok":
                print(f"{'refuse les robots' if e == 'refus' else 'NE RÉPOND PLUS'} ({d}) : {u}")
        return print(f"{sum(e == 'ok' for _, e, _ in etats)} liens sur {len(etats)} répondent")
    Page.simulation = o.dry_run
    try:
        serveur = http.server.ThreadingHTTPServer(("127.0.0.1", o.port), Page)
    except OSError:
        raise SystemExit(f"Le port {o.port} est déjà pris : la page est peut-être déjà ouverte (http://127.0.0.1:{o.port}/). Sinon : python3 sources.py --port 8820")
    url = f"http://127.0.0.1:{o.port}/"
    print(f"Les sources du site : {url}{'  (simulation : rien ne sera écrit)' if o.dry_run else ''}\nCtrl+C pour arrêter.")
    if not o.sans_ouvrir:
        webbrowser.open(url)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
