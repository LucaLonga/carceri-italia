"""Importa lo storico delle schede trasparenza raccolto da Marco Dalla Stella
(github.com/marcodallastella/sovraffollamento_carcerario, outputs/clean/), senza modificarlo.

- Scarica i quattro file di outputs/clean/ a un commit preciso (di default l'ultimo che tocca institutes.csv).
- Originali:
  - tutti allegati alla release mensile documenti-AAAA-MM;
  - quelli sotto 1 MB anche in data/esterni/dalla-stella/originali/;
  - sha256 e indirizzi in data/esterni/dalla-stella/indice.csv.
- institutes.csv in versione normalizzata, in data/esterni/dalla-stella/schede/AAAA.csv.gz:
  - un file per anno della data "dati aggiornati al";
  - colonne con i nostri nomi (come latest.csv e attivita/personale.csv) e codice DAP abbinato tramite mii
    (data/reference/istituti_dap.csv);
  - numeri "545.0" scritti "545", righe ordinate per istituto e data (così ogni file compresso sta sotto 1 MB);
  - nessun altro cambiamento: valori vuoti restano vuoti.
- Gli mii senza codice DAP vanno in non_abbinati.csv, le righe senza data in senza_data.csv.

Nessuna richiesta al Ministero: si legge solo GitHub.

Uso: python scripts/importa_dalla_stella.py [--commit SHA] [--no-release] [--cartella-locale DIR]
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

REPO = "marcodallastella/sovraffollamento_carcerario"
FILE = ["institutes.csv", "institutes_info.csv", "bulletines.csv", "bulletines_links.csv"]
OUT = DATA / "esterni" / "dalla-stella"
INDICE = OUT / "indice.csv"
COL_INDICE = ["file", "commit", "data_commit", "scaricato", "righe", "dimensione", "sha256", "release_url", "copia_in_git"]

# nome della colonna nel suo file -> nome nostro (latest.csv; personale come attivita/personale.csv abbreviato)
COLONNE = {
    "id istituto": "mii",
    "nome istituto": "nome_dalla_stella",
    "tipo istituto": "tipo_dalla_stella",
    "posti regolamentari": "posti_reg",
    "posti non disponibili": "posti_non_disp",
    "totale detenuti": "presenti",
    "polizia penitenziaria - effettivi": "pp_eff",
    "polizia penitenziaria - previsti": "pp_prev",
    "amministrativi - effettivi": "amm_eff",
    "amministrativi - previsti": "amm_prev",
    "educatori - effettivi": "edu_eff",
    "educatori - previsti": "edu_prev",
    "numero complessivo": "stanze",
    "numero non disponibili": "stanze_non_disp",
    "doccia": "st_doccia",
    "bidet": "st_bidet",
    "portatori di handicap": "st_handicap",
    "servizi igienici con porta": "st_wc_porta",
    "accensione luce autonoma": "st_luce",
    "prese elettriche": "st_prese",
    "dati aggiornati al": "agg_capienza",
    "personale polizia penitenziaria aggiornato al": "agg_pp",
    "personale amministrativo aggiornato al": "agg_amm",
    "data di aggiornamento spazi detentivi": "agg_spazi",
}


def ultimo_commit() -> dict:
    r = get(f"https://api.github.com/repos/{REPO}/commits?path=outputs/clean/institutes.csv&per_page=1").json()[0]
    return {"sha": r["sha"], "data": r["commit"]["committer"]["date"][:10]}


def data_commit(sha: str) -> str:
    return get(f"https://api.github.com/repos/{REPO}/commits/{sha}").json()["commit"]["committer"]["date"][:10]


def intero(s: str) -> str:
    return s[:-2] if s.endswith(".0") and s[:-2].lstrip("-").isdigit() else s


def scrivi_csv_gz(path: Path, colonne: list[str], righe: list[dict]) -> None:
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=colonne, lineterminator="\n")
    w.writeheader()
    w.writerows(righe)
    with path.open("wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=9) as g:
        g.write(b.getvalue().encode("utf-8"))


def scrivi_csv(path: Path, colonne: list[str], righe: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonne, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", help="commit del suo repository (default: l'ultimo che tocca institutes.csv)")
    ap.add_argument("--no-release", action="store_true", help="non caricare gli originali nella release")
    ap.add_argument("--cartella-locale", help="file già scaricati (stesso commit), invece di riscaricarli")
    a = ap.parse_args()
    c = {"sha": a.commit, "data": data_commit(a.commit)} if a.commit else ultimo_commit()
    print(f"commit {c['sha'][:7]} del {c['data']}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "originali").mkdir(exist_ok=True)
    (OUT / "schede").mkdir(exist_ok=True)

    indice = []
    contenuti: dict[str, bytes] = {}
    for nome in FILE:
        if a.cartella_locale:
            b = (Path(a.cartella_locale) / nome).read_bytes()
        else:
            b = get(f"https://raw.githubusercontent.com/{REPO}/{c['sha']}/outputs/clean/{nome}").content
        contenuti[nome] = b
        h = sha256(b)
        in_git = len(b) < 1_000_000
        if in_git:
            (OUT / "originali" / nome).write_bytes(b)
        url = release_gia_caricata(h, INDICE)
        if not url and not a.no_release:
            tmp = OUT / f".{nome}.tmp"
            tmp.write_bytes(b)
            url = pubblica_in_release(tmp, f"dalla-stella_{Path(nome).stem}_{c['data']}_commit-{c['sha'][:7]}.csv")
            tmp.unlink()
        righe = b.decode("utf-8-sig").count("\n") - 1
        indice.append({"file": f"outputs/clean/{nome}", "commit": c["sha"], "data_commit": c["data"], "scaricato": today(),
                       "righe": righe, "dimensione": len(b), "sha256": h, "release_url": url,
                       "copia_in_git": f"originali/{nome}" if in_git else ""})
        print(f"  {nome}: {len(b)} byte, {righe} righe, release: {url or '-'}")

    # indice: si aggiungono le righe nuove (stesso file e stessa sha256 = già registrato)
    vecchie = list(csv.DictReader(INDICE.open(encoding="utf-8"))) if INDICE.exists() else []
    visti = {(r["file"], r["sha256"]) for r in vecchie}
    scrivi_csv(INDICE, COL_INDICE, vecchie + [r for r in indice if (r["file"], r["sha256"]) not in visti])

    # versione normalizzata di institutes.csv
    mii_code = {r["mii"]: r["code"] for r in csv.DictReader((DATA / "reference" / "istituti_dap.csv").open(encoding="utf-8"))}
    righe = list(csv.DictReader(io.StringIO(contenuti["institutes.csv"].decode("utf-8-sig"))))
    ignote = set(righe[0]) - set(COLONNE)
    if ignote:
        print(f"ERRORE: colonne nuove nel suo file, da mappare: {sorted(ignote)}")
        return 1
    colonne = ["code"] + list(COLONNE.values())
    per_anno: dict[str, list[dict]] = defaultdict(list)
    senza_data, non_abb = [], defaultdict(list)
    for r in righe:
        n = {COLONNE[k]: intero(v.strip()) for k, v in r.items()}
        n["code"] = mii_code.get(n["mii"], "")
        if not n["code"]:
            non_abb[n["mii"]].append(n)
        if not n["agg_capienza"]:
            senza_data.append(n)
        else:
            per_anno[n["agg_capienza"][:4]].append(n)
    for anno, v in per_anno.items():
        v.sort(key=lambda n: (n["code"] or "~", n["mii"], n["agg_capienza"]))
        p = OUT / "schede" / f"{anno}.csv.gz"
        scrivi_csv_gz(p, colonne, v)
        print(f"  schede/{anno}.csv.gz: {len(v)} righe, {p.stat().st_size} byte")
    senza_data.sort(key=lambda n: n["mii"])
    scrivi_csv(OUT / "senza_data.csv", colonne, senza_data)
    scrivi_csv(OUT / "non_abbinati.csv", ["mii", "nome_dalla_stella", "tipo_dalla_stella", "righe", "prima_data", "ultima_data"],
               [{"mii": m, "nome_dalla_stella": v[-1]["nome_dalla_stella"], "tipo_dalla_stella": v[-1]["tipo_dalla_stella"],
                 "righe": len(v), "prima_data": min((x["agg_capienza"] for x in v if x["agg_capienza"]), default=""),
                 "ultima_data": max((x["agg_capienza"] for x in v if x["agg_capienza"]), default="")}
                for m, v in sorted(non_abb.items())])
    date = sorted({n["agg_capienza"] for v in per_anno.values() for n in v})
    mii = {n["mii"] for v in per_anno.values() for n in v}
    riepilogo = {"commit": c["sha"], "data_commit": c["data"], "scaricato": today(), "righe": len(righe),
                 "righe_con_data": sum(map(len, per_anno.values())), "righe_senza_data": len(senza_data),
                 "istituti_mii": len(mii), "abbinati": len(mii - set(non_abb)), "non_abbinati": len(non_abb),
                 "codici_dap_assenti": sorted(set(mii_code.values()) - {mii_code[m] for m in mii if m in mii_code}),
                 "prima_data": date[0], "ultima_data": date[-1], "date_distinte": len(date)}
    (OUT / "riepilogo.json").write_text(json.dumps(riepilogo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(riepilogo, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
