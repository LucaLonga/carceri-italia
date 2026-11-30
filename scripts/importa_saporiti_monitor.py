"""Importa sapomnia/MonitorCarceriItalia (Riccardo Saporiti; lettura settimanale delle schede DAP dal 13.07.2026,
nessuna licenza) in data/esterni/saporiti-monitor/ come fonte di controllo, e lo confronta con lo storico di
Dalla Stella (data/esterni/dalla-stella/schede/) e con le nostre letture (data/raw/schede-trasparenza/).

- Originali (storico_capienze.csv, istituti.csv, README.md): release mensile + originali/ (sotto 1 MB); sha256 in indice.csv.
- Normalizzato: schede.csv, codice DAP tramite mii (id_pagina); data della scheda in formato AAAA-MM-GG.
- Confronto per codice DAP e data della scheda ("dati aggiornati al"), campi posti_reg, posti_non_disp, presenti:
  confronto/riepilogo.csv, confronto/differenze.csv, confronto/buchi_dalla_stella.csv
  (date della scheda che Saporiti ha e Dalla Stella no).
Si segnalano le differenze, non si corregge niente. Nessuna richiesta al Ministero: si legge solo GitHub.

Uso: python scripts/importa_saporiti_monitor.py [--commit SHA] [--no-release] [--cartella-locale DIR]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from common import DATA, get, pubblica_in_release, release_gia_caricata, sha256, today

REPO = "sapomnia/MonitorCarceriItalia"
FILE = ["storico_capienze.csv", "istituti.csv", "README.md"]
OUT = DATA / "esterni" / "saporiti-monitor"
INDICE = OUT / "indice.csv"
CAMPI = ["posti_reg", "posti_non_disp", "presenti"]


def iso(d: str) -> str:
    p = (d or "").strip().split("/")
    return f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}" if len(p) == 3 else (d or "").strip()


def intero(s: str) -> str:
    s = (s or "").strip()
    return s[:-2] if s.endswith(".0") and s[:-2].isdigit() else s


def scrivi(path: Path, colonne: list[str], righe: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonne, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit")
    ap.add_argument("--no-release", action="store_true")
    ap.add_argument("--cartella-locale")
    a = ap.parse_args()
    if a.commit:
        sha = a.commit
        data_c = get(f"https://api.github.com/repos/{REPO}/commits/{sha}").json()["commit"]["committer"]["date"][:10]
    else:
        c = get(f"https://api.github.com/repos/{REPO}/commits?path=storico_capienze.csv&per_page=1").json()[0]
        sha, data_c = c["sha"], c["commit"]["committer"]["date"][:10]
    print(f"commit {sha[:7]} del {data_c}")
    (OUT / "originali").mkdir(parents=True, exist_ok=True)

    cont, indice = {}, []
    for nome in FILE:
        b = (Path(a.cartella_locale) / nome).read_bytes() if a.cartella_locale else \
            get(f"https://raw.githubusercontent.com/{REPO}/{sha}/{nome}").content
        cont[nome] = b
        (OUT / "originali" / nome).write_bytes(b)
        h = sha256(b)
        url = release_gia_caricata(h, INDICE)
        if not url and not a.no_release:
            tmp = OUT / ".tmp"
            tmp.write_bytes(b)
            url = pubblica_in_release(tmp, f"saporiti-monitor_{data_c}_commit-{sha[:7]}_{nome}")
            tmp.unlink()
        indice.append({"file": nome, "commit": sha, "data_commit": data_c, "scaricato": today(), "dimensione": len(b),
                       "sha256": h, "release_url": url, "copia_in_git": f"originali/{nome}"})
    vecchie = list(csv.DictReader(INDICE.open(encoding="utf-8"))) if INDICE.exists() else []
    visti = {(r["file"], r["sha256"]) for r in vecchie}
    scrivi(INDICE, list(indice[0]), vecchie + [r for r in indice if (r["file"], r["sha256"]) not in visti])

    mii_code = {r["mii"]: r["code"] for r in csv.DictReader((DATA / "reference" / "istituti_dap.csv").open(encoding="utf-8"))}
    righe, non_abb = [], {}
    for r in csv.DictReader(io.StringIO(cont["storico_capienze.csv"].decode("utf-8-sig"))):
        c = mii_code.get(r["id_pagina"].strip(), "")
        if not c:
            non_abb[r["id_pagina"]] = r["istituto"]
        righe.append({"codice_dap": c, "mii": r["id_pagina"].strip(), "data_lettura": r["data_rilevazione"],
                      "agg_capienza": iso(r["data_aggiornamento_sito"]), "nome_fonte": r["istituto"],
                      "posti_reg": intero(r["posti_regolamentari"]), "posti_non_disp": intero(r["posti_non_disponibili"]),
                      "presenti": intero(r["totale_detenuti"])})
    righe.sort(key=lambda x: (x["codice_dap"] or "~", x["data_lettura"]))
    scrivi(OUT / "schede.csv", list(righe[0]), righe)
    scrivi(OUT / "non_abbinati.csv", ["mii", "nome_fonte"], [{"mii": k, "nome_fonte": v} for k, v in sorted(non_abb.items())])
    codici = {r["codice_dap"] for r in righe if r["codice_dap"]}
    assenti = sorted(set(mii_code.values()) - codici)

    # --- confronto
    suoi = {(r["codice_dap"], r["agg_capienza"]): r for r in righe if r["codice_dap"]}
    ds = {}
    for p in sorted((DATA / "esterni" / "dalla-stella" / "schede").glob("*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ds[(r["code"], r["agg_capienza"])] = r
    nostre = {}
    for p in sorted((DATA / "raw" / "schede-trasparenza").glob("20??-??-??_schede.csv")):
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                nostre[(r["code"], iso(r["agg_capienza"]))] = r

    riep, diff = [], []
    for nome_altra, altra in (("dalla-stella", ds), ("nostre", nostre)):
        conta = defaultdict(lambda: defaultdict(int))
        for k, s in suoi.items():
            o = altra.get(k)
            if o is None:
                continue
            for c in CAMPI:
                v, w = s[c], intero(o[c])
                x = conta[(k[1], c)]
                x["confrontate"] += 1
                x["uguali" if v == w else "diverse"] += 1
                if v != w:
                    diff.append({"confronto": nome_altra, "data_scheda": k[1], "codice_dap": k[0], "campo": c,
                                 "saporiti": v, "altra": w, "data_lettura_saporiti": s["data_lettura"]})
        for (d, c), x in sorted(conta.items()):
            riep.append({"confronto": nome_altra, "data_scheda": d, "campo": c, "confrontate": x["confrontate"],
                         "uguali": x["uguali"], "diverse": x["diverse"]})
    scrivi(OUT / "confronto" / "riepilogo.csv", ["confronto", "data_scheda", "campo", "confrontate", "uguali", "diverse"], riep)
    scrivi(OUT / "confronto" / "differenze.csv",
           ["confronto", "data_scheda", "codice_dap", "campo", "saporiti", "altra", "data_lettura_saporiti"], diff)

    date_ds = {k[1] for k in ds}
    buchi = defaultdict(lambda: {"istituti": 0, "letture": set()})
    for (c, d), s in suoi.items():
        if d not in date_ds:
            buchi[d]["istituti"] += 1
            buchi[d]["letture"].add(s["data_lettura"])
    scrivi(OUT / "confronto" / "buchi_dalla_stella.csv", ["data_scheda", "istituti", "data_lettura_saporiti"],
           [{"data_scheda": d, "istituti": v["istituti"], "data_lettura_saporiti": ";".join(sorted(v["letture"]))}
            for d, v in sorted(buchi.items())])

    date_s = sorted({r["agg_capienza"] for r in righe if r["agg_capienza"]})
    riepilogo = {"commit": sha, "data_commit": data_c, "scaricato": today(), "righe": len(righe),
                 "letture": sorted({r["data_lettura"] for r in righe}), "date_scheda": date_s,
                 "istituti": len(codici), "non_abbinati": len(non_abb), "codici_dap_assenti": assenti,
                 "confronto": {n: {"valori": sum(x["confrontate"] for x in riep if x["confronto"] == n),
                                   "diversi": sum(x["diverse"] for x in riep if x["confronto"] == n),
                                   "date_in_comune": sorted({x["data_scheda"] for x in riep if x["confronto"] == n})}
                               for n in ("dalla-stella", "nostre")},
                 "date_scheda_assenti_in_dalla_stella": sorted(buchi)}
    (OUT / "riepilogo.json").write_text(json.dumps(riepilogo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(riepilogo, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
