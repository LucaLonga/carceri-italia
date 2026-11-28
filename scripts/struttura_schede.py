"""Struttura delle schede trasparenza in forma compatta: un modello comune e, per ogni scheda, le differenze.

File: data/raw/schede-trasparenza/struttura/AAAA-MM-GG.json.gz
  {"scaricato": ..., "formato": 2,
   "modello": [{"gruppo", "sezione", "tipo", "campi", "schede": quante schede la hanno}, ...],
   "tipica": [indici del modello: la sequenza di sezioni più frequente],
   "codici": [tutti i codici DAP],
   "differenze": {codice: {"assenti": [indici], "in_piu": [indici]}}   solo per le schede diverse dalla tipica}
Una voce del modello è (gruppo, sezione, tipo, campi): due sezioni con lo stesso titolo ma campi diversi sono
due voci. Le ripetizioni (tre "Vice direttore") contano: "in_piu" può ripetere un indice. L'ordine delle
sezioni di una scheda ricostruita è quello della tipica, con le voci in più in coda: per i confronti conta
quali voci ci sono, non l'ordine.

Legge anche il formato di prima (AAAA-MM-GG.json, una lista completa per scheda).
"""
from __future__ import annotations

import gzip
import json
from collections import Counter
from pathlib import Path


def _chiave(s: dict) -> str:
    return json.dumps([s["gruppo"], s["sezione"], s["tipo"], s["campi"]], ensure_ascii=False)


def compatta(strutture: dict[str, list[dict]], scaricato: str) -> dict:
    voci: dict[str, int] = {}
    modello: list[dict] = []
    for sezioni in strutture.values():
        for s in sezioni:
            k = _chiave(s)
            if k not in voci:
                voci[k] = len(modello)
                modello.append({"gruppo": s["gruppo"], "sezione": s["sezione"], "tipo": s["tipo"], "campi": s["campi"], "schede": 0})
    sequenze = {c: [voci[_chiave(s)] for s in sezioni] for c, sezioni in strutture.items()}
    for seq in sequenze.values():
        for i in set(seq):
            modello[i]["schede"] += 1
    tipica = list(Counter(tuple(s) for s in sequenze.values()).most_common(1)[0][0]) if sequenze else []
    differenze = {}
    for c, seq in sorted(sequenze.items()):
        if seq == tipica:
            continue
        ha, base = Counter(seq), Counter(tipica)
        differenze[c] = {"assenti": sorted((base - ha).elements()), "in_piu": sorted((ha - base).elements())}
    return {"scaricato": scaricato, "formato": 2, "modello": modello, "tipica": tipica,
            "codici": sorted(strutture), "differenze": differenze}


def espandi(d: dict) -> dict[str, list[dict]]:
    """Dal formato compatto alle sezioni di ogni scheda (gruppo, sezione, tipo, campi)."""
    if d.get("formato") != 2:
        return d["schede"]
    voce = [{k: m[k] for k in ("gruppo", "sezione", "tipo", "campi")} for m in d["modello"]]
    out = {}
    for c in d["codici"]:
        diff = d["differenze"].get(c, {"assenti": [], "in_piu": []})
        togliere = Counter(diff["assenti"])
        seq = []
        for i in d["tipica"]:
            if togliere[i]:
                togliere[i] -= 1
            else:
                seq.append(i)
        out[c] = [voce[i] for i in seq + diff["in_piu"]]
    return out


def leggi(p: Path) -> dict:
    testo = gzip.decompress(p.read_bytes()).decode("utf-8") if p.suffix == ".gz" else p.read_text(encoding="utf-8")
    return json.loads(testo)


def file_struttura(cartella: Path) -> list[Path]:
    """Copie salvate, vecchio e nuovo formato, in ordine di data."""
    return sorted(list(cartella.glob("*.json")) + list(cartella.glob("*.json.gz")), key=lambda p: p.name.split(".")[0])


def uguali(a: dict[str, list[dict]], b: dict[str, list[dict]]) -> bool:
    """Stesse voci per ogni scheda (l'ordine non conta)."""
    return a.keys() == b.keys() and all(Counter(map(_chiave, a[c])) == Counter(map(_chiave, b[c])) for c in a)
