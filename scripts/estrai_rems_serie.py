"""Ambito C (REMS): serie degli ospiti presenti nelle REMS per regione, dalle relazioni del Garante nazionale
(tabelle di fonte SMOP), con controllo dei totali.

Edizioni con la tabella "Distribuzione regionale degli ospiti presenti nelle Rems per (genere e) classe d'età":
  Relazione 2021, volume "Mappe e dati" (Tabella 3.6, rilevazione al 15.4.2021)
  Relazione 2022, volume "Mappe e dati" (Tabella 3.4, al 31.12.2021)
  Relazione 2023, volume principale     (Tabella 3.4, al 31.12.2022)
  Relazione 2025 (Tabella 57, ospiti per REMS al 31.12.2025): da data/rems/rems_2025.csv, sommati per regione.
La Relazione 2024 non ha tabelle SMOP (solo testo): il 31.12.2023 e il 31.12.2024 mancano [DA CHIARIRE].

Per ogni riga: ospiti = somma delle 12 celle (6 fasce d'età × donne/uomini); totale_fonte = il totale di riga della
fonte (o donne + uomini). Se non coincidono si annota [VERIFICARE] e si tengono entrambi (incoerenza della fonte,
non corretta). Le somme delle colonne devono coincidere con la riga "Totale": se no, lo script si ferma.
"n.d." resta vuoto.
I volumi che mancavano in archivio (Mappe e dati 2021 e 2022, Relazione 2023) si archiviano come gli altri
documenti: release documenti-AAAA-MM, testo in archive/text/, riga in archive/manifest.csv.

Richiede pdftotext (poppler). Uso: python scripts/estrai_rems_serie.py
"""
from __future__ import annotations

import csv
import re
import subprocess
import sys
import tempfile
from collections import defaultdict

from archive_sources import CAMPI as CAMPI_MANIFEST, MANIFEST, pdf_a_markdown
from common import ARCHIVE, DATA, ROOT, get, pubblica_in_release, release_gia_caricata, scrivi_testo, sha256, today

BASE = "https://www.garantenazionaleprivatiliberta.it/gnpl/resources/cms/documents/"
EDIZIONI = [
    {"relazione": "2021", "volume": "Mappe e dati", "id": "garante-relazioni-pbz35157-mappe-dati",
     "pagina": "https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2021_it_1?contentId=PBZ35157",
     "pdf": BASE + "874a43098d25e5dd898d77412c7b5bb2.pdf", "tabella": "Tabella 3.6", "data": "2021-04-15"},
    {"relazione": "2022", "volume": "Mappe e dati", "id": "garante-relazioni-pbz35162-mappe-dati",
     "pagina": "https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2022?contentId=PBZ35162",
     "pdf": BASE + "c85b7b5ddff31461240f4dd55f288c08.pdf", "tabella": "Tabella 3.4", "data": "2021-12-31"},
    {"relazione": "2023", "volume": "Relazione", "id": "garante-relazioni-pbz35199",
     "pagina": "https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2023?contentId=PBZ35199",
     "pdf": BASE + "24447ddbb0b3093d479d7da93ebcda98.pdf", "tabella": "Tabella 3.4", "data": "2022-12-31"},
]
REGIONI = {"abruzzo": "Abruzzo", "basilicata": "Basilicata", "calabria": "Calabria", "campania": "Campania",
           "emilia romagna": "Emilia-Romagna", "emilia-romagna": "Emilia-Romagna", "friuli venezia giulia": "Friuli-Venezia Giulia",
           "friuli-venezia giulia": "Friuli-Venezia Giulia", "lazio": "Lazio", "liguria": "Liguria", "lombardia": "Lombardia",
           "marche": "Marche", "molise": "Molise", "piemonte": "Piemonte", "puglia": "Puglia", "sardegna": "Sardegna",
           "sicilia": "Sicilia", "toscana": "Toscana", "trentino alto-adige": "Trentino-Alto Adige",
           "trentino alto adige": "Trentino-Alto Adige", "trentino-alto adige": "Trentino-Alto Adige", "p.a. trento": "Trentino-Alto Adige",
           "p.a. bolzano": "Trentino-Alto Adige", "umbria": "Umbria", "valle d’aosta": "Valle d'Aosta", "veneto": "Veneto"}
