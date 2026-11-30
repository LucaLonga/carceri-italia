"""Importa le due fotografie delle schede trasparenza DAP pubblicate da onData (campagna "Liberiamoli tutti!",
newsletter datiBeneComune n. 11, 16.12.2024) nel repository ondata/liberiamoli-tutti, cartella
istituti_penitenziari/data/, senza modificarle. Licenza CC BY 4.0.

I file nel loro repository si sovrascrivono: le due fotografie stanno nella storia git.
  - schede "aggiornate al" 12.09.2024: commit ec4a199 (15.12.2024, l'ultimo di quel giorno, campi già rinominati)
  - schede "aggiornate al" 07.01.2025: commit 13df132 (02.07.2025)

- Originali (7 CSV per fotografia, tutti sotto 1 MB): data/esterni/ondata/originali/<data>/ e release mensile;
  sha256 in data/esterni/ondata/indice.csv.
- Normalizzato: data/esterni/ondata/schede_<data>.csv, una riga per istituto, con i nostri nomi di colonna
  (capienza e presenze, personale, stanze), codice DAP tramite mii (id_pagina); non abbinati in non_abbinati.csv.
- Confronto con Dalla Stella sulla data più vicina: confronto/riepilogo.csv e confronto/differenze.csv.
Nessuna richiesta al Ministero: si legge solo GitHub.

Uso: python scripts/importa_ondata.py [--no-release]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import sys
from collections import defaultdict
from datetime import date

from common import DATA, get, pubblica_in_release, release_gia_caricata, sha256, today

REPO = "ondata/liberiamoli-tutti"
CARTELLA = "istituti_penitenziari/data"
FILE = ["anagrafica", "capienza_presenze", "data_aggiornamento", "personale", "spazi_comuni", "spazi_incontro", "stanze"]
FOTO = [{"data": "2024-09-12", "commit": "ec4a1994fe9df85eaba13ad4427e8ade3ca9678c", "data_commit": "2024-12-15"},
        {"data": "2025-01-07", "commit": "13df132cbbd2f086c802e51db0068775278eb452", "data_commit": "2025-07-02"}]
OUT = DATA / "esterni" / "ondata"
INDICE = OUT / "indice.csv"
COLONNE = {  # nome nel loro file -> nostro (come data/esterni/dalla-stella/schede/)
    "posti regolamentari": "posti_reg", "posti non disponibili": "posti_non_disp", "totale detenuti": "presenti",
    "polizia penitenziaria - effettivi": "pp_eff", "polizia penitenziaria - previsti": "pp_prev",
    "amministrativi - effettivi": "amm_eff", "amministrativi - previsti": "amm_prev",
    "educatori - effettivi": "edu_eff", "educatori - previsti": "edu_prev",
    "numero complessivo": "stanze", "numero non disponibili": "stanze_non_disp", "doccia": "st_doccia", "bidet": "st_bidet",
    "portatori di handicap": "st_handicap", "servizi igienici con porta": "st_wc_porta",
    "accensione luce autonoma": "st_luce", "prese elettriche": "st_prese",
}
CAMPI = list(COLONNE.values())


def intero(s: str) -> str:
    s = (s or "").strip()
    return s[:-2] if s.endswith(".0") and s[:-2].lstrip("-").isdigit() else s


def scrivi(path, colonne, righe):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonne, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-release", action="store_true")
    a = ap.parse_args()
    mii_code = {r["mii"]: r["code"] for r in csv.DictReader((DATA / "reference" / "istituti_dap.csv").open(encoding="utf-8"))}
    ds = {}
    for p in sorted((DATA / "esterni" / "dalla-stella" / "schede").glob("*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ds[(r["code"], r["agg_capienza"])] = r
    date_ds = sorted({k[1] for k in ds})

    indice, non_abb, riep, diff = [], [], [], []
    for foto in FOTO:
        cont = {}
        for nome in FILE:
            b = get(f"https://raw.githubusercontent.com/{REPO}/{foto['commit']}/{CARTELLA}/{nome}.csv").content
            cont[nome] = b
            dest = OUT / "originali" / foto["data"] / f"{nome}.csv"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b)
            h = sha256(b)
            url = release_gia_caricata(h, INDICE)
            if not url and not a.no_release:
                url = pubblica_in_release(dest, f"ondata_{foto['data']}_commit-{foto['commit'][:7]}_{nome}.csv")
            indice.append({"fotografia": foto["data"], "file": f"{CARTELLA}/{nome}.csv", "commit": foto["commit"],
                           "data_commit": foto["data_commit"], "scaricato": today(), "dimensione": len(b), "sha256": h,
                           "release_url": url, "copia_in_git": f"originali/{foto['data']}/{nome}.csv"})
        leggi = lambda n: {r["id_pagina"]: r for r in csv.DictReader(io.StringIO(cont[n].decode("utf-8-sig")))}
        cap, pers, st, agg = leggi("capienza_presenze"), leggi("personale"), leggi("stanze"), leggi("data_aggiornamento")
        righe = []
        for mii in sorted(set(cap) | set(pers) | set(st)):
            c = mii_code.get(mii, "")
            if not c:
                non_abb.append({"fotografia": foto["data"], "mii": mii})
            r = {"code": c, "mii": mii, "agg_capienza": agg.get(mii, {}).get("data_aggiornamento", "")}
            for src in (cap, pers, st):
                for k, v in src.get(mii, {}).items():
                    if k in COLONNE:
                        r[COLONNE[k]] = intero(v)
            righe.append(r)
        righe.sort(key=lambda r: (r["code"] or "~", r["mii"]))
        scrivi(OUT / f"schede_{foto['data']}.csv", ["code", "mii", "agg_capienza", *CAMPI], righe)
        date_foto = sorted({r["agg_capienza"] for r in righe if r["agg_capienza"]})
        print(f"{foto['data']}: {len(righe)} istituti, date della scheda {date_foto}")

        # confronto con Dalla Stella: (1) sulla data più vicina a quella dichiarata; (2) sulla data di Dalla Stella in
        # cui presenti e posti regolamentari coincidono nel maggior numero di istituti (la data dichiarata da onData,
        # "data_aggiornamento", si è rivelata diversa dalla data della sezione capienza)
        d0 = date.fromisoformat(foto["data"])
        vicina = min(date_ds, key=lambda d: abs((date.fromisoformat(d) - d0).days))
        per_data = defaultdict(int)
        for (c, d), o in ds.items():
            r = next((x for x in righe if x["code"] == c), None)
            if r and o["presenti"] == r.get("presenti") and o["posti_reg"] == r.get("posti_reg"):
                per_data[d] += 1
        migliore = max(per_data, key=per_data.get)
        print(f"  data di Dalla Stella con più coincidenze: {migliore} ({per_data[migliore]} istituti)")
        for etichetta, d in (("data più vicina a quella dichiarata", vicina), ("data con più coincidenze", migliore)):
            confronta(foto, righe, ds, d, d0, etichetta, riep, diff)
    scrivi(INDICE, list(indice[0]), indice)
    scrivi(OUT / "non_abbinati.csv", ["fotografia", "mii"], non_abb)
    scrivi(OUT / "confronto" / "riepilogo.csv", list(riep[0]), riep)
    scrivi(OUT / "confronto" / "differenze.csv", ["fotografia", "criterio", "data_dalla_stella", "code", "campo", "ondata", "dalla_stella"], diff)
    return 0


def confronta(foto, righe, ds, vicina, d0, criterio, riep, diff) -> None:
    if True:
        conta = defaultdict(lambda: [0, 0, 0])
        for r in righe:
            o = ds.get((r["code"], vicina))
            if not o:
                continue
            for k in CAMPI:
                v, w = r.get(k, ""), intero(o[k])
                if v == "" and w == "":
                    continue
                conta[k][0] += 1
                conta[k][1 if v == w else 2] += 1
                if v != w:
                    diff.append({"fotografia": foto["data"], "criterio": criterio, "data_dalla_stella": vicina, "code": r["code"],
                                 "campo": k, "ondata": v, "dalla_stella": w})
        for k in CAMPI:
            n, ug, dv = conta[k]
            riep.append({"fotografia": foto["data"], "criterio": criterio, "data_dalla_stella": vicina,
                         "giorni_di_distanza": (date.fromisoformat(vicina) - d0).days, "campo": k,
                         "confrontate": n, "uguali": ug, "diverse": dv})
        print(f"  {criterio}, Dalla Stella del {vicina}: {sum(x[1] for x in conta.values())} uguali su {sum(x[0] for x in conta.values())}")


if __name__ == "__main__":
    sys.exit(main())
