"""Verifica e recupero dei JSON delle schede nella release (data/raw/schede-trasparenza/json/indice.csv).

Per ogni riga dell'indice scarica l'allegato da release_url (senza autenticazione) e ne confronta la sha256.
Se l'allegato manca o è diverso, cerca il file con quella sha256:
  1. nella copia locale (data/raw/schede-trasparenza/json/<data>.json.gz, presente nel run che l'ha scritto);
  2. negli artifact "schede-json-*" dei run precedenti del workflow (conservati 90 giorni);
e lo ricarica nella release del mese (pubblica_in_release), aggiornando release_url nell'indice.
Esce con errore se anche una sola riga resta senza allegato verificato: il job fallisce e GitHub manda la mail.

Uso: python scripts/recupera_release.py [--indice PERCORSO] [--solo-verifica]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from common import DATA, pubblica_in_release, session, sha256

INDICE = DATA / "raw" / "schede-trasparenza" / "json" / "indice.csv"


def verifica(url: str, atteso: str) -> bool:
    """L'allegato pubblico esiste e ha la sha256 attesa."""
    if not url.startswith("https://"):
        return False
    try:
        r = session.get(url, timeout=120)
        return r.status_code == 200 and sha256(r.content) == atteso
    except Exception:  # noqa: BLE001
        return False


def da_artifact(atteso: str) -> bytes | None:
    """Cerca il file con quella sha256 negli artifact schede-json-* del repository (servono gh e GH_TOKEN)."""
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        return None
    try:
        elenco = json.loads(subprocess.run(
            ["gh", "api", f"repos/{repo}/actions/artifacts?per_page=100"],
            check=True, capture_output=True, text=True).stdout)["artifacts"]
    except (OSError, subprocess.CalledProcessError, KeyError, json.JSONDecodeError):
        return None
    for art in elenco:
        if not art["name"].startswith("schede-json-") or art.get("expired"):
            continue
        try:
            zipdati = subprocess.run(["gh", "api", f"repos/{repo}/actions/artifacts/{art['id']}/zip"],
                                     check=True, capture_output=True).stdout
            with zipfile.ZipFile(io.BytesIO(zipdati)) as z:
                for nome in z.namelist():
                    dati = z.read(nome)
                    if sha256(dati) == atteso:
                        print(f"  trovato nell'artifact {art['name']} ({nome})")
                        return dati
        except (subprocess.CalledProcessError, zipfile.BadZipFile):
            continue
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--indice", type=Path, default=INDICE)
    ap.add_argument("--solo-verifica", action="store_true", help="non ricaricare, solo controllare")
    a = ap.parse_args()
    if not a.indice.exists():
        print("nessun indice: niente da verificare")
        return 0
    righe = list(csv.DictReader(a.indice.open(encoding="utf-8")))
    mancanti, cambiate = [], False
    for r in righe:
        if verifica(r["release_url"], r["sha256"]):
            print(f"ok      {r['data']}  {r['release_url']}")
            continue
        print(f"MANCA   {r['data']}  sha256 {r['sha256'][:12]}…  ({r['release_url'] or 'mai caricato'})")
        if a.solo_verifica:
            mancanti.append(r)
            continue
        locale = a.indice.parent / f"{r['data']}.json.gz"
        dati = locale.read_bytes() if locale.exists() and sha256(locale.read_bytes()) == r["sha256"] else da_artifact(r["sha256"])
        if dati is None:
            mancanti.append(r)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / f"{r['data']}.json.gz"
            p.write_bytes(dati)
            url = pubblica_in_release(p, f"schede-trasparenza_{r['data']}.json.gz")
        if verifica(url, r["sha256"]):
            print(f"  ricaricato e verificato: {url}")
            r["release_url"], cambiate = url, True
        else:
            print(f"  ricaricamento non riuscito: {url}")
            mancanti.append(r)
    if cambiate:
        with a.indice.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(righe[0]))
            w.writeheader()
            w.writerows(righe)
    if mancanti:
        msg = ", ".join(r["data"] for r in mancanti)
        print(f"::error::JSON delle schede senza allegato verificato nella release: {msg}")
        return 1
    print(f"tutti i {len(righe)} JSON delle schede sono nella release, sha256 verificata")
    return 0


if __name__ == "__main__":
    sys.exit(main())