CELLA = r"(?:\d+|-|n\.d\.?)"


def pdf_di(ed: dict, manifest: dict) -> bytes:
    """Il PDF dal manifest (copia locale) o scaricato e archiviato."""
    if ed["pdf"] in manifest:
        locale = ROOT / manifest[ed["pdf"]]["file"]
        if locale.exists():
            return locale.read_bytes()
        return get(ed["pdf"], pause=2).content
    contenuto = get(ed["pdf"], pause=2).content
    dest = ARCHIVE / "files" / ed["id"] / f"{today()}.pdf"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(contenuto)
    scrivi_testo(ed["id"], pdf_a_markdown(contenuto, ed["pdf"]))
    h = sha256(contenuto)
    riga = {"data": today(), "id": ed["id"], "url": ed["pdf"], "sha256": h, "dimensione": len(contenuto),
            "file": str(dest.relative_to(ROOT)),
            "release_url": release_gia_caricata(h, MANIFEST) or pubblica_in_release(dest, f"{ed['id']}_{dest.name}"),
            "wayback": "", "esito": f"salvato (estrai_rems_serie: Relazione {ed['relazione']}, {ed['volume']})"}
    with MANIFEST.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=CAMPI_MANIFEST).writerow(riga)
    manifest[ed["pdf"]] = riga
    print("archiviato", ed["id"])
    return contenuto


