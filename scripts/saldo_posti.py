"""Saldo dei posti per mese: posti aperti e chiusi per istituto e saldo nazionale (candidato F-003, docs/registro-fatti.md).

Due grandezze, con fonti e periodi diversi, mai sommate tra loro:
  capienza regolamentare  tabelle mensili del Ministero per istituto (data/raw/ministero/*_capienze-per-istituto.csv),
                          dal 2019-01: aumenti e riduzioni della capienza
  posti non disponibili   schede trasparenza DAP: storico di Dalla Stella (data/esterni/dalla-stella/schede/, dal
                          5.10.2024) e copie della nostra raccolta (data/raw/schede-trasparenza/): posti chiusi e
                          riaperti, e posti disponibili = posti regolamentari della scheda − posti non disponibili

Per ogni istituto e mese si prende l'ultima lettura del mese (per le schede: la data "dati aggiornati al"); se nel
mese non c'è una lettura nuova, il valore del mese prima resta (colonna `scheda_del`).

Uscita: data/serie/saldo_posti.csv, una riga per mese a livello nazionale e una riga per istituto e mese solo quando
qualcosa cambia (così il file resta piccolo):
  mese, livello (nazionale | istituto), id, codice_dap, nome
  capienza, d_capienza                       tabelle del Ministero (fine mese)
  posti_reg_scheda, posti_non_disp, posti_disp, d_posti_reg_scheda, d_non_disp, d_disp, scheda_del   schede DAP
  nazionale: capienza_aumenti, capienza_riduzioni, posti_chiusi (Σ aumenti dei non disponibili), posti_riaperti
             (Σ diminuzioni), saldo_disponibili (Σ d_disp), istituti_con_scheda
Etichetta: [calcolato] su dati [verificata] come pubblicati.
Uso: python scripts/saldo_posti.py
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from common import DATA
from fetch_serie import chiavi_nome

OUT = DATA / "serie" / "saldo_posti.csv"


def mese_di(d: str) -> str:
    return d[:7]


def data_iso(s: str) -> str | None:
    for f in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s.strip(), f).date().isoformat()
        except ValueError:
            pass
    return None


def intero(x) -> int | None:
    try:
        return int(str(x).strip())
    except ValueError:
        return None


def capienze_ministero(ref: list[dict]) -> tuple[dict, list[str]]:
    """id -> {mese -> capienza regolamentare} dalle tabelle mensili del Ministero."""
    pieni, corti, tipo_di = defaultdict(set), defaultdict(set), {r["id"]: r["tipo"] for r in ref}
    for r in ref:
        for nome in [r["nome_ministero"], *filter(None, r["alias_ministero"].split(";"))]:
            k1, k2, _ = chiavi_nome(nome)
            pieni[k1].add(r["id"])
            corti[k2].add(r["id"])
    out, mancanti = defaultdict(dict), set()
    for p in sorted((DATA / "raw" / "ministero").glob("*_capienze-per-istituto.csv")):
        mese = p.name[:7]
        for r in csv.DictReader(p.open(encoding="utf-8")):
            k1, k2, _ = chiavi_nome(r["istituto"])
            ids = pieni.get(k1) or corti.get(k2) or set()
            if len(ids) > 1:
                ids = {i for i in ids if tipo_di[i] == r["tipo"]} or ids
            c = intero(r["capienza_regolamentare"])
            if len(ids) == 1 and c is not None:
                i = next(iter(ids))
                out[i][mese] = out[i].get(mese, 0) + c  # due righe per lo stesso istituto (sezioni): si sommano
            else:
                mancanti.add(f"{mese} {r['istituto']} ({r['tipo']})")
    return out, sorted(mancanti)


def schede(ref: list[dict]) -> dict:
    """id -> {data -> (posti_reg, posti_non_disp)}; le copie della nostra raccolta prevalgono."""
    id_di = {}
    for r in ref:
        id_di[r["codice_dap"]] = r["id"]
        for c in filter(None, r["codici_dap_sezioni"].split(";")):
            id_di.setdefault(c, r["id"])
    s = defaultdict(dict)
    for p in sorted((DATA / "esterni" / "dalla-stella" / "schede").glob("*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d, i = data_iso(r["agg_capienza"]), id_di.get(r["code"])
                if d and i:
                    s[i][d] = (intero(r["posti_reg"]), intero(r["posti_non_disp"]))
    cartella = DATA / "raw" / "schede-trasparenza"
    for p in sorted(cartella.glob("*_schede.csv")) + [cartella / "latest.csv"]:
        for r in csv.DictReader(p.open(encoding="utf-8"), delimiter=";"):
            d, i = data_iso(r.get("agg_capienza", "")), id_di.get(r["code"])
            if d and i and intero(r.get("posti_reg", "")) is not None:
                s[i][d] = (intero(r["posti_reg"]), intero(r["posti_non_disp"]))
    return s


def main() -> int:
    ref = list(csv.DictReader((DATA / "reference" / "istituti.csv").open(encoding="utf-8")))
    info = {r["id"]: r for r in ref}
    cap, mancanti = capienze_ministero(ref)
    sch = schede(ref)
    mesi_cap = sorted({m for v in cap.values() for m in v})
    mesi_sch = sorted({mese_di(d) for v in sch.values() for d in v})
    mesi = sorted(set(mesi_cap) | set(mesi_sch))
    righe, naz = [], []
    prec: dict[str, dict] = {}
    for m in mesi:
        n = defaultdict(int)
        for i in sorted(info):
            c = cap.get(i, {}).get(m)
            letture = [d for d in sch.get(i, {}) if mese_di(d) <= m]
            ultima = max(letture) if letture else None
            reg, nd = sch[i][ultima] if ultima else (None, None)
            disp = reg - nd if reg is not None and nd is not None else None
            p = prec.get(i, {})
            dc = c - p["capienza"] if c is not None and p.get("capienza") is not None else None
            dreg = reg - p["reg"] if reg is not None and p.get("reg") is not None else None
            dnd = nd - p["nd"] if nd is not None and p.get("nd") is not None else None
            ddisp = disp - p["disp"] if disp is not None and p.get("disp") is not None else None
            prec[i] = {"capienza": c if c is not None else p.get("capienza"),  # mese senza tabella (2025-06): resta il valore prima
                       "reg": reg, "nd": nd, "disp": disp}
            if c is not None:
                n["capienza"] += c
                n["capienza_aumenti"] += max(dc or 0, 0)
                n["capienza_riduzioni"] += -min(dc or 0, 0)
            if disp is not None:
                n["posti_reg_scheda"] += reg
                n["posti_non_disp"] += nd
                n["posti_disp"] += disp
                n["istituti_con_scheda"] += 1
                n["posti_chiusi"] += max(dnd or 0, 0)
                n["posti_riaperti"] += -min(dnd or 0, 0)
                n["saldo_disponibili"] += ddisp or 0
                n["d_posti_reg_scheda"] += dreg or 0
            if any(x for x in (dc, dreg, dnd)):
                righe.append({"mese": m, "livello": "istituto", "id": i, "codice_dap": info[i]["codice_dap"],
                              "nome": info[i]["nome_scheda_dap"], "capienza": c if c is not None else "",
                              "d_capienza": dc if dc else "", "posti_reg_scheda": reg if reg is not None else "",
                              "posti_non_disp": nd if nd is not None else "", "posti_disp": disp if disp is not None else "",
                              "d_posti_reg_scheda": dreg if dreg else "", "d_non_disp": dnd if dnd else "",
                              "d_disp": ddisp if ddisp else "", "scheda_del": ultima or ""})
        naz.append({"mese": m, "livello": "nazionale", "id": "", "codice_dap": "", "nome": "Italia",
                    "capienza": n["capienza"] if m in mesi_cap else "",
                    "d_capienza": (n["capienza_aumenti"] - n["capienza_riduzioni"]) if m in mesi_cap and m != mesi_cap[0] else "",
                    "capienza_aumenti": n["capienza_aumenti"] if m in mesi_cap and m != mesi_cap[0] else "",
                    "capienza_riduzioni": n["capienza_riduzioni"] if m in mesi_cap and m != mesi_cap[0] else "",
                    "posti_reg_scheda": n["posti_reg_scheda"] or "", "posti_non_disp": n["posti_non_disp"] or "",
                    "posti_disp": n["posti_disp"] or "", "istituti_con_scheda": n["istituti_con_scheda"] or "",
                    "d_posti_reg_scheda": n["d_posti_reg_scheda"] if m > mesi_sch[0] and m in mesi_sch else "",
                    "posti_chiusi": n["posti_chiusi"] if m > mesi_sch[0] and m in mesi_sch else "",
                    "posti_riaperti": n["posti_riaperti"] if m > mesi_sch[0] and m in mesi_sch else "",
                    "saldo_disponibili": n["saldo_disponibili"] if m > mesi_sch[0] and m in mesi_sch else ""})
    campi = ["mese", "livello", "id", "codice_dap", "nome", "capienza", "d_capienza", "capienza_aumenti",
             "capienza_riduzioni", "posti_reg_scheda", "posti_non_disp", "posti_disp", "istituti_con_scheda",
             "d_posti_reg_scheda", "d_non_disp", "d_disp", "posti_chiusi", "posti_riaperti", "saldo_disponibili",
             "scheda_del"]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campi, lineterminator="\n", restval="")
        w.writeheader()
        w.writerows(sorted(naz + righe, key=lambda r: (r["mese"], r["livello"] != "nazionale", r["id"])))
    print(f"{OUT.relative_to(DATA.parent)}: {len(naz)} mesi ({mesi[0]}…{mesi[-1]}), {len(righe)} righe di istituto; "
          f"capienza {mesi_cap[0]}…{mesi_cap[-1]}, schede {mesi_sch[0]}…{mesi_sch[-1]}; "
          f"righe del Ministero senza corrispondenza: {len(mancanti)}")
    for x in mancanti[:20]:
        print("  senza corrispondenza:", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
