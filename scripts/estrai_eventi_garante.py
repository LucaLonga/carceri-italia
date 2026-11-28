"""Eventi critici e sanità per istituto dalla Relazione al Parlamento 2026 del Garante nazionale (dati 2025).

Tabelle (pagine del PDF 161-166 e 172, con pdftotext -layout, in locale):
  29  invii urgenti in ospedale, totale 2025
  30  i primi venticinque istituti per invii urgenti in ospedale       → garante_invii_ospedale_2025.csv
  31  istituti con sezioni S.A.I. (assistenza intensificata), posti     → garante_sezioni_sai_2025.csv
  32  istituti con sezioni A.T.S.M. (salute mentale), posti             → garante_sezioni_atsm_2025.csv
  34  principali eventi critici, serie nazionale 2019-2025             → garante_eventi_nazionali.csv
Solo aggregati. Ogni istituto riceve il codice DAP (nomi di data/reference/nomi_nel_testo.csv, tipo per
distinguere gli istituti della stessa città). Totali controllati dove la fonte li dà; nomi non abbinati,
doppioni e celle anomale in eventi_critici_da_verificare.csv. Aggiorna confronto_fonti.csv.

Uso: python scripts/estrai_eventi_garante.py --pdf archive/files/garante-relazioni-pbz39132/2026-11-28.pdf
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys

from common import DATA, norm_name, to_int

OUT = DATA / "eventi_critici"
FONTE = "Garante nazionale, Relazione al Parlamento 2026 (dati 2025)"
TIPI = {"C.C.": "CC", "CC": "CC", "C.R.": "CR", "CR": "CR", "CL": "CL", "CCF": "CCF", "II.PP.": "IP", "CC-CR": "IP"}
# correzioni di refusi della fonte (annotate tra le celle da verificare)
REFUSI = {"Canta Maria Capua Vetere": "Santa Maria Capua Vetere"}
da_verificare: list[dict] = []


def nomi_istituti() -> tuple[list[tuple[str, list[str]]], dict[str, str]]:
    righe = list(csv.DictReader((DATA / "reference" / "nomi_nel_testo.csv").open(encoding="utf-8")))
    nomi = sorted(((r["testo"], r["codici_dap"].split(";")) for r in righe), key=lambda x: -len(x[0]))
    tipo = {r["codice_dap"]: r["tipo"] for r in csv.DictReader((DATA / "reference" / "istituti.csv").open(encoding="utf-8"))}
    return nomi, tipo


def risolvi(nome: str, tipo_fonte: str, tabella: str) -> str:
    """Codice DAP di un nome di istituto della fonte, o '' (e una riga da verificare)."""
    nomi, tipo_di = nomi_istituti()
    pulito = nome.replace("‘", "'").replace("’", "'")
    for sbagliato, giusto in REFUSI.items():
        if sbagliato in pulito:
            pulito = pulito.replace(sbagliato, giusto)
            da_verificare.append({"tabella": tabella, "istituto_fonte": nome, "problema": f"refuso nella fonte: «{sbagliato}» letto come «{giusto}»"})
    # tutti i nomi riconosciuti nel testo; i codici sono l'intersezione ("Opera Milano": Opera ∩ Milano = BB39)
    trovati = [set(cod) for testo, cod in nomi
               if re.search(r"(?<!\w)" + re.escape(norm_name(testo)) + r"(?!\w)", norm_name(pulito))]
    comuni = set.intersection(*trovati) if trovati else set()
    codici = list(comuni or (max(trovati, key=len) if trovati else set()))
    codici = sorted(set(codici))
    if len(codici) > 1:
        if "REBIBBIA" in norm_name(pulito):
            codici = ["EE28"] if (tipo_fonte == "CCF" or "FEMMINILE" in norm_name(pulito)) else (
                ["EE01"] if re.search(r"N\.?C", pulito) else codici)
        if len(codici) > 1:
            t = TIPI.get(tipo_fonte, tipo_fonte)
            codici = [c for c in codici if tipo_di.get(c) == t] or codici
    if len(codici) == 1:
        return codici[0]
    da_verificare.append({"tabella": tabella, "istituto_fonte": nome,
                          "problema": f"codice DAP non determinato (candidati: {';'.join(codici) or 'nessuno'})"})
    return ""


def pagine(pdf: str, da: int, a: int) -> list[str]:
    return subprocess.run(["pdftotext", "-layout", "-f", str(da), "-l", str(a), pdf, "-"], check=True,
                          capture_output=True, text=True).stdout.splitlines()


def tra(righe: list[str], inizio: str, fine: str) -> list[str]:
    i = next(k for k, r in enumerate(righe) if inizio in r)
    j = next(k for k, r in enumerate(righe) if k > i and fine in r)
    return righe[i + 1:j]


def scrivi(nome: str, cols: list[str], righe: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / nome).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(righe)
    print(f"{nome}: {len(righe)} righe")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    a = ap.parse_args()
    testo = pagine(a.pdf, 158, 175)

    # Tabella 29: totale degli invii urgenti 2025
    t29 = next(to_int(m.group(1)) for r in tra(testo, "Tabella 29", "Tabella 30")
               if (m := re.search(r"Invio urgente ospedale con/senza ricovero\s+([\d.]+)\s*$", r)))

    # Tabella 30: "Nome - TIPO   eventi" (numero di pagina in testa ad alcune righe)
    t30, visti = [], {}
    for r in tra(testo, "Tabella 30", "8.1."):
        m = re.match(r"^\s*(?:\d{3}\s+)?(.+?)\s+-\s+(\S+)\s+(\d+)\s*$", r)
        if not m:
            continue
        nome = f"{m.group(1).strip()} - {m.group(2)}"
        codice = risolvi(nome, m.group(2), "30")
        if nome in visti:
            da_verificare.append({"tabella": "30", "istituto_fonte": nome,
                                  "problema": f"nome ripetuto nella fonte ({visti[nome]} e {m.group(3)} eventi): forse due istituti diversi [VERIFICARE]"})
        visti[nome] = m.group(3)
        t30.append({"anno": 2025, "istituto_fonte": nome, "codice_dap": codice, "invii_urgenti_ospedale": int(m.group(3)), "fonte": FONTE})
    if len(t30) != 25:
        sys.exit(f"Tabella 30: {len(t30)} righe invece di 25")

    # Tabelle 31 e 32: "Nome  TIPO  posti [(chiusura temporanea) nota]"
    def sezioni(righe: list[str], tabella: str) -> tuple[list[dict], int | None]:
        out, totale = [], None
        for r in righe:
            r2 = re.sub(r"^\s*\d{3}\s*$", "", r)
            m = re.match(r"^\s*Totale nazionale posti\s+(\d+)\s*$", r2)
            if m:
                totale = int(m.group(1))
                continue
            m = re.match(r"^\s*(.+?)\s{2,}(CCF|CC-CR|CC|CR|CL)\s+(\d+)(\s*\(chiusura temporanea\))?(?:\s+\d{1,2})?\s*$", r2)
            if m and not m.group(1).strip().startswith("Istituto"):
                nome = m.group(1).strip()
                out.append({"anno": 2025, "istituto_fonte": nome, "tipo_fonte": m.group(2),
                            "codice_dap": risolvi(nome, m.group(2), tabella), "posti": int(m.group(3)),
                            "chiusura_temporanea": "si" if m.group(4) else "no", "fonte": FONTE})
        return out, totale

    t31, tot31 = sezioni(tra(testo, "Tabella 31", "8.2."), "31")
    if tot31 is None or sum(r["posti"] for r in t31) != tot31:
        sys.exit(f"Tabella 31: somma {sum(r['posti'] for r in t31)} ≠ totale {tot31}")
    t32, _ = sezioni(tra(testo, "Tabella 32", "8.3."), "32")
    da_verificare.append({"tabella": "32", "istituto_fonte": "(tutta la tabella)",
                          "problema": f"la fonte non dà il totale: {len(t32)} istituti, {sum(r['posti'] for r in t32)} posti (compresi quelli in chiusura temporanea), somma non verificabile"})

    # Tabella 34: etichette su più righe; una riga di testo minuscola subito dopo i numeri continua l'etichetta
    t34, etichetta, ultima, anni = [], [], None, []
    for r in tra(testo, "Tabella 34", "11. Monitoraggio"):
        s = " ".join(r.split())
        if not s:
            continue
        if s.startswith("Eventi critici"):
            anni = re.findall(r"20\d{2}", s)
            continue
        num = r"(?:\d+,\d+%|\d+%|\d{1,3}(?:\.\d{3})*)"
        m = re.match(rf"^(.*?)\s*({num}(?:\s+{num}){{{len(anni) - 1}}})(?:\s+\d{{3}})?$", s) if anni else None
        if m and anni:
            ultima = {"etichetta": etichetta + ([m.group(1)] if m.group(1) else []), "valori": m.group(2).split()}
            t34.append(ultima)
            etichetta = []
        elif ultima is not None and s[0].islower():
            ultima["etichetta"].append(s)
        else:
            etichetta.append(s)
    serie = []
    for x in t34:
        evento = " ".join(x["etichetta"])
        for anno, v in zip(anni, x["valori"]):
            serie.append({"anno": int(anno), "evento": evento,
                          "valore": float(v.rstrip("%").replace(",", ".")) if v.endswith("%") else to_int(v),
                          "unita": "percentuale" if v.endswith("%") else "numero", "livello": "nazionale", "fonte": FONTE})
    eventi = {r["evento"] for r in serie}
    tot_nome = next(e for e in eventi if e.startswith("Totale tendenza"))
    esclusi = {tot_nome} | {e for e in eventi if e.startswith(("Rapporto", "Totale media"))}
    for anno in map(int, anni):
        somma = sum(r["valore"] for r in serie if r["anno"] == anno and r["evento"] not in esclusi)
        tot = next(r["valore"] for r in serie if r["anno"] == anno and r["evento"] == tot_nome)
        if somma != tot:
            da_verificare.append({"tabella": "34", "istituto_fonte": f"(nazionale {anno})",
                                  "problema": f"la somma degli eventi ({somma}) non coincide con il «{tot_nome}» ({tot})"})
    invii_2025 = next(r["valore"] for r in serie if r["anno"] == 2025 and r["evento"].startswith("Invio urgente"))
    if invii_2025 != t29:
        da_verificare.append({"tabella": "29/34", "istituto_fonte": "(nazionale 2025)",
                              "problema": f"invii urgenti: {t29} nella tabella 29, {invii_2025} nella tabella 34"})

    scrivi("garante_eventi_nazionali.csv", ["anno", "evento", "valore", "unita", "livello", "fonte"], serie)
    scrivi("garante_invii_ospedale_2025.csv", ["anno", "istituto_fonte", "codice_dap", "invii_urgenti_ospedale", "fonte"], t30)
    cols = ["anno", "istituto_fonte", "tipo_fonte", "codice_dap", "posti", "chiusura_temporanea", "fonte"]
    scrivi("garante_sezioni_sai_2025.csv", cols, t31)
    scrivi("garante_sezioni_atsm_2025.csv", cols, t32)
    scrivi("eventi_critici_da_verificare.csv", ["tabella", "istituto_fonte", "problema"], da_verificare)
    confronto(serie)
    return 0


def confronto(serie: list[dict]) -> None:
    """Stessa grandezza, fonti diverse: tutti i valori uno accanto all'altro, senza sceglierne uno."""
    righe = []
    # Ministero, serie "Eventi critici negli istituti penitenziari" (data/serie/eventi_critici.csv)
    mini = list(csv.DictReader((DATA / "serie" / "eventi_critici.csv").open(encoding="utf-8")))
    mappa = {"Suicidi | valore assoluto": "suicidi", "Decessi per cause naturali | valore assoluto": "decessi per cause naturali",
             "Presenza media detenuti (*)": "presenza media detenuti"}
    for r in mini:
        if r["colonna"] in mappa and r["riga"].isdigit():
            righe.append({"anno": int(r["riga"]), "grandezza": mappa[r["colonna"]], "livello": "nazionale",
                          "fonte": "Ministero della Giustizia, DAP: Eventi critici negli istituti penitenziari - Anni 1992-2025",
                          "voce_nella_fonte": r["colonna"], "valore": r["valore_num"]})
    mappa_g = {"Suicidi": "suicidi", "Decessi": "decessi (tutte le cause)", "Totale media detenuti presenti": "presenza media detenuti"}
    for r in serie:
        if r["evento"] in mappa_g:
            righe.append({"anno": r["anno"], "grandezza": mappa_g[r["evento"]], "livello": "nazionale",
                          "fonte": FONTE + ", Tabella 34", "voce_nella_fonte": r["evento"], "valore": r["valore"]})
    righe = [r for r in righe if 2019 <= r["anno"] <= 2025]
    # differenza tra le fonti, per anno e grandezza, quando la grandezza è la stessa
    per = {}
    for r in righe:
        per.setdefault((r["anno"], r["grandezza"]), []).append(r)
    for (_, _), rr in per.items():
        valori = sorted({str(r["valore"]) for r in rr})
        for r in rr:
            r["nota"] = "" if len(rr) == 1 else ("fonti concordi" if len(valori) == 1 else f"fonti diverse: {' / '.join(valori)}")
    for r in righe:
        if r["grandezza"].startswith("decessi"):
            r["nota"] = (r.get("nota", "") + "; " if r.get("nota") else "") + \
                "definizioni diverse: il Ministero conta le cause naturali, il Garante tutti i decessi"
    righe.sort(key=lambda r: (r["grandezza"], r["anno"], r["fonte"]))
    scrivi("confronto_fonti.csv", ["anno", "grandezza", "livello", "fonte", "voce_nella_fonte", "valore", "nota"], righe)


if __name__ == "__main__":
    sys.exit(main())
