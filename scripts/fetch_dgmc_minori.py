"""Ambito D (minori): statistiche del Dipartimento per la giustizia minorile e di comunità (DGMC) sui servizi
minorili dell'area penale. Solo archivio e serie, nessuna analisi.

1. inventario delle voci della pagina statistiche?selectedNode=0_6 (minorenni), solo quelle dell'area penale:
   "Minorenni e giovani adulti in carico ai Servizi minorili" (edizioni quindicinali), flussi annuali di
   IPM, CPA, comunità, USSM, centri diurni → data/minori/inventario_dgmc_minori.csv;
2. ogni voce ha un PDF: copia integrale (archive/files/, fuori da git) nella release documenti-AAAA-MM, testo in
   archive/text/, riga in archive/manifest.csv; un PDF già nel manifest non si riscarica;
3. dalle edizioni quindicinali, due tabelle in serie (tutte le edizioni lette, una riga per edizione e voce):
   - data/minori/servizi_presenti.csv: presenti nei servizi residenziali (CPA, IPM, comunità ministeriali e
     private) per sesso, alla data dell'edizione;
   - data/minori/ipm_sede.csv: ingressi e presenze negli IPM per sede (tabella "Ingressi e presenze negli
     Istituti penali per i minorenni ... per sede"), con controllo: somma delle sedi = riga Totale.
   Le tabelle dei flussi annuali restano solo come testo [DA FARE, se servono].

Vuoto della fonte: il DGMC non pubblica la capienza degli IPM (né nei report quindicinali né nei flussi annuali).

Uso: python scripts/fetch_dgmc_minori.py [--limite N] [--solo-tabelle]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from archive_sources import CAMPI as CAMPI_MANIFEST, MANIFEST, pdf_a_markdown
from common import ARCHIVE, DATA, ROOT, get, pubblica_in_release, release_gia_caricata, scrivi_testo, sha256, today
from fetch_uepe import testo_layout

ELENCO = "https://www.giustizia.it/giustizia/page/it/statistiche?selectedNode=0_6&page={n}"
OUT = DATA / "minori"
INVENTARIO = OUT / "inventario_dgmc_minori.csv"
# solo l'area penale (la pagina contiene anche adozioni, sottrazione internazionale, tutela civile...)
PENALE = re.compile(r"Servizi minorili|Istituti penali per i minorenni|Centri di prima accoglienza|"
                    r"Comunit[àa] per i minori|Uffici di servizio sociale per i minorenni|Centri diurni", re.I)
QUINDICINALE = re.compile(r"in carico ai Servizi minorili", re.I)
MESI = {m: i for i, m in enumerate(["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
                                    "settembre", "ottobre", "novembre", "dicembre"], 1)}


def numero(s: str) -> str:
    s = s.strip()
    return "0" if s == "-" else s.replace(".", "").replace(",", ".")


def data_titolo(t: str) -> str:
    m = re.search(r"(\d{1,2})\s*(" + "|".join(MESI) + r")\s+(\d{4})", t, re.I)
    if m:
        return f"{m.group(3)}-{MESI[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
    sem = re.search(r"(primo|secondo) semestre (\d{4})", t, re.I)
    if sem:
        return f"{sem.group(2)}-{'06-30' if sem.group(1).lower() == 'primo' else '12-31'}"
    anno = re.search(r"\b(?:anno\s+)?((?:19|20)\d{2})\b", t, re.I)
    return anno.group(1) if anno else ""


def tipo(t: str) -> str:
    """quindicinale: edizione con data (giorno mese anno); semestrale; annuale (flussi dell'anno)."""
    if QUINDICINALE.search(t) and re.search(r"\d{1,2}\s*(" + "|".join(MESI) + r")\s+\d{4}", t, re.I):
        return "quindicinale"
    return "semestrale" if re.search(r"semestre", t, re.I) else "annuale"


def inventario() -> list[dict]:
    voci, visti = [], set()
    for n in range(1, 40):
        soup = BeautifulSoup(get(ELENCO.format(n=n), pause=1.5).text, "lxml")
        nuove = [(" ".join(a.get_text().split()), urljoin(ELENCO, a["href"])) for a in soup.find_all("a", href=True)
                 if "contentId=SST" in a["href"]]
        nuove = [x for x in nuove if x[1] not in visti]
        if not nuove:
            break
        for titolo, url in nuove:
            visti.add(url)
            if PENALE.search(titolo):
                voci.append({"data": data_titolo(titolo), "titolo": titolo, "url": url,
                             "tipo": tipo(titolo)})
    return voci


def archivia(pdf: str, manifest: dict) -> None:
    if pdf in manifest:
        return
    contenuto = get(pdf, pause=1.5).content
    fid = "dgmc-minori-" + re.sub(r"[^a-z0-9]+", "-", Path(pdf).stem.lower()).strip("-")[:60]
    dest = ARCHIVE / "files" / fid / f"{today()}.pdf"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(contenuto)
    scrivi_testo(fid, pdf_a_markdown(contenuto, pdf))
    h = sha256(contenuto)
    riga = {"data": today(), "id": fid, "url": pdf, "sha256": h, "dimensione": len(contenuto),
            "file": str(dest.relative_to(ROOT)),
            "release_url": release_gia_caricata(h, MANIFEST) or pubblica_in_release(dest, f"{fid}_{dest.name}"),
            "wayback": "", "esito": "salvato (fetch_dgmc_minori)"}
    with MANIFEST.open("a", newline="", encoding="utf-8") as fm:
        csv.DictWriter(fm, fieldnames=CAMPI_MANIFEST).writerow(riga)
    manifest[pdf] = riga
    print("salvato", fid)


RIGA_NUM = re.compile(r"^\s*(\S.*?)\s{2,}((?:-|\d[\d.,]*)(?:\s+(?:-|\d[\d.,]*))*)\s*$")
SERVIZI = ["Centri di prima accoglienza", "Istituti penali per i minorenni", "Comunità ministeriali", "Comunità private",
           "Totale presenti alla data considerata"]


def tabelle(testo: str, data: str) -> tuple[list[dict], list[dict]]:
    righe = testo.splitlines()
    servizi, sedi = [], []
    # presenti nei servizi residenziali: prima occorrenza di ogni voce (maschi, femmine, totale)
    for voce in SERVIZI:
        for r in righe:
            m = RIGA_NUM.match(r)
            if m and " ".join(m.group(1).split()) == voce and len(m.group(2).split()) == 3:
                mm, f, t = (numero(x) for x in m.group(2).split())
                servizi.append({"data": data, "servizio": voce, "maschi": mm, "femmine": f, "totale": t})
                break
    # IPM per sede
    inizio = next((i for i, r in enumerate(righe) if re.search(r"Ingressi e presenze negli Istituti penali per i minorenni.*per\s+sede", r)), None)
    if inizio is not None:
        for r in righe[inizio + 1: inizio + 60]:
            m = RIGA_NUM.match(r)
            if not m:
                continue
            v = m.group(2).split()
            nome = " ".join(m.group(1).split())
            if len(v) != 5 or nome.startswith(("IPM", "(")):
                continue
            sedi.append({"data": data, "ipm": nome, "ingressi_stabili": numero(v[0]), "trasferimenti_da_altro_ipm": numero(v[1]),
                         "totale_ingressi": numero(v[2]), "presenza_media": numero(v[3]), "presenti": numero(v[4])})
            if nome == "Totale":
                break
    tot = next((s for s in sedi if s["ipm"] == "Totale"), None)
    if tot:
        somma = sum(int(s["presenti"]) for s in sedi if s["ipm"] != "Totale")
        ok = "somma = totale" if somma == int(tot["presenti"]) else f"somma {somma} ≠ totale {tot['presenti']} [VERIFICARE]"
        for s in sedi:
            s["controllo"] = ok
    return servizi, sedi


def scrivi(path: Path, cols: list[str], righe: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(righe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, help="al più N PDF nuovi da archiviare (prove)")
    ap.add_argument("--solo-tabelle", action="store_true", help="non riscarica l'inventario: rilegge le tabelle")
    a = ap.parse_args()
    manifest = {r["url"]: r for r in csv.DictReader(MANIFEST.open(encoding="utf-8"))} if MANIFEST.exists() else {}
    if a.solo_tabelle:
        voci = list(csv.DictReader(INVENTARIO.open(encoding="utf-8")))
        for v in voci:  # data e tipo si ricalcolano dal titolo (regole corrette dopo la raccolta)
            v["data"], v["tipo"] = data_titolo(v["titolo"]), tipo(v["titolo"])
        scrivi(INVENTARIO, ["data", "tipo", "titolo", "url", "pdf"], voci)
    else:
        noti = {r["url"]: r["pdf"] for r in csv.DictReader(INVENTARIO.open(encoding="utf-8")) if r["pdf"]} if INVENTARIO.exists() else {}
        voci, nuovi = inventario(), 0
        for v in voci:
            if v["url"] in noti:  # pagina già vista: il PDF è lo stesso, non si riapre la pagina
                v["pdf"] = noti[v["url"]]
                continue
            soup = BeautifulSoup(get(v["url"], pause=1.5).text, "lxml")
            v["pdf"] = next((urljoin(v["url"], x["href"]) for x in soup.find_all("a", href=True)
                             if x["href"].lower().endswith(".pdf")), "")
        for v in voci:
            if v["pdf"] and v["pdf"] not in manifest and (a.limite is None or nuovi < a.limite):
                archivia(v["pdf"], manifest)
                nuovi += 1
        scrivi(INVENTARIO, ["data", "tipo", "titolo", "url", "pdf"], voci)
        print(f"voci dell'area penale: {len(voci)}; con PDF: {sum(1 for v in voci if v['pdf'])}; PDF nuovi: {nuovi}")

    # incrementale: le edizioni già nelle tabelle non si rileggono (su Actions i PDF non sono nel checkout e
    # andrebbero riscaricati tutti ogni mese). --solo-tabelle le rilegge tutte.
    def leggi(path: Path) -> list[dict]:
        return list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() and not a.solo_tabelle else []
    servizi, sedi, problemi = leggi(OUT / "servizi_presenti.csv"), leggi(OUT / "ipm_sede.csv"), []
    fatte = {r["data"] for r in servizi} & {r["data"] for r in sedi}
    for v in sorted(voci, key=lambda v: v["data"]):
        if v["tipo"] != "quindicinale" or not v.get("pdf") or v["pdf"] not in manifest or v["data"] in fatte:
            continue
        fid = manifest[v["pdf"]]["id"]
        locale = ROOT / manifest[v["pdf"]]["file"]
        pdf = locale.read_bytes() if locale.exists() else get(v["pdf"], pause=1.5).content
        s, i = tabelle(testo_layout(pdf), v["data"])
        if len(s) != len(SERVIZI) or not i:
            problemi.append(f"{v['data']} ({fid}): servizi {len(s)}/{len(SERVIZI)}, sedi IPM {len(i)}")
        servizi += s
        sedi += i
    servizi.sort(key=lambda r: (r["data"], SERVIZI.index(r["servizio"]) if r["servizio"] in SERVIZI else 99))
    sedi.sort(key=lambda r: r["data"])  # stabile: l'ordine delle sedi della fonte resta
    scrivi(OUT / "servizi_presenti.csv", ["data", "servizio", "maschi", "femmine", "totale"], servizi)
    scrivi(OUT / "ipm_sede.csv", ["data", "ipm", "ingressi_stabili", "trasferimenti_da_altro_ipm", "totale_ingressi",
                                  "presenza_media", "presenti", "controllo"], sedi)
    print(f"servizi_presenti: {len(servizi)} righe; ipm_sede: {len(sedi)} righe; edizioni da verificare: {len(problemi)}")
    for p in problemi:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
