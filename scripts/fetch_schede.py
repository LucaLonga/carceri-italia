"""Scarica le schede trasparenza dei 190 istituti penitenziari (DAP).

1. legge la pagina con la mappa: per ogni istituto codice DAP, codice MII, nome, tipo, coordinate, indirizzo;
2. per ogni istituto apre la scheda all'indirizzo diretto (GET dettaglio_scheda_istituto_penitenziario?s=<mii>;
   POST come ripiego se manca il MII) e legge tutte le sezioni "campoComplesso": tabelle, sottocampi
   (nome: valore) e campi semplici ("dati aggiornati al ...");
3. salva:
   - data/raw/schede-trasparenza/latest.csv          campi numerici principali (una riga per istituto)
   - data/raw/schede-trasparenza/AAAA-MM-GG_schede.csv  copia datata, solo se i numeri sono cambiati
   - data/raw/schede-trasparenza/json/AAAA-MM-GG.json.gz tutto il contenuto di tutte le schede: fuori da git, nella
     release mensile documenti-AAAA-MM se il contenuto è cambiato (json/indice.csv in git)
   - data/raw/schede-trasparenza/struttura/AAAA-MM-GG.json.gz modello comune di sezioni e campi e differenze di
     ogni scheda (struttura_schede.py), solo se la struttura è cambiata
   - data/reference/istituti_dap.csv                 anagrafica ufficiale (codice, MII, indirizzo della scheda, coordinate)

La cronologia dei commit di latest.csv è la serie storica.
Controlli (dal 3.12.2026): secondo tentativo sulle schede non lette; latest.csv non si sovrascrive se mancano
istituti o se un campo chiave (posti, posti non disponibili, presenti, data di aggiornamento) è vuoto in più del 10%
delle schede; a ogni raccolta una riga in data/raw/schede-trasparenza/osservazioni.csv (schede lette, date di
aggiornamento minima e massima, impronta dei numeri) per documentare i blocchi delle schede.

Uso:  python scripts/fetch_schede.py [--limite N]
"""
from __future__ import annotations

import argparse
import csv
import html as htmllib
import json
import re
import sys
import time
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from common import DATA, get, pubblica_in_release, scrivi_gz, sha256, to_int, today
from struttura_schede import compatta, espandi, file_struttura, leggi, uguali

MAPPA = "https://www.giustizia.it/giustizia/page/it/istituti_penitenziari"
SCHEDA = "https://www.giustizia.it/giustizia/page/it/dettaglio_scheda_istituto_penitenziario"
OUT = DATA / "raw" / "schede-trasparenza"

CAMPI = {
    "posti_reg": "Capienza e presenze|posti regolamentari",
    "posti_non_disp": "Capienza e presenze|posti non disponibili",
    "presenti": "Capienza e presenze|totale detenuti",
    "stanze": "Stanze di detenzione|numero complessivo",
    "stanze_non_disp": "Stanze di detenzione|numero non disponibili",
    "st_doccia": "Stanze di detenzione|doccia",
    "st_bidet": "Stanze di detenzione|bidet",
    "st_handicap": "Stanze di detenzione|portatori di handicap",
    "st_wc_porta": "Stanze di detenzione|servizi igienici con porta",
    "st_luce": "Stanze di detenzione|accensione luce autonoma",
    "st_prese": "Stanze di detenzione|prese elettriche",
    "pp_eff": "Personale|polizia penitenziaria - effettivi",
    "pp_prev": "Personale|polizia penitenziaria - previsti",
    "edu_eff": "Personale|educatori - effettivi",
    "edu_prev": "Personale|educatori - previsti",
    "amm_eff": "Personale|amministrativi - effettivi",
    "amm_prev": "Personale|amministrativi - previsti",
}
ANAG = ["code", "mii", "url_scheda", "titolo", "nome", "tipo", "lat", "lon", "indirizzo", "regione", "provveditorato"]


def url_scheda(mii: str) -> str:
    return f"{SCHEDA}?s={mii}" if mii else ""


def _js_str(block: str, key: str) -> str:
    m = re.search(r"marker\." + key + r""" = ("(?:[^"\\]|\\.)*"|'[^']*'|[-\d.]+)""", block)
    if not m:
        return ""
    v = m.group(1)
    if v.startswith('"'):
        v = json.loads(v)
    elif v.startswith("'"):
        v = v[1:-1]
    return htmllib.unescape(v).strip()


