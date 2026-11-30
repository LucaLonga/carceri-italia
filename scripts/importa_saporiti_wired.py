"""Importa i tre file del repository sapomnia/Le-carceri-in-Italia (Riccardo Saporiti, inchiesta per Wired.it,
ottobre 2024; CC BY 4.0) in data/esterni/saporiti-wired-2024/, senza modificare gli originali.

File della fonte:
  Celle non disponibili.csv        stanze non disponibili all'11.10.2024 (estrazione onData, "Liberiamoli tutti")
  Foia detenuti + organico.csv     capienza, presenti, organico di polizia penitenziaria al 30.06.2024 (accesso civico)
  Garante 11 ottobre.xls           suicidi, tentati suicidi, autolesionismo nel 2024 (relazione del Garante, 11.10.2024)

Il foglio del Garante ha un record per ogni suicidio (età, nazionalità, istituto, data, posizione giuridica, reati,
modalità): non ha nomi, ma sono dati individuali. Regola del progetto: nel pubblico solo aggregati. Quindi
  - l'.xls NON va nella release pubblica né in git: si copia a mano nel repository privato (vedi README);
    qui restano solo sha256 e dimensione in indice.csv;
  - nel pubblico: conteggi per istituto (suicidi contati dai record; tentati suicidi e autolesionismo come
    pubblicati, solo per gli istituti elencati nella fonte).

Abbinamento ai codici DAP: stanze tramite mii (data/reference/istituti_dap.csv); gli altri con
scripts/istituti_nel_testo.py e, dove non basta, abbinamento_manuale.csv (scritto a mano).

Richiede xlrd per leggere l'.xls (pip install xlrd).
Uso: python scripts/importa_saporiti_wired.py [--no-release] [--cartella-locale DIR]
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from urllib.parse import quote

from common import DATA, get, pubblica_in_release, release_gia_caricata, sha256, today
from istituti_nel_testo import codici_dap

REPO = "sapomnia/Le-carceri-in-Italia"
COMMIT = "d83e820684b7484f2449d739ec4c960152e5b2aa"  # 2024-10-27, ultimo commit del repository
FILE = ["Celle non disponibili.csv", "Foia detenuti + organico.csv", "Garante 11 ottobre.xls", "LICENSE (1).md"]
INDIVIDUALI = {"Garante 11 ottobre.xls"}  # dati individuali: niente release pubblica, niente git
OUT = DATA / "esterni" / "saporiti-wired-2024"
INDICE = OUT / "indice.csv"
PERIODO_GARANTE = "2024-01-01/2024-10-11"


def num(s: str) -> str:
    """Numeri con la virgola decimale -> punto. Il resto invariato."""
    s = (s or "").strip()
    return s.replace(".", "").replace(",", ".") if s.replace(",", "").replace(".", "").replace("-", "").isdigit() else s


def scrivi(path, colonne, righe):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonne, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-release", action="store_true")
    ap.add_argument("--cartella-locale", help="file già scaricati allo stesso commit")
    a = ap.parse_args()
    (OUT / "originali").mkdir(parents=True, exist_ok=True)
    dati_commit = get(f"https://api.github.com/repos/{REPO}/commits/{COMMIT}").json()["commit"]["committer"]["date"][:10]

    contenuti, indice = {}, []
    for nome in FILE:
        b = ((__import__("pathlib").Path(a.cartella_locale) / nome).read_bytes() if a.cartella_locale
             else get(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{quote(nome)}").content)
        contenuti[nome] = b
        h = sha256(b)
        individuale = nome in INDIVIDUALI
        url, copia, nota = "", "", ""
        if individuale:
            nota = "dati individuali (un record per suicidio, senza nomi): copia solo nel repository privato"
        else:
            (OUT / "originali" / nome).write_bytes(b)
            copia = f"originali/{nome}"
            url = release_gia_caricata(h, INDICE)
            if not url and not a.no_release:
                tmp = OUT / ".tmp"
                tmp.write_bytes(b)
                pulito = nome.replace(" ", "_").replace("+", "e").replace("(", "").replace(")", "")
                url = pubblica_in_release(tmp, f"saporiti-wired-2024_{dati_commit}_commit-{COMMIT[:7]}_{pulito}")
                tmp.unlink()
        indice.append({"file": nome, "commit": COMMIT, "data_commit": dati_commit, "scaricato": today(),
                       "dimensione": len(b), "sha256": h, "release_url": url, "copia_in_git": copia, "nota": nota})
        print(f"  {nome}: {len(b)} byte, release: {url or '-'}")
    scrivi(INDICE, list(indice[0]), indice)

    # abbinamento ai codici DAP
    manuale = {r["nome_fonte"]: r["codice_dap"] for r in csv.DictReader((OUT / "abbinamento_manuale.csv").open(encoding="utf-8"))}
    rif = {r["codice_dap"]: r for r in csv.DictReader((DATA / "reference" / "istituti.csv").open(encoding="utf-8"))}
    mii_code = {r["mii"]: r["code"] for r in csv.DictReader((DATA / "reference" / "istituti_dap.csv").open(encoding="utf-8"))}
    non_abb = []

    def codice(nome: str, file: str) -> tuple[str, str]:
        if nome in manuale:
            return manuale[nome], "manuale"
        certi, _ = codici_dap(nome + " carcere")
        if len(certi) == 1:
            return certi[0], "automatico"
        non_abb.append({"file": file, "nome_fonte": nome})
        return "", ""

    # 1. stanze non disponibili
    t = contenuti["Celle non disponibili.csv"].decode("utf-8-sig")
    righe = []
    for r in csv.DictReader(io.StringIO(t), delimiter="\t"):
        mii = r["Codice identificativo"].strip()
        if not mii:
            continue
        c = mii_code.get(mii, "")
        if not c:
            non_abb.append({"file": "Celle non disponibili.csv", "nome_fonte": f"{mii} {r['Nome carcere']}"})
        righe.append({"codice_dap": c, "mii": mii, "regione": r["Regione"], "nome_fonte": r["Nome carcere"],
                      "tipo_fonte": r["Tipo carcere"], "stanze": num(r["Numero stanze"]),
                      "stanze_non_disp": num(r["Stanze non disponibili"]),
                      "pct_stanze_non_disp_fonte": num(r["Percentuale stanze non disponibili"]),
                      "lat": num(r["Latitude"]), "lon": num(r["Longitude"])})
    scrivi(OUT / "stanze_non_disponibili_2024-10-11.csv", list(righe[0]), sorted(righe, key=lambda x: x["codice_dap"]))
    print(f"  stanze: {len(righe)} righe")

    # 2. accesso civico: capienza, presenti, organico
    t = contenuti["Foia detenuti + organico.csv"].decode("utf-8-sig")
    righe = []
    for r in csv.DictReader(io.StringIO(t), delimiter="\t"):
        c, come = codice(r["Istituto"], "Foia detenuti + organico.csv")
        tipo_rif = rif.get(c, {}).get("tipo", "")
        righe.append({"codice_dap": c, "abbinamento": come,
                      "tipo_diverso": "sì" if c and tipo_rif and tipo_rif != r["Tipo istituto"] else "",
                      "regione": r["Regione"], "provincia": r["Provincia"], "tipo_fonte": r["Tipo istituto"],
                      "nome_fonte": r["Istituto"], "pp_prev": num(r["Organico previsto"]),
                      "pp_eff": num(r["Organico presente"]), "capienza": num(r["Capienza"]),
                      "presenti": num(r["Detenuti presenti"]),
                      "scarto_organico_pct_fonte": num(r["Organico"]), "scarto_occupazione_pct_fonte": num(r["Occupazione"]),
                      "lat": num(r["Latitudine"]), "lon": num(r["Longitudine"])})
    scrivi(OUT / "accesso_civico_2024-06-30.csv", list(righe[0]), sorted(righe, key=lambda x: x["codice_dap"]))
    print(f"  accesso civico: {len(righe)} righe")

    # 3. Garante: solo aggregati per istituto
    import xlrd  # noqa: PLC0415
    wb = xlrd.open_workbook(file_contents=contenuti["Garante 11 ottobre.xls"])
    eventi = []
    sh = wb.sheet_by_name("Suicidi - Modalità")
    col = [sh.cell_value(0, j) for j in range(sh.ncols)]
    per_ist = Counter(sh.cell_value(i, col.index("Istituto")) for i in range(1, sh.nrows) if sh.cell_value(i, 0) != "")
    per_codice: dict[str, list] = defaultdict(lambda: [0, set()])
    for nome, n in per_ist.items():
        c, _ = codice(nome, "Garante 11 ottobre.xls")
        per_codice[c or f"?{nome}"][0] += n
        per_codice[c or f"?{nome}"][1].add(nome)
    for c, (n, nomi) in sorted(per_codice.items()):
        eventi.append({"evento": "suicidi", "periodo": PERIODO_GARANTE, "codice_dap": "" if c.startswith("?") else c,
                       "istituto_fonte": " | ".join(sorted(nomi)), "valore": n,
                       "come": "contati dai record individuali del foglio 'Suicidi - Modalità' [calcolato]"})
    for foglio, ev, colonna in (("Tentati suicidi", "tentati_suicidi", "Tentati suicidi"),
                                ("Atti di autolesionismo", "autolesionismo", "Atti di autolesionismo")):
        sh = wb.sheet_by_name(foglio)
        col = [sh.cell_value(0, j) for j in range(sh.ncols)]
        for i in range(1, sh.nrows):
            nome = sh.cell_value(i, col.index("Istituto"))
            if not nome:
                continue
            c, _ = codice(nome, "Garante 11 ottobre.xls")
            eventi.append({"evento": ev, "periodo": PERIODO_GARANTE, "codice_dap": c, "istituto_fonte": nome,
                           "valore": int(sh.cell_value(i, col.index(colonna))),
                           "come": f"come pubblicato (foglio '{foglio}': solo gli istituti elencati) [verificata]"})
    scrivi(OUT / "garante_2024-10-11_eventi_per_istituto.csv", list(eventi[0]), eventi)
    tot = Counter()
    for e in eventi:
        tot[e["evento"]] += e["valore"]
    print(f"  eventi: {dict(tot)}; righe {len(eventi)}")
    scrivi(OUT / "non_abbinati.csv", ["file", "nome_fonte"], non_abb)
    print(f"  non abbinati: {len(non_abb)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
