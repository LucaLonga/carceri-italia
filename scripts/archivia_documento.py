"""Archivia un documento ufficiale a mano: copia integrale nella release documenti-AAAA-MM (fuori da git), testo in
archive/text/<id>.md, riga in archive/manifest.csv e, se richiesto, riga nella rassegna pubblica
(data/rassegna/documenti.csv) con ambito calcolato dal testo e temi/affermazioni [DA COMPILARE: Luca].

Il documento (PDF o pagina HTML) si legge da un file locale (--file) o si scarica (--url). --url-fonte è l'indirizzo pubblico del
documento o, se non è noto, della pagina che lo pubblica (scritto nel manifest e nella rassegna).

Uso: python scripts/archivia_documento.py --id cpt-inf-2026-43 --file ../_materiali/x.pdf --url-fonte URL \\
        --titolo "..." --ente "Consiglio d'Europa, CPT" --tipo rapporto --data 2026-11-04 [--rassegna] [--nota "..."]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from ambito import etichetta_documento
from archive_sources import CAMPI as CAMPI_MANIFEST, MANIFEST, html_a_markdown, pdf_a_markdown
from common import ARCHIVE, DATA, ROOT, get, pubblica_in_release, release_gia_caricata, scrivi_testo, sha256, today
from istituti_nel_testo import codici_dap

RASSEGNA = DATA / "rassegna" / "documenti.csv"
DA_COMPILARE = "[DA COMPILARE: Luca]"


def prossimo_id() -> str:
    ids = [r["id"] for r in csv.DictReader(RASSEGNA.open(encoding="utf-8"))]
    n = max(int(i.split("-")[1]) for i in ids if i.startswith("doc-"))
    return f"doc-{n + 1:04d}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--file")
    ap.add_argument("--url")
    ap.add_argument("--url-fonte", required=True)
    ap.add_argument("--titolo", required=True)
    ap.add_argument("--ente", required=True)
    ap.add_argument("--tipo", required=True)
    ap.add_argument("--data", default="")
    ap.add_argument("--rassegna", action="store_true")
    ap.add_argument("--nota", default="")
    a = ap.parse_args()
    contenuto = Path(a.file).read_bytes() if a.file else get(a.url, pause=1.5).content
    h = sha256(contenuto)
    manifest = list(csv.DictReader(MANIFEST.open(encoding="utf-8")))
    if any(r["sha256"] == h for r in manifest):
        print("già in archivio (stessa sha256):", next(r["id"] for r in manifest if r["sha256"] == h))
        return 0
    pdf = contenuto[:5] == b"%PDF-"  # altrimenti è una pagina HTML (es. circolari pubblicate come pagina)
    dest = ARCHIVE / "files" / a.id / f"{today()}.{'pdf' if pdf else 'html'}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(contenuto)
    md = (pdf_a_markdown(contenuto, a.url_fonte) if pdf
          else html_a_markdown(contenuto.decode("utf-8", errors="replace"), a.url_fonte))
    scrivi_testo(a.id, md)
    release = release_gia_caricata(h, MANIFEST) or pubblica_in_release(dest, f"{a.id}_{dest.name}")
    with MANIFEST.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=CAMPI_MANIFEST).writerow({
            "data": today(), "id": a.id, "url": a.url_fonte, "sha256": h, "dimensione": len(contenuto),
            "file": str(dest.relative_to(ROOT)), "release_url": release, "wayback": "",
            "esito": "salvato a mano (archivia_documento)" + (f"; {a.nota}" if a.nota else "")})
    print(f"{a.id}: {len(contenuto)} byte, release {release}")
    if a.rassegna:
        with RASSEGNA.open(encoding="utf-8") as f:
            cols = next(csv.reader(f))
        crlf = b"\r\n" in RASSEGNA.read_bytes()[:3000]
        rid = prossimo_id()
        with RASSEGNA.open("a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n" if crlf else "\n").writerow({
                "id": rid, "data": a.data, "ente_o_testata": a.ente, "tipo": a.tipo, "ambito": etichetta_documento(md),
                "titolo": a.titolo, "url": a.url_fonte, "wayback": "", "archivebox": "", "file_privato": "",
                "codici_dap": ";".join(codici_dap(md)[0]), "temi": DA_COMPILARE, "affermazioni": DA_COMPILARE,
                "verifica_dati": DA_COMPILARE, "stato_giudiziario": "",
                "nota": f"archiviato a mano il {today()} ({a.id})" + (f"; {a.nota}" if a.nota else "")})
        print("rassegna:", rid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
