"""Ambiti del progetto e loro riconoscimento in un testo.

  A  carceri per adulti (istituti penitenziari, DAP)
  B  fuori dal carcere: misure alternative, detenzione domiciliare, pene sostitutive (UEPE, DGMC adulti)
  C  REMS e misure di sicurezza detentive (SMOP)
  D  minori (istituti penali per i minorenni, servizi della giustizia minorile)
  E  persone migranti trattenute (CPR, hotspot, locali idonei, Gjadër)

Perimetro e ciclo (§3 bis del piano): B entra nell'inchiesta principale (domanda 15), C come passaggio;
D ed E per ora solo archivio, serie e sorveglianza (episodi del ciclo dopo la primavera 2027).

ambiti(testo) conta le parole chiave di ogni ambito e restituisce gli ambiti sopra soglia, in ordine A-E. A usa le
parole chiave di istituti_nel_testo.py (le stesse della pertinenza sul carcere). Le liste B-E sono strette di
proposito ("IPM", non "minori"; "CPR", non "migranti"): servono a etichettare, non a cercare.
Uso da riga di comando: python scripts/ambito.py "testo"
"""
from __future__ import annotations

import re
import sys

from istituti_nel_testo import punteggio

AMBITI = {
    "A": "carceri per adulti",
    "B": "fuori dal carcere",
    "C": "REMS",
    "D": "minori",
    "E": "migranti",
}

_PAROLE = {
    "B": [r"misure alternative", r"esecuzione penale esterna", r"\bU\.?L?\.?E\.?P\.?E\.?\b", r"\bUEPE\b",
          r"affidamento in prova", r"detenzione domiciliare", r"messa alla prova", r"semilibert[àa]",
          r"lavoro di pubblica utilit[àa]", r"sanzioni (?:di comunit[àa]|sostitutive)", r"pene sostitutive"],
    "C": [r"\bREMS\b", r"residenz[ae] per l'esecuzione delle misure di sicurezza", r"misure? di sicurezza detentiv[ae]",
          r"\bSMOP\b", r"ospedal[ei] psichiatric[oi] giudiziari[oi]", r"\bOPG\b"],
    "D": [r"\bIPM\b", r"istitut[oi] penal[ei] (?:per i )?minor(?:enni|ili)", r"carcer[ei] minoril[ei]",
          r"giustizia minorile", r"servizi minorili", r"minorenni", r"giovani adulti", r"centri? di prima accoglienza"],
    "E": [r"\bCPR\b", r"centr[oi] di permanenza per il rimpatrio", r"\bGjad[eë]r\b", r"\bhotspot\b",
          r"trattenimento", r"trattenut[ie]", r"procedura di frontiera", r"locali idonei", r"richiedenti asilo",
          r"persone migranti"],
}
_RE = {k: [re.compile(p, re.IGNORECASE if not p.startswith(r"\b") or p.islower() else 0) for p in v]
       for k, v in _PAROLE.items()}


def conteggi(testo: str) -> dict[str, int]:
    out = {"A": punteggio(testo)}
    for k, pats in _RE.items():
        out[k] = sum(len(p.findall(testo)) for p in pats)
    return out


def ambiti(testo: str, soglia: int = 1) -> list[str]:
    """Ambiti con almeno `soglia` parole chiave (per i documenti lunghi usare SOGLIA_DOCUMENTI)."""
    c = conteggi(testo)
    return [k for k in AMBITI if c[k] >= soglia]


def etichetta(testo: str, soglia: int = 1, predefinito: str = "A") -> str:
    """'A;E' ecc.; se nessun ambito supera la soglia, il predefinito (le fonti sono scelte per il carcere)."""
    return ";".join(ambiti(testo, soglia)) or predefinito


def etichetta_documento(testo: str, soglia: int = 3, quota: float = 0.05) -> str:
    """Per i documenti lunghi: un ambito entra se ha almeno `soglia` parole chiave e almeno il 5% di quelle
    dell'ambito più citato (una relazione sul carcere che nomina due volte le REMS resta A)."""
    c = conteggi(testo)
    minimo = max(soglia, quota * max(c.values()))
    return ";".join(k for k in AMBITI if c[k] >= minimo) or "A"


if __name__ == "__main__":
    t = " ".join(sys.argv[1:])
    print(conteggi(t), etichetta(t))