def leggi_mappa() -> list[dict]:
    page = get(MAPPA).text
    script = next((s for s in re.findall(r"<script[^>]*>(.*?)</script>", page, re.S) if "markerByRegioni" in s), None)
    if script is None:
        raise RuntimeError("script della mappa non trovato: la pagina è cambiata")
    out = []
    for b in script.split("marker = {};")[1:]:
        reg = re.search(r'marker\.regione = \{code: "([^"]*)", desc: "([^"]*)"', b)
        prov = re.search(r'marker\.provv = \{id: \d+, name: "([^"]*)"', b)
        out.append({
            "code": _js_str(b, "codiceIstituto"),
            "mii": _js_str(b, "mii"),
            "url_scheda": url_scheda(_js_str(b, "mii")),
            "titolo": _js_str(b, "title"),
            "nome": _js_str(b, "nome"),
            "tipo": re.sub(r"\s*-\s*$", "", _js_str(b, "tipo")),
            "lat": _js_str(b, "lat"),
            "lon": _js_str(b, "lon"),
            "indirizzo": _js_str(b, "indirizzo"),
            "regione": htmllib.unescape(reg.group(2)) if reg else "",
            "provveditorato": htmllib.unescape(prov.group(1)) if prov else "",
        })
    if len(out) < 150:
        raise RuntimeError(f"trovati solo {len(out)} istituti: la pagina è cambiata?")
    return out


def _txt(el) -> str:
    return " ".join(el.get_text().split())


def leggi_scheda(ist: dict) -> tuple[dict, list[dict]]:
    """Contenuto della scheda e la sua struttura (gruppi, sezioni, campi, nell'ordine della pagina)."""
    if ist.get("mii"):
        r = get(ist["url_scheda"], pause=0.7)
    else:
        r = get(SCHEDA, method="POST", data={
            "codiceIstituto": ist["code"], "imgUrl": "", "titolo": ist["titolo"],
            "nome": ist["nome"], "tipo": ist["tipo"]}, pause=0.7)
    return scheda_da_html(r.text, ist["code"])


def scheda_da_html(html: str, code: str) -> tuple[dict, list[dict]]:
    """Legge una scheda già scaricata (anche una copia Wayback): contenuto e struttura."""
    soup = BeautifulSoup(html, "lxml")
    tabelle, sottocampi, semplici, struttura = {}, [], {}, []
    gruppo = ""
    # gruppi (h1 di sezione), sezioni (campoComplesso) e campi semplici, nell'ordine della pagina
    for el in soup.select("h1.custom-col-11, .campoComplesso, .listaContenutiComplessi > h2"):
        if el.name == "h1":
            gruppo = _txt(el)
            continue
        if el.name == "h2":  # campo semplice: "dati aggiornati al" + valore
            val = el.find_next_sibling(class_="valoreCampoSemplice")
            nome = _txt(el)
            semplici[f"{gruppo}|{nome}"] = _txt(val) if val else ""
            struttura.append({"gruppo": gruppo, "sezione": nome, "tipo": "semplice", "campi": []})
            continue
        h2 = el.find("h2")
        if not h2:
            continue
        titolo = _txt(h2)
        tb = el.find("table")
        if tb:
            th = [_txt(x) for x in tb.select("thead th")]
            rows = [[_txt(td) for td in tr.find_all("td")] for tr in tb.select("tbody tr")]
            tabelle[titolo] = [dict(zip(th, row)) for row in rows if row]
            struttura.append({"gruppo": gruppo, "sezione": titolo, "tipo": "tabella", "campi": th})
        else:
            campi = [(_txt(s.select_one(".nomeSottocampo")), _txt(s.select_one(".valoreSottocampo")))
                     for s in el.select(".sottocampo") if s.select_one(".nomeSottocampo")]
            sottocampi.append({"sezione": titolo, "campi": campi})
            struttura.append({"gruppo": gruppo, "sezione": titolo, "tipo": "campi", "campi": [c[0] for c in campi]})
    testo = " ".join(soup.get_text(" ").split())
    m1 = re.search(r"Capienza e presenze.*?dati aggiornati al (\d\d/\d\d/\d{4})", testo)
    m2 = re.search(r"data di aggiornamento spazi detentivi (\d\d/\d\d/\d{4})", testo)
    scheda = {"code": code, "tabelle": tabelle, "sottocampi": sottocampi, "semplici": semplici,
              "agg_capienza": m1.group(1) if m1 else "", "agg_spazi": m2.group(1) if m2 else ""}
    return scheda, struttura


