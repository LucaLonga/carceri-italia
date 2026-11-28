"""REMS dalla Relazione al Parlamento del Garante nazionale (tabelle di fonte SMOP), con controllo dei totali.

Legge il PDF della relazione (copia locale in archive/files/, o scaricata da release_url del manifest) con
`pdftotext -layout` (poppler: in locale, non su GitHub Actions) e scrive in data/rems/:
  rems_<anno>.csv          per REMS: regione, comune, capienza, ospiti, posti disponibili        (Tabella 57)
  lista_attesa_<anno>.csv  per regione di competenza: presenti in lista per priorità (Tabella 59),
                           tempi di permanenza in lista (Tabella 60), esiti della gestione (Tabella 61)
I numeri delle note a piè di pagina attaccati ai nomi delle regioni ("Molise 14") si scartano. Se una somma
di colonna non coincide con la riga "Totale" della tabella, lo script si ferma.

Uso:  python scripts/estrai_rems_garante.py --pdf archive/files/garante-relazioni-pbz39132/2026-11-28.pdf \
          --anno 2025 --pagine 222-231
(Relazione al Parlamento 2026, dati al 31.12.2025; le pagine sono quelle del PDF.)
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys

from common import DATA

REGIONI = ["Abruzzo", "Basilicata", "Calabria", "Campania", "Emilia-Romagna", "Friuli-Venezia Giulia", "Lazio",
           "Liguria", "Lombardia", "Marche", "Molise", "P.A. Bolzano", "P.A. Trento", "Piemonte", "Puglia",
           "Sardegna", "Sicilia", "Toscana", "Trentino-Alto Adige", "Umbria", "Valle d’Aosta", "Veneto"]
NUM = r"(\d+|—|-)"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("Valle D’Aosta", "Valle d’Aosta").replace("P.A . Trent o", "P.A. Trento")).strip()


def regione_in_testa(riga: str) -> tuple[str, str]:
    """(regione, resto della riga) se la riga comincia con una regione (con l'eventuale nota numerica dopo)."""
    r = norm(riga)
    for reg in sorted(REGIONI, key=len, reverse=True):
        if r.startswith(reg):
            resto = r[len(reg):]
            m = re.match(r"\s+(\d{1,2})(?=\s+\D)", resto)  # nota a piè di pagina: un numero seguito da testo
            return reg, (resto[m.end():] if m else resto).strip()
    return "", r


SENZA_SIGLA = {"Reggio Emilia": "Emilia-Romagna", "Udine": "Friuli-Venezia Giulia", "Rieti": "Lazio"}


def province_regioni() -> dict[str, str]:
    """sigla di provincia -> regione (nei nomi di REGIONI), dalla tabella di raccordo degli istituti."""
    out = {}
    for r in csv.DictReader((DATA / "reference" / "istituti.csv").open(encoding="utf-8")):
        reg = next((x for x in REGIONI if norm(x).upper().replace("-", " ") == r["regione"].upper().replace("-", " ")), "")
        if r["regione"].upper().startswith("TRENTINO"):
            reg = "Trentino-Alto Adige"
        for s in (r["provincia"], r["sigla_prov_attuale"]):
            if s and reg:
                out[s] = reg
    return out


def intero(x: str):
    return None if x in ("—", "-") else int(x)


def sezione(testo: str, inizio: str, fine: str) -> list[str]:
    i = testo.index(inizio)
    j = testo.index(fine, i + 1) if fine else len(testo)
    return testo[i:j].splitlines()


def tabella_per_regione(righe: list[str], n: int) -> tuple[list[dict], list[int]]:
    """Righe 'Regione n1 ... nN' e la riga del totale."""
    out, totale = [], None
    for riga in righe:
        r = norm(riga)
        m_tot = re.match(r"^(?:\d+\s+)?Totale(?: nazionale)?\s+((?:\d+\s*){%d})$" % n, r)
        if m_tot:
            totale = [int(x) for x in m_tot.group(1).split()]
            continue
        reg, resto = regione_in_testa(re.sub(r"^\d{3}\s+", "", r))  # numero di pagina in testa alla riga
        nums = resto.split()
        if len(nums) == n + 1 and len(nums[-1]) == 3:  # numero di pagina in coda ("Molise 2 0 2 213")
            nums = nums[:-1]
        if reg and len(nums) == n and all(x.isdigit() for x in nums):
            out.append({"regione": reg, "valori": [int(x) for x in nums]})
    return out, totale


def controlla(nome: str, righe: list[dict], totale: list[int] | None) -> None:
    if totale is None:
        sys.exit(f"{nome}: riga del totale non trovata")
    somme = [sum(r["valori"][k] for r in righe) for k in range(len(totale))]
    # l'ultima colonna delle tabelle 60 è una media: non si somma
    confronta = somme[:-1] if nome == "Tabella 60" else somme
    if confronta != totale[: len(confronta)]:
        sys.exit(f"{nome}: somme {somme} diverse dal totale {totale}")
    print(f"{nome}: {len(righe)} righe, totali verificati {totale}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--anno", required=True)
    ap.add_argument("--pagine", required=True, help="es. 222-231")
    a = ap.parse_args()
    f, l = a.pagine.split("-")
    testo = subprocess.run(["pdftotext", "-layout", "-f", f, "-l", l, a.pdf, "-"], check=True,
                           capture_output=True, text=True).stdout

    # Tabella 57: una riga per REMS. Le etichette di regione sono centrate sul gruppo di righe, quindi la
    # regione si ricava dalla sigla di provincia della REMS (tabella di raccordo degli istituti)
    prov_reg = province_regioni()
    rems, tot57 = [], None
    for riga in sezione(testo, "Tabella 57", "Tabella 58"):
        r = norm(riga)
        m = re.match(r"^(?:\d{3}\s+)?Totale nazionale\s+(\d+)\s+(\d+)\s+(\d+)$", r)
        if m:
            tot57 = [int(x) for x in m.groups()]
            continue
        _, resto = regione_in_testa(r)
        resto = re.sub(r"^\d{1,2}\s+(?=\D)", "", resto)          # nota a piè di pagina in testa
        resto = re.sub(r"(\d+\s+\d+\s+\d+)\s+\d{3}$", r"\1", resto)  # numero di pagina in coda
        m = re.match(r"^(.*?\S)\s+(\d+)\s+(\d+)\s+(\d+)$", resto)
        if not m or resto.startswith("Non è presente"):
            continue
        nome = m.group(1)
        sigla = re.search(r"\(([A-Z]{2})\)", nome)
        regione = prov_reg.get(sigla.group(1), "") if sigla else SENZA_SIGLA.get(nome, "")
        if not regione:
            sys.exit(f"Tabella 57: regione non trovata per {nome!r}")
        rems.append({"regione": regione, "rems": nome, "valori": [int(m.group(k)) for k in (2, 3, 4)]})
    controlla("Tabella 57", rems, tot57)

    t59, tot59 = tabella_per_regione(sezione(testo, "Tabella 59", "Tabella 60"), 9)
    controlla("Tabella 59", t59, tot59)
    t60, tot60 = tabella_per_regione(sezione(testo, "Tabella 60", "Tabella 61"), 4)
    controlla("Tabella 60", t60, tot60)
    t61, tot61 = tabella_per_regione(sezione(testo, "Tabella 61", ""), 3)
    controlla("Tabella 61", t61, tot61)

    out = DATA / "rems"
    out.mkdir(parents=True, exist_ok=True)
    with (out / f"rems_{a.anno}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["anno", "regione", "rems", "capienza", "ospiti", "posti_disponibili"])
        for r in rems:
            w.writerow([a.anno, r["regione"], r["rems"], *r["valori"]])
    c59 = ["presenti_in_lista", "prioritari", "prioritari_in_ip_sine_titulo", "prioritari_in_spdc", "non_prioritari",
           "non_prioritari_con_ptri_non_rems", "temporaneamente_non_inseribili", "non_inseribili_in_ip_cum_titulo",
           "non_inseribili_in_rems_extra_regione"]
    c60 = ["permanenza_meno_6_mesi", "permanenza_6_12_mesi", "permanenza_oltre_1_anno", "permanenza_media_giorni"]
    c61 = ["nuove_assegnazioni", "revocati_da_lista", "inseriti_in_rems"]
    per_reg: dict[str, dict] = {}
    for tab, cols in ((t59, c59), (t60, c60), (t61, c61)):
        for r in tab:
            per_reg.setdefault(r["regione"], {}).update(dict(zip(cols, r["valori"])))
    with (out / f"lista_attesa_{a.anno}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["anno", "regione", *c59, *c60, *c61])
        w.writeheader()
        for reg in REGIONI:
            if reg in per_reg:
                w.writerow({"anno": a.anno, "regione": reg, **per_reg[reg]})
    print(f"scritti data/rems/rems_{a.anno}.csv e lista_attesa_{a.anno}.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
