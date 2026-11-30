"""Esecuzione penale esterna (misure alternative, messa alla prova, sanzioni di comunità): statistiche del
Dipartimento per la giustizia minorile e di comunità (DGMC), dati SIEPE degli UEPE.

1. inventario delle voci della pagina statistiche?selectedNode=0_2_25 → data/storico/inventario_dgmc.csv;
2. ogni voce ha un PDF: copia integrale (archive/files/, fuori da git) nella release documenti-AAAA-MM,
   testo in archive/text/, riga in archive/manifest.csv; un PDF già nel manifest non si riscarica;
3. le serie territoriali (l'edizione più recente) diventano tabelle:
   - data/serie/uepe_regione.csv: soggetti in carico al 31 dicembre per regione e misura, dal 2014; ogni riga ha
     15 valori e `controllo` dice se la somma delle misure coincide con il totale;
   - data/serie/uepe_ufficio.csv: dati di flusso (soggetti in carico nell'anno) per ufficio UEPE e voce, dal 2018,
     formato lungo (i soggetti con più incarichi sono contati una volta per voce; la nazionale non è la somma).
   Il testo dei PDF si legge con pdftotext -layout se c'è (in locale), altrimenti con pypdf in modalità layout.

Le fotografie quindicinali "Adulti in area penale esterna - <data>" (circa 30 pagine di analisi) per ora si
conservano solo come documenti, con il testo [DA FARE: tabelle, se servono].

Uso: python scripts/fetch_uepe.py
"""
from __future__ import annotations

import csv
import io
import logging
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from pypdf import PdfReader

from archive_sources import CAMPI as CAMPI_MANIFEST, MANIFEST, pdf_a_markdown
from common import ARCHIVE, DATA, LIMITE_GIT, ROOT, data_da_titolo, get, pubblica_in_release, release_gia_caricata, scrivi_testo, sha256, to_int, today

logging.getLogger("pypdf").setLevel(logging.ERROR)

ELENCO = "https://www.giustizia.it/giustizia/page/it/statistiche?selectedNode=0_2_25&page={n}"
INVENTARIO = DATA / "storico" / "inventario_dgmc.csv"
MISURE = ["affidamento_in_prova", "affidamento_di_cui_casi_particolari", "detenzione_domiciliare", "semiliberta",
          "semidetenzione", "liberta_controllata", "detenzione_domiciliare_sostitutiva", "semiliberta_sostitutiva",
          "lavoro_pubblica_utilita_sostitutivo", "liberta_vigilata", "lpu_legge_stupefacenti", "lpu_codice_strada",
          "sospensione_condizionale", "messa_alla_prova", "totale"]
RIGA = re.compile(r"^\s*31/12/(\d{4})\s+(.*)$")
TESTATA = re.compile(r"^\s*(SITUAZIONE NAZIONALE|REGIONE\s+.+|U\.?\s?L?\.?\s?E\.?\s?P\.?\s?E\.?\s+.+|UFFICIO\s+.+|UIEPE\s+.+|ULEPE\s+.+)\s*$")


def inventario() -> list[dict]:
    voci, visti = [], set()
    for n in range(1, 30):
        soup = BeautifulSoup(get(ELENCO.format(n=n), pause=1.5).text, "lxml")
        nuove = [(" ".join(a.get_text().split()), urljoin(ELENCO, a["href"])) for a in soup.find_all("a", href=True)
                 if "contentId=SST" in a["href"]]
        nuove = [x for x in nuove if x[1] not in visti]
        if not nuove:
            break
        for titolo, url in nuove:
            visti.add(url)
            voci.append({"data": data_da_titolo(titolo) or "", "titolo": titolo, "url": url})
    return voci