def riga_numerica(ist: dict, sch: dict) -> dict:
    out = {k: ist[k] for k in ["code", "titolo", "nome", "tipo", "lat", "lon"]}
    for col, chiave in CAMPI.items():
        sezione, campo = chiave.split("|")
        righe = sch["tabelle"].get(sezione) or [{}]
        out[col] = to_int(righe[0].get(campo, ""))
    out["agg_capienza"] = sch["agg_capienza"]
    out["agg_spazi"] = sch["agg_spazi"]
    return out


CAMPI_CHIAVE = ["posti_reg", "posti_non_disp", "presenti", "agg_capienza"]


def osserva(istituti: list[dict], righe: list[dict]) -> None:
    """Una riga per raccolta in osservazioni.csv: quante schede, date di aggiornamento minima e massima, impronta
    dei numeri. Serve a documentare da soli i blocchi delle schede (stessa impronta e stessa data per giorni)."""
    def iso(d: str) -> str:
        p = (d or "").split("/")
        return f"{p[2]}-{p[1]}-{p[0]}" if len(p) == 3 else ""
    date = sorted({iso(r.get("agg_capienza", "")) for r in righe} - {""})
    numeri = sorted(";".join(str(r.get(k, "")) for k in ["code", *CAMPI]) for r in righe)
    riga = {"data": today(), "ora_utc": datetime.now(timezone.utc).strftime("%H:%M"), "istituti_attesi": len(istituti),
            "schede_lette": len(righe), "agg_capienza_min": date[0] if date else "", "agg_capienza_max": date[-1] if date else "",
            "date_distinte": len(date), "impronta_numeri": sha256("\n".join(numeri).encode("utf-8"))[:16]}
    p = OUT / "osservazioni.csv"
    nuovo = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(riga), lineterminator="\n")
        if nuovo:
            w.writeheader()
        w.writerow(riga)
    print(f"osservazione: {riga['schede_lette']} schede, dati aggiornati dal {riga['agg_capienza_min']} al "
          f"{riga['agg_capienza_max']}, impronta {riga['impronta_numeri']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0, help="solo i primi N istituti (prove)")
    a = ap.parse_args()
    (OUT / "json").mkdir(parents=True, exist_ok=True)

    istituti = leggi_mappa()
    if a.limite:
        istituti = istituti[: a.limite]
    schede, righe, errori, strutture = [], [], [], {}
    falliti = []
    for ist in istituti:
        try:
            s, strutture[ist["code"]] = leggi_scheda(ist)
            schede.append(s)
            righe.append(riga_numerica(ist, s))
        except Exception as e:  # noqa: BLE001
            falliti.append((ist, e))
    # secondo tentativo sugli istituti falliti, dopo una pausa (errori di rete o del sito, spesso passeggeri)
    if falliti:
        print(f"primo giro: {len(falliti)} schede non lette; secondo tentativo tra 30 secondi")
        time.sleep(30)
        for ist, e1 in falliti:
            try:
                s, strutture[ist["code"]] = leggi_scheda(ist)
                schede.append(s)
                righe.append(riga_numerica(ist, s))
            except Exception as e:  # noqa: BLE001
                errori.append(f"{ist['code']}: {e} (primo tentativo: {e1})")
    print(f"schede lette: {len(righe)}/{len(istituti)}; errori: {len(errori)}")
    for e in errori:
        print("  ", e)
    if not a.limite:  # le prove non lasciano righe
        osserva(istituti, righe)
    if len(righe) < 0.95 * len(istituti):
        print("ERRORE: troppe schede non lette", file=sys.stderr)
        return 1
    if a.limite:  # prova: si legge e si stampa, non si scrive niente
        for ist, s in zip(istituti, schede):
            print(f"  {ist['code']} {ist['mii']} {ist['titolo']}: {len(strutture[ist['code']])} sezioni, "
                  f"{len(s['tabelle'])} tabelle, posti non disp. {riga_numerica(ist, s)['posti_non_disp']}")
        return 0

    cols = ["code", "titolo", "nome", "tipo", "lat", "lon", *CAMPI.keys(), "agg_capienza", "agg_spazi"]
    righe.sort(key=lambda r: r["code"])

    def scrivi(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter=";")
            w.writeheader()
            w.writerows(righe)

    latest = OUT / "latest.csv"
    # latest.csv non si sovrascrive se mancano istituti o se un campo chiave è vuoto in più del 10% delle schede:
    # la lettura incompleta va in scartate/ e lo script esce con errore (il workflow lo segnala)
    vuoti = {k: sum(1 for r in righe if r.get(k) in (None, "")) for k in CAMPI_CHIAVE}
    problemi = ([f"mancano {len(istituti) - len(righe)} istituti"] if len(righe) < len(istituti) else []) + \
        [f"{k} vuoto in {n} schede su {len(righe)}" for k, n in vuoti.items() if n > 0.10 * len(righe)]
    scartata = bool(problemi)
    if scartata:
        (OUT / "scartate").mkdir(exist_ok=True)
        scrivi(OUT / "scartate" / f"{today()}_schede.csv")
        print("ERRORE: latest.csv non sovrascritto (" + "; ".join(problemi) + "): copia in scartate/", file=sys.stderr)
    else:
        prima = latest.read_text(encoding="utf-8") if latest.exists() else ""
        scrivi(latest)
        # una copia datata solo se cambiano i numeri (le date di aggiornamento cambiano ogni giorno)
        def senza_date(t):
            return "\n".join(";".join(r.split(";")[:-2]) for r in t.splitlines())
        if senza_date(prima) != senza_date(latest.read_text(encoding="utf-8")):
            scrivi(OUT / f"{today()}_schede.csv")
            print("numeri cambiati: salvata copia datata")
        else:
            print("nessun cambiamento nei numeri")

    # contenuto completo e struttura: una copia datata solo se cambiano rispetto all'ultima salvata
    # (non si confrontano i campi "aggiornato al", che cambiano ogni giorno)
    def senza_agg(schede_):
        return [{k: v for k, v in s.items() if k not in ("agg_capienza", "agg_spazi", "semplici")} for s in schede_]

    # Il json completo resta fuori da git (json/ è in .gitignore): si scrive sempre in locale (lo legge
    # estrai_attivita.py) e, se il contenuto è cambiato, va nella release mensile documenti-AAAA-MM.
    # In git resta json/indice.csv: data, impronta del contenuto, sha256 e dimensione del file, release_url.
    (OUT / "json").mkdir(exist_ok=True)
    dest = OUT / "json" / f"{today()}.json.gz"
    scrivi_gz(dest, json.dumps({"scaricato": today(), "istituti": istituti, "schede": schede}, ensure_ascii=False))
    impronta = sha256(json.dumps(senza_agg(schede), ensure_ascii=False, sort_keys=True).encode("utf-8"))
    indice = OUT / "json" / "indice.csv"
    righe_ind = list(csv.DictReader(indice.open(encoding="utf-8"))) if indice.exists() else []
    if not righe_ind or righe_ind[-1]["impronta_contenuto"] != impronta:
        dati = dest.read_bytes()
        riga = {"data": today(), "impronta_contenuto": impronta, "sha256": sha256(dati), "dimensione": len(dati),
                "release_url": pubblica_in_release(dest, f"schede-trasparenza_{dest.name}")}
        with indice.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(riga))
            if not righe_ind:
                w.writeheader()
            w.writerow(riga)
        # la verifica (sha256 dell'allegato) e l'eventuale recupero li fa recupera_release.py, passo successivo
        print("contenuto delle schede cambiato: json caricato nella release,", riga["release_url"])
    else:
        print("contenuto delle schede invariato: json solo in locale")
    # struttura: modello comune + differenze di ogni scheda (struttura_schede.py), compressa; un file nuovo
    # solo se le voci di qualche scheda sono cambiate rispetto all'ultima copia salvata
    (OUT / "struttura").mkdir(exist_ok=True)
    salvate = file_struttura(OUT / "struttura")
    if not salvate or not uguali(espandi(leggi(salvate[-1])), strutture):
        compatto = compatta(dict(sorted(strutture.items())), today())
        scrivi_gz(OUT / "struttura" / f"{today()}.json.gz", json.dumps(compatto, ensure_ascii=False, separators=(",", ":")))
        print("struttura delle schede cambiata: salvata copia datata")
    else:
        print("struttura delle schede invariata")

    ref = DATA / "reference" / "istituti_dap.csv"
    ref.parent.mkdir(parents=True, exist_ok=True)
    with open(ref, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ANAG)
        w.writeheader()
        w.writerows(sorted(istituti, key=lambda r: r["code"]))
    return 1 if scartata else 0


if __name__ == "__main__":
    sys.exit(main())