def testo_layout(pdf: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(pdf)
        f.flush()
        return subprocess.run(["pdftotext", "-layout", f.name, "-"], check=True, capture_output=True, text=True).stdout


def num(x: str) -> int | None:
    return None if x.startswith("n.d") else (0 if x == "-" else int(x))


def tabella(testo: str, titolo: str) -> tuple[list[dict], list[int]]:
    i = next(m.start() for m in re.finditer(re.escape(titolo) + r"\s*[-–]\s*Distribuzione regionale", testo))
    j = testo.index("Fonte", i)
    linee = [" ".join(r.split()) for r in testo[i:j].splitlines()]
    linee = [r for r in linee if r]
    solo_celle = re.compile(r"^((?:%s\s+){11,}%s)$" % (CELLA, CELLA))
    con_nome = re.compile(r"^(Totale|[A-Za-zÀ-ÿ’' .-]+?)\s+((?:%s\s+){11,}%s)$" % (CELLA, CELLA))
    righe, totale = [], None
    for k, r in enumerate(linee):
        m = con_nome.match(r)
        if m:
            nome, celle = m.group(1).strip(), m.group(2).split()
        elif solo_celle.match(r):
            # nome spezzato attorno ai numeri: "Friuli Venezia" / numeri / "Giulia"
            prima = linee[k - 1] if k and not re.search(r"\d", linee[k - 1]) else ""
            dopo = linee[k + 1] if k + 1 < len(linee) and not re.search(r"\d", linee[k + 1]) else ""
            nome, celle = f"{prima} {dopo}".strip(), r.split()
        else:
            continue
        valori = [num(x) for x in celle]
        if nome == "Totale":
            totale = valori
        else:
            righe.append({"nome_fonte": nome, "valori": valori})
    return righe, totale


def main() -> int:
    manifest = {r["url"]: r for r in csv.DictReader(MANIFEST.open(encoding="utf-8"))} if MANIFEST.exists() else {}
    out = []
    for ed in EDIZIONI:
        testo = testo_layout(pdf_di(ed, manifest))
        righe, totale = tabella(testo, ed["tabella"])
        if totale is None:
            sys.exit(f"Relazione {ed['relazione']}: riga Totale non trovata")
        somme = [0] * 12
        for r in righe:
            v = r["valori"]
            reg = REGIONI.get(re.sub(r"-\s+", "-", r["nome_fonte"]).lower())
            if not reg:
                sys.exit(f"Relazione {ed['relazione']}: regione non riconosciuta {r['nome_fonte']!r}")
            if None in v[:12]:
                out.append({"relazione": ed["relazione"], "tabella": ed["tabella"], "data_rilevazione": ed["data"],
                            "regione": reg, "ospiti": "", "donne": "", "uomini": "", "controllo": "n.d. nella fonte"})
                continue
            ospiti, donne, uomini = sum(v[:12]), sum(v[0:12:2]), sum(v[1:12:2])
            # totale di riga della fonte: 13 colonne (2021: fasce + totale), 14 (fasce + donne + uomini),
            # 15 (2022: fasce + totale + donne + uomini; 2023: fasce + donne + uomini + totale)
            if len(v) == 13:
                ok, tot_fonte = v[12] == ospiti, v[12]
            elif len(v) == 14:
                ok, tot_fonte = (v[12], v[13]) == (donne, uomini), v[12] + v[13]
            elif len(v) == 15 and (v[13], v[14]) == (donne, uomini) or (len(v) == 15 and v[12] == v[13] + v[14]):
                ok, tot_fonte = v[12] == ospiti and (v[13], v[14]) == (donne, uomini), v[12]
            elif len(v) == 15:
                ok, tot_fonte = (v[12], v[13]) == (donne, uomini) and v[14] == ospiti, v[14]
            else:
                ok, tot_fonte = False, ""
            controllo = "riga = totale di riga" if ok else \
                f"celle {ospiti} ({donne}+{uomini}) ≠ totale di riga della fonte {v[12:]} [VERIFICARE]: incoerenza della fonte, non corretta"
            for k in range(12):
                somme[k] += v[k] or 0
            out.append({"relazione": ed["relazione"], "tabella": ed["tabella"], "data_rilevazione": ed["data"], "regione": reg,
                        "ospiti": ospiti, "donne": donne, "uomini": uomini, "totale_fonte": tot_fonte, "controllo": controllo})
        if somme != [t or 0 for t in totale[:12]]:
            sys.exit(f"Relazione {ed['relazione']}: somme {somme} diverse dalla riga Totale {totale}")
        tot = sum(v for v in totale[:12] if v)
        print(f"Relazione {ed['relazione']} ({ed['data']}): {len(righe)} regioni, {tot} ospiti, totali verificati")
        out.append({"relazione": ed["relazione"], "tabella": ed["tabella"], "data_rilevazione": ed["data"], "regione": "Totale",
                    "ospiti": tot, "donne": sum(v for v in totale[0:12:2] if v), "uomini": sum(v for v in totale[1:12:2] if v),
                    "controllo": "somma delle regioni = riga Totale"})

    # 2025: dalla Tabella 57 (per REMS), già estratta con totali verificati
    p = DATA / "rems" / "rems_2025.csv"
    if p.exists():
        per_reg = defaultdict(int)
        rr = list(csv.DictReader(p.open(encoding="utf-8")))
        col = next(c for c in rr[0] if c.startswith("ospiti"))
        for r in rr:
            per_reg[REGIONI.get(r["regione"].lower(), r["regione"])] += int(r[col])
        for reg, n in sorted(per_reg.items()):
            out.append({"relazione": "2025", "tabella": "Tabella 57", "data_rilevazione": "2025-12-31", "regione": reg,
                        "ospiti": n, "donne": "", "uomini": "", "controllo": "somma delle REMS della regione (rems_2025.csv)"})
        out.append({"relazione": "2025", "tabella": "Tabella 57", "data_rilevazione": "2025-12-31", "regione": "Totale",
                    "ospiti": sum(per_reg.values()), "donne": "", "uomini": "", "controllo": "totale verificato in rems_2025.csv"})
        print(f"Relazione 2025 (2025-12-31): {len(per_reg)} regioni, {sum(per_reg.values())} ospiti")

    with (DATA / "rems" / "ospiti_regione.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["relazione", "tabella", "data_rilevazione", "regione", "ospiti", "donne", "uomini", "totale_fonte", "controllo"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"data/rems/ospiti_regione.csv: {len(out)} righe")
    return 0


if __name__ == "__main__":
    sys.exit(main())
