"""Piano di edilizia penitenziaria dagli allegati 1 e 2 della risposta del Governo al CPT (CPT/Inf (2026) 44,
aggiornamento "May 2026"), con controllo dei totali sulle righe di sintesi.

  Allegato 1 "Plan of Prison Building" (pagine 50-58 del PDF):
    piano_sintesi.csv      p. 58 "Total recap": per ente attuatore (DAP, DGMC, MIT, Commissario) posti consegnati
                           (ott. 2022-dic. 2024, 2025, 1° trimestre 2026, totale) e posti del piano 2025-2027
                           (2025, 2026 aggiornato, 2027, totale); la riga senza ente è il totale
    piano_interventi.csv   pp. 52-56: un intervento per riga, per linea del Commissario (1 progetti DAP, 2 moduli,
                           2 padiglioni, 3 manutenzione straordinaria, 5 progetti MIT): istituto, posti, priorità,
                           gara, progettazione, inizio e fine lavori
  Allegato 2 "Detail of the places to be recovered" (pp. 59-60):
    posti_da_recuperare.csv  per azione: istituto, intervento, posti
Controlli: somma delle righe = "Sub-Total" e "Total" di ogni tabella; totale di ogni linea = posti nell'intestazione;
somma degli enti = riga del totale nella sintesi. Se un controllo non torna si annota [VERIFICARE] in controlli.csv
(non si corregge la fonte). Codice DAP: scripts/istituti_nel_testo.py, poi abbinamento_manuale.csv.

Richiede pdftotext. Uso: python scripts/estrai_edilizia_cpt.py --pdf archive/files/cpt-inf-2026-44/<data>.pdf
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys

from common import DATA
from istituti_nel_testo import codici_dap

OUT = DATA / "edilizia"


def num(s: str) -> int:
    return int(s.replace(".", "").replace(",", ""))


def pagine(pdf: str) -> list[str]:
    return subprocess.run(["pdftotext", "-layout", pdf, "-"], check=True, capture_output=True, text=True).stdout.split("\f")


def scrivi(nome: str, righe: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / nome).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    a = ap.parse_args()
    p = pagine(a.pdf)
    controlli = []

    def controlla(cosa: str, calcolato: int, fonte: int) -> None:
        controlli.append({"controllo": cosa, "calcolato": calcolato, "fonte": fonte,
                          "esito": "ok" if calcolato == fonte else "[VERIFICARE] la fonte non torna"})

    manuale = {}
    pm = OUT / "abbinamento_manuale.csv"
    if pm.exists():
        manuale = {r["nome_fonte"]: r["codice_dap"] for r in csv.DictReader(pm.open(encoding="utf-8"))}

    def codice(nome: str) -> str:
        if nome in manuale:
            return manuale[nome]
        for prova in (nome, nome.title()):
            certi, _ = codici_dap(re.sub(r"\b(CC|CR|C\.C\.|remand prison|prison)\b", " ", prova, flags=re.I) + " carcere")
            if len(certi) == 1:
                return certi[0]
        return ""

    # --- sintesi (p. 58)
    sintesi = []
    for riga in p[57].splitlines():
        m = re.match(r"^\s*(DAP|DGMC|MIT|CS)?\s+((?:n\.a\.|[\d.]+)(?:\s+(?:n\.a\.|[\d.]+)){7})\s*$", riga)
        if not m:
            continue
        v = [None if x == "n.a." else num(x) for x in m.group(2).split()]
        sintesi.append({"ente": m.group(1) or "Totale", "consegnati_2022_10_2024_12": v[0], "consegnati_2025": v[1],
                        "consegnati_2026_t1": v[2], "consegnati_totale_2022_10_2026_03": v[3], "piano_2025": v[4],
                        "piano_2026_aggiornato": v[5], "piano_2027": v[6], "piano_totale_2025_2027": v[7]})
    tot = next(r for r in sintesi if r["ente"] == "Totale")
    for k in list(tot)[1:]:
        controlla(f"sintesi p. 58, {k}: somma degli enti = totale", sum(r[k] or 0 for r in sintesi if r["ente"] != "Totale"), tot[k])
    for r in sintesi:
        if r["ente"] != "Totale":
            controlla(f"sintesi p. 58, {r['ente']}: consegnati 2022-2024 + 2025 + 2026 T1 = totale consegnati",
                      sum(r[k] or 0 for k in ("consegnati_2022_10_2024_12", "consegnati_2025", "consegnati_2026_t1")),
                      r["consegnati_totale_2022_10_2026_03"])
            controlla(f"sintesi p. 58, {r['ente']}: piano 2025 + 2026 + 2027 = totale piano",
                      sum(r[k] or 0 for k in ("piano_2025", "piano_2026_aggiornato", "piano_2027")), r["piano_totale_2025_2027"])
    scrivi("piano_sintesi.csv", sintesi)

    # --- interventi per linea (pp. 52-56)
    linee = {51: "1 · progetti DAP (poteri del Commissario)", 52: "2 · moduli", 53: "2 · padiglioni",
             54: "3 · manutenzione straordinaria (prima parte)", 55: "5 · progetti MIT (poteri del Commissario)"}
    interventi = []
    for pg, linea in linee.items():
        testo = p[pg]
        intest = re.search(r"\n\s*(n\.d\.|\d+)\s+([\d.]+)\s+Invitalia", testo)
        posti_intest = num(intest.group(2)) if intest else None
        priorita, righe_l, subtot = "", [], []
        for riga in testo.splitlines():
            r = riga.strip()
            if r.startswith("PRIORITIES"):
                priorita = "prioritario"
            elif r.startswith("NON PRIORITIES"):
                priorita = "non prioritario"
            m_sub = re.match(r"^Sub-?\s?Total[e]?\s+([\d.]+)$", r)
            m_tot = re.match(r"^Total[e]?\s+([\d.]+)$", r)
            if m_sub:
                subtot.append(num(m_sub.group(1)))
                continue
            if m_tot:
                totale = num(m_tot.group(1))
                continue
            m = re.match(r"^(?:(\d{1,2})\s+)?(\S.*?)\s{2,}(\d{1,4})\s{2,}(.+)$", r)
            if not m or m.group(2).startswith(("Prisons", "Tender")) or m.group(4).startswith("Invitalia") \
                    or not re.search(r"[A-Za-z]", m.group(2)):
                continue
            nome, posti, resto = m.group(2).strip(), int(m.group(3)), re.split(r"\s{2,}", m.group(4).strip())
            resto += [""] * (4 - len(resto))
            righe_l.append({"linea": linea, "priorita": priorita, "n": m.group(1) or "", "istituto_fonte": nome,
                            "codice_dap": codice(nome), "posti": posti, "gara": resto[0], "progettazione": resto[1],
                            "inizio_lavori": resto[2], "fine_lavori": resto[3]})
        if linea.startswith("5"):  # colonne: fine progettazione, gara lavori, inizio, fine
            for r in righe_l:
                r["progettazione"], r["gara"] = r["gara"], r["progettazione"]
        controlla(f"linea {linea}: somma degli interventi = Total", sum(r["posti"] for r in righe_l), totale)
        if subtot:
            controlla(f"linea {linea}: Sub-Total prioritari + non prioritari = Total", sum(subtot), totale)
            for etichetta, st in zip(("prioritario", "non prioritario"), subtot):
                controlla(f"linea {linea}: somma {etichetta} = Sub-Total", sum(r["posti"] for r in righe_l if r["priorita"] == etichetta), st)
        if posti_intest is not None:
            controlla(f"linea {linea}: Total = posti nell'intestazione della tabella", totale, posti_intest)
        interventi += righe_l
    scrivi("piano_interventi.csv", interventi)

    # --- allegato 2 (pp. 59-60)
    da_recuperare, azione, gruppo, tutta = [], "", [], []
    for riga in (p[58] + "\n" + p[59]).splitlines():
        r = riga.strip()
        m_az = re.match(r"^Action (\d)\s*[–-]\s*(.+)$", r)
        if m_az:
            azione = f"{m_az.group(1)} · {m_az.group(2).split('(')[0].strip()}"
            gruppo, tutta = [], []
            continue
        m_tot = re.match(r"^(Sub ?[Tt]otal|Total)\s+([\d.]+)$", r)
        if m_tot and azione:
            sub = m_tot.group(1).lower().startswith("sub")
            righe_c = gruppo if sub else tutta
            controlla(f"allegato 2, azione {azione}: somma delle righe = {m_tot.group(1)}", sum(x["posti"] for x in righe_c), num(m_tot.group(2)))
            if sub:
                gruppo = []
            continue
        m = re.match(r"^([A-Z][A-Za-zÀ-ÿ'’. ]+?(?:prison|prisonm|Emilia))\s{2,}(.+?)\s{2,}(\d{1,4})$", r)
        if m and azione:
            x = {"azione": azione, "istituto_fonte": m.group(1).strip(), "codice_dap": codice(m.group(1)),
                 "intervento": m.group(2).strip(), "posti": int(m.group(3))}
            da_recuperare.append(x)
            gruppo.append(x)
            tutta.append(x)
        elif m_tot is None and azione.startswith("2") and r.startswith("Total"):
            pass
    # i totali "Total" dell'azione 2 coprono entrambi i sub-totali: ricontrollo sull'intera azione
    for az in sorted({x["azione"] for x in da_recuperare}):
        controlli.append({"controllo": f"allegato 2, azione {az}: posti in tutto", "calcolato": sum(x["posti"] for x in da_recuperare if x["azione"] == az),
                          "fonte": "", "esito": "informativo"})
    scrivi("posti_da_recuperare.csv", da_recuperare)
    scrivi("controlli.csv", controlli)
    ko = [c for c in controlli if c["esito"].startswith("[VERIFICARE")]
    print(f"sintesi {len(sintesi)} righe; interventi {len(interventi)}; da recuperare {len(da_recuperare)}; "
          f"controlli {len(controlli)}, da verificare {len(ko)}")
    for c in ko:
        print("  ", c["controllo"], c["calcolato"], "≠", c["fonte"])
    senza = sorted({r["istituto_fonte"] for r in interventi + da_recuperare if not r["codice_dap"]})
    print("senza codice DAP:", senza)
    return 0


if __name__ == "__main__":
    sys.exit(main())