def testo_layout(pdf: bytes) -> str:
    if shutil.which("pdftotext"):
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(pdf)
            f.flush()
            return subprocess.run(["pdftotext", "-layout", f.name, "-"], check=True, capture_output=True, text=True).stdout
    return "\n".join(p.extract_text(extraction_mode="layout") or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def serie_territoriale(testo: str, livello: str) -> list[dict]:
    righe, territorio = [], ""
    for riga in testo.splitlines():
        t = TESTATA.match(riga)
        if t:
            territorio = " ".join(t.group(1).split())
            continue
        m = RIGA.match(riga)
        if not m or not territorio:
            continue
        valori = [0 if v == "-" else to_int(v) for v in m.group(2).split()]
        r = {"livello": livello, "territorio": territorio, "data": f"{m.group(1)}-12-31"}
        if len(valori) == len(MISURE) and None not in valori:
            r.update(dict(zip(MISURE, valori)))
            misure = sum(v for k, v in zip(MISURE, valori) if k not in ("affidamento_di_cui_casi_particolari", "totale"))
            r["controllo"] = "somma = totale" if misure == r["totale"] else f"somma {misure} ≠ totale [VERIFICARE]"
        else:
            r["controllo"] = f"riga letta male: {len(valori)} valori [VERIFICARE sul PDF]"
        righe.append(r)
    return righe


VOCE_SPEZZATA = {"Lavoro di pubblica utilità - violazione legge sugli": "Lavoro di pubblica utilità - violazione legge sugli stupefacenti"}


def serie_uffici(testo: str) -> tuple[list[dict], list[dict]]:
    """(righe complete, righe con celle vuote nel PDF: non si indovinano, si annotano da verificare)."""
    righe, incomplete, territorio, anni, etichetta, intestato = [], [], "", [], "", False
    for riga in testo.splitlines():
        r = " ".join(riga.split())
        if not r:
            continue
        if r == "Situazione nazionale" or re.match(r"^Uff\w+ di ", r):  # anche refusi ("Uffiico di Gorizia")
            territorio, anni, intestato = re.sub(r"^Uff\w+ di ", "Ufficio di ", r), [], True
            continue
        if r.startswith("Periodo di presa in carico"):
            # intestazione senza "Ufficio di" (es. "Napoli"): è la riga di testo subito prima
            if not intestato and etichetta and not re.search(r"\d", etichetta):
                territorio, anni = f"Ufficio di {etichetta}", []
            intestato, etichetta = False, ""
            continue
        if re.fullmatch(r"(?:(?:19|20)\d{2}\s*){3,}", r):
            anni = r.split()
            continue
        m = re.match(r"^(.*?)\s*((?:(?:\d{1,3}(?:\.\d{3})*|-)\s*)+)$", r)
        valori = m.group(2).split() if m else []
        if territorio and anni and len(valori) == len(anni):
            voce = (m.group(1) or etichetta).strip()
            voce = VOCE_SPEZZATA.get(voce, voce)
            for anno, v in zip(anni, valori):
                righe.append({"livello": "ufficio", "territorio": territorio, "anno": anno, "voce": voce,
                              "valore": 0 if v == "-" else to_int(v)})
            etichetta = ""
        elif territorio and anni and valori and len(valori) < len(anni) and (m.group(1) or etichetta):
            incomplete.append({"territorio": territorio, "voce": VOCE_SPEZZATA.get((m.group(1) or etichetta).strip(),
                               (m.group(1) or etichetta).strip()), "valori_letti": " ".join(valori),
                               "anni": " ".join(anni), "nota": "celle vuote nel PDF [VERIFICARE]"})
            etichetta = ""
        else:
            etichetta = r
    return righe, incomplete


def scrivi_csv(p: Path, cols: list[str], righe: list[dict]) -> None:
    """Un file solo; se supera il limite di git, una cartella con un file per anno (<nome>/<anno>.csv)."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(righe)
    cartella = p.with_suffix("")
    for vecchio in [p, *sorted(cartella.glob("*.csv"))]:
        vecchio.unlink(missing_ok=True)
    if len(buf.getvalue().encode("utf-8")) <= 0.9 * LIMITE_GIT:
        p.write_text(buf.getvalue(), encoding="utf-8")
        return
    cartella.mkdir(exist_ok=True)
    chiave = "anno" if "anno" in cols else "data"
    for anno in sorted({str(r[chiave])[:4] for r in righe}):
        with (cartella / f"{anno}.csv").open("w", newline="", encoding="utf-8") as f:
            ww = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            ww.writeheader()
            ww.writerows(r for r in righe if str(r[chiave])[:4] == anno)


def main() -> int:
    # pagine già viste: il PDF è lo stesso, non si riapre la pagina (meno richieste al Ministero)
    noti = {r["url"]: r["pdf"] for r in csv.DictReader(INVENTARIO.open(encoding="utf-8")) if r.get("pdf")} if INVENTARIO.exists() else {}
    voci = inventario()
    INVENTARIO.parent.mkdir(parents=True, exist_ok=True)
    with INVENTARIO.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["data", "titolo", "url", "pdf"])
        w.writeheader()
        manifest = {r["url"]: r for r in csv.DictReader(MANIFEST.open(encoding="utf-8"))} if MANIFEST.exists() else {}
        pdf_di, nuovi_pdf = {}, 0
        for v in voci:
            if v["url"] in noti:
                pdf = noti[v["url"]]
            else:
                soup = BeautifulSoup(get(v["url"], pause=1.5).text, "lxml")
                pdf = next((urljoin(v["url"], a["href"]) for a in soup.find_all("a", href=True)
                            if a["href"].lower().endswith(".pdf")), "")
            v["pdf"] = pdf
            w.writerow(v)
            if not pdf:
                continue
            pdf_di[v["titolo"]] = pdf
            if pdf in manifest:
                continue
            nuovi_pdf += 1
            contenuto = get(pdf, pause=1.5).content
            fid = "dgmc-" + re.sub(r"[^a-z0-9]+", "-", Path(pdf).stem.lower()).strip("-")[:70]
            dest = ARCHIVE / "files" / fid / f"{today()}.pdf"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(contenuto)
            scrivi_testo(fid, pdf_a_markdown(contenuto, pdf))
            h = sha256(contenuto)
            riga = {"data": today(), "id": fid, "url": pdf, "sha256": h, "dimensione": len(contenuto),
                    "file": str(dest.relative_to(ROOT)),
                    "release_url": release_gia_caricata(h, MANIFEST) or pubblica_in_release(dest, f"{fid}_{dest.name}"),
                    "wayback": "", "esito": "salvato (fetch_uepe)"}
            with MANIFEST.open("a", newline="", encoding="utf-8") as fm:
                csv.DictWriter(fm, fieldnames=CAMPI_MANIFEST).writerow(riga)
            manifest[pdf] = riga
            print("salvato", fid)
    print(f"voci: {len(voci)}; con PDF: {len(pdf_di)}; PDF nuovi: {nuovi_pdf}")
    if not nuovi_pdf and (DATA / "serie" / "uepe_regione.csv").exists() and (DATA / "serie" / "uepe_ufficio.csv").exists():
        print("nessun PDF nuovo: le serie territoriali non si rileggono")
        return 0

    for livello, chiave, uscita in (("regione", "per regione", "uepe_regione.csv"), ("ufficio", "per ufficio", "uepe_ufficio.csv")):
        edizioni = sorted((t for t in pdf_di if "Dati territoriali " + chiave in t), key=lambda t: re.findall(r"\d{4}", t)[-1])
        if not edizioni:
            print(f"nessuna serie {chiave}")
            continue
        ultima = edizioni[-1]
        testo = testo_layout(get(pdf_di[ultima], pause=1.5).content)
        if livello == "regione":
            righe = serie_territoriale(testo, livello)
            cols = ["livello", "territorio", "data", *MISURE, "controllo"]
            nota = f"{sum(r['controllo'] == 'somma = totale' for r in righe)} con la somma che torna"
        else:
            righe, incomplete = serie_uffici(testo)
            for r in righe:
                r["voce"] = re.sub(r"\s*\(\d\)$", "", r["voce"])  # "Totale soggetti in carico (1)": la nota
            cols = ["livello", "territorio", "anno", "voce", "valore"]
            nota = (f"{len({r['territorio'] for r in righe})} territori, {len({r['voce'] for r in righe})} voci, "
                    f"{len(incomplete)} righe da verificare in uepe_ufficio_da_verificare.csv")
            with (DATA / "serie" / "uepe_ufficio_da_verificare.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["territorio", "voce", "valori_letti", "anni", "nota"])
                w.writeheader()
                w.writerows(incomplete)
        scrivi_csv(DATA / "serie" / uscita, cols, righe)
        print(f"{uscita}: {len(righe)} righe da «{ultima}», {nota}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
