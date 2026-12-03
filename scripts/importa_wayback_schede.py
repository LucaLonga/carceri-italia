"""Schede trasparenza DAP dalle copie della Wayback Machine sul vecchio indirizzo
www.giustizia.it/giustizia/it/dettaglio_scheda.page?s=MII..., dal 2019.

Due periodi:
  prima   snapshot prima del 5.10.2024 (prima dell'inizio dello storico di Dalla Stella)
  buco    snapshot dal 13 al 29.11.2024 (il buco più lungo con letture mancate nello storico di Dalla Stella)
Si prendono le risposte 200 con un codice MII; a parità di istituto e di contenuto (digest del CDX) si tiene il
primo snapshot. Ogni pagina si legge con lo stesso parser di fetch_schede.py (scheda_da_html).

Uscita in data/esterni/wayback-schede/:
  cdx_<data>.csv           conteggi dell'indice CDX il giorno della lettura (per periodo e anno)
  indice.csv               uno snapshot per riga: periodo, mii, codice DAP, timestamp, URL Wayback, sha256 e
                           dimensione dell'HTML scaricato, esito della lettura
  schede.csv               campi della scheda (come latest.csv: posti, posti non disponibili, presenti, stanze,
                           dotazioni, personale, date "dati aggiornati al") con timestamp e URL della copia
  confronto_dalla_stella.csv   dove la data "dati aggiornati al" è anche nello storico di Dalla Stella
Le pagine HTML (gzip) vanno in un archivio .tar per periodo nella release mensile, con sha256 in indice.csv.
Nessuna richiesta al Ministero: si legge solo la Wayback Machine, con una pausa tra le richieste.

Uso: python scripts/importa_wayback_schede.py [--limite N] [--no-release] [--pausa 1.5]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import re
import sys
import tarfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import requests

from common import DATA, ROOT, UA, pubblica_in_release, sha256, today, to_int
from fetch_schede import CAMPI, scheda_da_html

OUT = DATA / "esterni" / "wayback-schede"
LOCALE = ROOT / "data" / "raw-locale" / "wayback-schede"  # copie HTML, fuori da git
CDX = ("https://web.archive.org/cdx/search/cdx?url=giustizia.it/giustizia/it/dettaglio_scheda.page&matchType=prefix"
       "&output=json&fl=timestamp,original,statuscode,digest,length")
PERIODI = {"prima": ("19000101", "20241005"), "buco": ("20241113", "20241130")}
session = requests.Session()
session.headers.update({"User-Agent": UA})


def iso(d: str) -> str:
    p = (d or "").split("/")
    return f"{p[2]}-{p[1]}-{p[0]}" if len(p) == 3 else ""


def scarica(url: str, tentativi: int = 4, pausa: float = 1.5) -> requests.Response:
    for k in range(tentativi):
        try:
            r = session.get(url, timeout=120)
            if r.status_code == 200:
                time.sleep(pausa)
                return r
            if r.status_code in (429, 503):
                time.sleep(30 * (k + 1))
                continue
            r.raise_for_status()
        except requests.RequestException:
            time.sleep(10 * (k + 1))
    raise RuntimeError(f"non scaricato: {url}")


def scrivi(path: Path, colonne: list[str], righe: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonne, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int)
    ap.add_argument("--no-release", action="store_true")
    ap.add_argument("--pausa", type=float, default=1.5)
    a = ap.parse_args()
    mii_code = {r["mii"].upper(): r["code"] for r in csv.DictReader((DATA / "reference" / "istituti_dap.csv").open(encoding="utf-8"))}

    righe_cdx = json.loads(scarica(CDX, pausa=a.pausa).text)[1:]
    mii = lambda u: (re.search(r"[?&]s=(MII\d+)", u, re.I) or [None, None])[1]
    conta = Counter()
    for ts, url, st, _, _ in righe_cdx:
        m = mii(url)
        conta[("tutte", ts[:4])] += 1
        if m and st == "200":
            conta[("200_con_mii", ts[:4])] += 1
    scrivi(OUT / f"cdx_{today()}.csv", ["tipo", "anno", "snapshot"],
           [{"tipo": t, "anno": y, "snapshot": n} for (t, y), n in sorted(conta.items())])
    scelti, visti = [], set()
    for ts, url, st, digest, _ in sorted(righe_cdx):
        m = mii(url)
        if not m or st != "200":
            continue
        periodo = next((p for p, (da, a_) in PERIODI.items() if da <= ts < a_), None)
        if not periodo or (m.upper(), digest) in visti:
            continue
        visti.add((m.upper(), digest))
        scelti.append({"periodo": periodo, "mii": m.upper(), "timestamp": ts, "original": url})
    print(f"CDX: {len(righe_cdx)} righe; snapshot da leggere: "
          + ", ".join(f"{p} {sum(1 for s in scelti if s['periodo'] == p)}" for p in PERIODI))
    if a.limite:
        scelti = scelti[: a.limite]

    LOCALE.mkdir(parents=True, exist_ok=True)
    indice, schede = [], []
    for k, s in enumerate(scelti, 1):
        wb = f"https://web.archive.org/web/{s['timestamp']}id_/{s['original']}"
        file = LOCALE / s["periodo"] / f"{s['mii']}_{s['timestamp']}.html.gz"
        try:
            if file.exists():
                html = gzip.decompress(file.read_bytes())
            else:
                html = scarica(wb, pausa=a.pausa).content
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(gzip.compress(html, mtime=0))
            sch, _ = scheda_da_html(html.decode("utf-8", errors="replace"), mii_code.get(s["mii"], ""))
            valori = {col: to_int((sch["tabelle"].get(ch.split("|")[0]) or [{}])[0].get(ch.split("|")[1], ""))
                      for col, ch in CAMPI.items()}
            esito = "letta" if valori.get("posti_reg") is not None else "pagina senza tabella capienza"
            if esito == "letta":
                schede.append({"periodo": s["periodo"], "code": mii_code.get(s["mii"], ""), "mii": s["mii"],
                               "timestamp": s["timestamp"], "agg_capienza": iso(sch["agg_capienza"]),
                               "agg_spazi": iso(sch["agg_spazi"]), **valori,
                               "wayback": f"https://web.archive.org/web/{s['timestamp']}/{s['original']}"})
            indice.append({**s, "code": mii_code.get(s["mii"], ""), "wayback": wb.replace("id_/", "/"),
                           "sha256": sha256(html), "dimensione": len(html), "esito": esito})
        except Exception as e:  # noqa: BLE001
            indice.append({**s, "code": mii_code.get(s["mii"], ""), "wayback": wb.replace("id_/", "/"),
                           "sha256": "", "dimensione": "", "esito": f"errore: {e}"})
        if k % 50 == 0:
            print(f"  {k}/{len(scelti)}", flush=True)

    scrivi(OUT / "indice.csv", ["periodo", "mii", "code", "timestamp", "original", "wayback", "sha256", "dimensione", "esito"], indice)
    col = ["periodo", "code", "mii", "timestamp", "agg_capienza", "agg_spazi", *CAMPI, "wayback"]
    schede.sort(key=lambda r: (r["code"] or "~", r["timestamp"]))
    scrivi(OUT / "schede.csv", col, schede)

    # archivio delle pagine per periodo, nella release
    for p in PERIODI:
        cartella = LOCALE / p
        if not cartella.exists():
            continue
        tar = LOCALE / f"wayback-schede_{p}_{today()}.tar"
        with tarfile.open(tar, "w") as t:
            for f in sorted(cartella.glob("*.html.gz")):
                t.add(f, arcname=f"{p}/{f.name}")
        h = sha256(tar.read_bytes())
        url = "" if a.no_release else pubblica_in_release(tar, tar.name)
        (OUT / f"archivio_{p}.json").write_text(json.dumps({"file": tar.name, "sha256": h, "dimensione": tar.stat().st_size,
                                                            "pagine": len(list(cartella.glob('*.html.gz'))), "release_url": url},
                                                           ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"archivio {p}: {tar.stat().st_size} byte, {url or '-'}")

    # confronto con Dalla Stella sulle date "dati aggiornati al" in comune
    ds = {}
    for f in sorted((DATA / "esterni" / "dalla-stella" / "schede").glob("*.csv.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as g:
            for r in csv.DictReader(g):
                ds[(r["code"], r["agg_capienza"])] = r
    conf = defaultdict(lambda: [0, 0])
    diff = []
    for r in schede:
        o = ds.get((r["code"], r["agg_capienza"]))
        if not o:
            continue
        for c in CAMPI:
            v, w = r.get(c), to_int(o.get(c, "") or "")
            if v is None and w is None:
                continue
            conf[c][0] += 1
            if v == w:
                conf[c][1] += 1
            else:
                diff.append({"code": r["code"], "agg_capienza": r["agg_capienza"], "timestamp": r["timestamp"], "campo": c,
                             "wayback": v, "dalla_stella": w})
    scrivi(OUT / "confronto_dalla_stella.csv", ["campo", "confrontate", "uguali", "diverse"],
           [{"campo": c, "confrontate": n, "uguali": u, "diverse": n - u} for c, (n, u) in conf.items()])
    scrivi(OUT / "confronto_dalla_stella_differenze.csv", ["code", "agg_capienza", "timestamp", "campo", "wayback", "dalla_stella"], diff)
    print(f"schede lette: {len(schede)} su {len(indice)}; confronto con Dalla Stella: "
          f"{sum(u for _, u in conf.values())} uguali su {sum(n for n, _ in conf.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
