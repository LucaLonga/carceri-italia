"""Terza copia sul Mac dei JSON completi delle schede, allegati della release (circa 25 MB l'anno).

Legge data/raw/schede-trasparenza/json/indice.csv e scarica senza autenticazione gli allegati che mancano
nella cartella di destinazione, verificando la sha256; un file con la sha256 sbagliata si scarta.
Lo lancia scripts/launchd/archivebox_servizio.sh prima di ArchiveBox. Esce con 1 se qualcosa non è riuscito.

Uso: python3 copia_release_schede.py <indice.csv> <cartella>
"""
import csv
import hashlib
import pathlib
import sys
import urllib.request


def main() -> int:
    indice, cartella = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    cartella.mkdir(parents=True, exist_ok=True)
    nuovi, errori = 0, 0
    righe = list(csv.DictReader(indice.open(encoding="utf-8"))) if indice.exists() else []
    for r in righe:
        url = r["release_url"]
        if not url.startswith("https://"):
            print(f"senza allegato nella release: {r['data']}")
            errori += 1
            continue
        dest = cartella / url.rsplit("/", 1)[-1]
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == r["sha256"]:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "carceri-italia/0.1 (+https://lucalonga.com)"})
            dati = urllib.request.urlopen(req, timeout=120).read()
        except Exception as e:  # noqa: BLE001
            print(f"non scaricato {url}: {e}")
            errori += 1
            continue
        if hashlib.sha256(dati).hexdigest() != r["sha256"]:
            print(f"sha256 diversa, scartato: {url}")
            errori += 1
            continue
        dest.write_bytes(dati)
        nuovi += 1
    print(f"JSON delle schede: {nuovi} nuovi, {len(righe)} nell'indice, {errori} errori, in {cartella}")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
