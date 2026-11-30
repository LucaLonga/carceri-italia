"""Confronto tra le nostre letture delle schede trasparenza e lo storico di Dalla Stella, sulle date in comune.

Chiave del confronto: codice DAP + data della scheda ("dati aggiornati al", per noi agg_capienza), non il
giorno della lettura. Le nostre letture:
  - data/raw/schede-trasparenza/AAAA-MM-GG_schede.csv (copie datate di latest.csv);
  - data/raw/schede-trasparenza/attivita/personale.csv (amministrativi; data = giorno della lettura,
    abbinata alla data della scheda letta quel giorno).
Si segnalano le differenze, non si corregge niente: né i suoi dati né i nostri.

Uscita in data/esterni/dalla-stella/confronto/:
  riepilogo.csv    per data della scheda e campo: righe confrontate, uguali, diverse, vuote da una parte sola
  differenze.csv   una riga per valore diverso

Uso: python scripts/confronta_dalla_stella.py
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path

from common import DATA

SCHEDE = DATA / "raw" / "schede-trasparenza"
DS = DATA / "esterni" / "dalla-stella"
OUT = DS / "confronto"
CAMPI = ["posti_reg", "posti_non_disp", "presenti", "stanze", "stanze_non_disp", "st_doccia", "st_bidet",
         "st_handicap", "st_wc_porta", "st_luce", "st_prese", "pp_eff", "pp_prev", "edu_eff", "edu_prev", "agg_spazi"]
PERSONALE = {"amministrativi_effettivi": "amm_eff", "amministrativi_previsti": "amm_prev"}


def iso(d: str) -> str:
    """26/11/2026 -> 2026-11-26; il resto invariato."""
    p = d.strip().split("/")
    return f"{p[2]}-{p[1].zfill(2)}-{p[0].zfill(2)}" if len(p) == 3 else d.strip()


def intero(s: str) -> str:
    s = (s or "").strip()
    return s[:-2] if s.endswith(".0") and s[:-2].isdigit() else s


def main() -> int:
    suoi: dict[tuple[str, str], dict] = {}
    for p in sorted((DS / "schede").glob("*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                suoi[(r["code"], r["agg_capienza"])] = r

    nostre = []  # (lettura, code, data_scheda, campo, valore)
    data_scheda_letta: dict[tuple[str, str], str] = {}
    for p in sorted(SCHEDE.glob("20??-??-??_schede.csv")):
        lettura = p.name[:10]
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                ds = iso(r["agg_capienza"])
                data_scheda_letta[(lettura, r["code"])] = ds
                for c in CAMPI:
                    nostre.append((lettura, r["code"], ds, c, iso(r[c]) if c == "agg_spazi" else intero(r[c])))
    pp = SCHEDE / "attivita" / "personale.csv"
    if pp.exists():
        with pp.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                ds = data_scheda_letta.get((r["data"], r["code"]))
                if ds:
                    for k, c in PERSONALE.items():
                        nostre.append((r["data"], r["code"], ds, c, intero(r[k])))

    conta = defaultdict(lambda: defaultdict(int))
    diff, senza = [], defaultdict(set)
    for lettura, code, ds, c, v in nostre:
        s = suoi.get((code, ds))
        if s is None:
            senza[ds].add(code)
            continue
        w = intero(s[c])
        k = conta[(ds, c)]
        k["confrontate"] += 1
        if v == w:
            k["uguali"] += 1
        elif v and not w:
            k["vuoto_solo_suo"] += 1
        elif w and not v:
            k["vuoto_solo_nostro"] += 1
        else:
            k["diverse"] += 1
        if v != w:
            diff.append({"data_scheda": ds, "code": code, "campo": c, "nostro": v, "suo": w, "nostra_lettura": lettura})

    OUT.mkdir(parents=True, exist_ok=True)
    col = ["data_scheda", "campo", "confrontate", "uguali", "diverse", "vuoto_solo_suo", "vuoto_solo_nostro", "istituti_senza_sua_riga"]
    with (OUT / "riepilogo.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=col, lineterminator="\n")
        w.writeheader()
        for (ds, c), k in sorted(conta.items(), key=lambda x: (x[0][0], (CAMPI + list(PERSONALE.values())).index(x[0][1]))):
            w.writerow({"data_scheda": ds, "campo": c, **{x: k.get(x, 0) for x in col[2:7]},
                        "istituti_senza_sua_riga": len(senza.get(ds, ()))})
    with (OUT / "differenze.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["data_scheda", "code", "campo", "nostro", "suo", "nostra_lettura"], lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(diff, key=lambda d: (d["data_scheda"], d["campo"], d["code"])))
    tot = sum(k["confrontate"] for k in conta.values())
    ug = sum(k["uguali"] for k in conta.values())
    print(f"date della scheda in comune: {sorted({ds for ds, _ in conta})}; valori confrontati {tot}, uguali {ug}, "
          f"diversi {tot - ug}; istituti senza sua riga: { {d: sorted(v) for d, v in senza.items()} }")
    return 0


if __name__ == "__main__":
    sys.exit(main())
