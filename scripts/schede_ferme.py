"""Periodi in cui le schede trasparenza DAP non sono state aggiornate ("dati aggiornati al" fermo), ricavati dallo
storico di Dalla Stella (data/esterni/dalla-stella/schede/) e dai suoi commit.

Il suo file ha una riga per istituto e per data "dati aggiornati al", non il giorno della lettura. Un giorno senza
righe può voler dire due cose: (a) lo scraper non ha girato; (b) ha girato ma la data della scheda non era
cambiata. Per distinguerle si usano i commit del suo repository: nei giorni normali institutes.csv cresce di circa
190 righe; nei giorni di scheda ferma il commit c'è ma non aggiunge righe (verificato a campione).

Uscita: data/esterni/dalla-stella/schede_ferme.csv, un periodo per riga:
  ultima_data         ultima data "dati aggiornati al" prima del buco (la data che resta ferma)
  primo_giorno, ultimo_giorno, giorni   i giorni senza data nuova
  giorni_con_commit   in quanti di quei giorni lo scraper di Dalla Stella ha fatto un commit
  istituti_ultima_data, istituti_dopo   istituti con la riga all'ultima data e alla data successiva
  esito               "scheda ferma" se lo scraper ha girato ogni giorno; "in parte letture mancate" se no
  verifica_wayback    esito delle copie Wayback controllate (verifica_f002.csv): confermato o smentito, con la copia
Uso: python scripts/schede_ferme.py   (legge l'elenco dei commit dall'API di GitHub)
"""
from __future__ import annotations

import csv
import gzip
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta

from common import DATA, get

REPO = "marcodallastella/sovraffollamento_carcerario"
DS = DATA / "esterni" / "dalla-stella"


def verifica(buco: list, ultima: str, ver: dict) -> str:
    """Esito delle copie Wayback prese dentro il buco o il giorno dopo la sua fine."""
    giorni = [str(g) for g in buco] + [str(buco[-1] + timedelta(days=1))]
    esiti = []
    for g in giorni:
        for r in ver.get(g, []):
            if r["trovato"] == ultima:
                esiti.append(f"confermato ({r['mii']} {r['timestamp']})")
            elif r["trovato"] and r["trovato"] > ultima:
                esiti.append(f"smentito: {r['trovato']} ({r['mii']} {r['timestamp']})")
            elif r["trovato"]:  # data più vecchia: copia presa prima dell'aggiornamento che apre il periodo
                esiti.append(f"copia precedente: {r['trovato']} ({r['mii']} {r['timestamp']})")
    return "; ".join(esiti)


def main() -> int:
    per = defaultdict(set)
    for p in sorted((DS / "schede").glob("*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                per[r["agg_capienza"]].add(r["code"])
    date_ok = sorted(per)
    inizio, fine = date.fromisoformat(date_ok[0]), date.fromisoformat(date_ok[-1])
    commit = Counter()
    for n in range(1, 30):
        pagina = get(f"https://api.github.com/repos/{REPO}/commits?since={inizio}T00:00:00Z&until={fine}T23:59:59Z"
                     f"&per_page=100&page={n}").json()
        if not pagina:
            break
        for c in pagina:
            commit[c["commit"]["committer"]["date"][:10]] += 1
    buchi, cur = [], []
    g = inizio
    while g <= fine:
        if str(g) in per:
            if cur:
                buchi.append(cur)
            cur = []
        else:
            cur.append(g)
        g += timedelta(days=1)
    # esito delle copie Wayback controllate (data/esterni/wayback-schede/verifica_f002.csv): "confermato" se una
    # copia presa dentro il buco riporta ancora l'ultima data; "smentito" se riporta una data più recente
    ver = defaultdict(list)
    pv = DATA / "esterni" / "wayback-schede" / "verifica_f002.csv"
    if pv.exists():
        for r in csv.DictReader(pv.open(encoding="utf-8")):
            ver[r["giorno"]].append(r)
    righe = []
    for b in buchi:
        prima, dopo = str(b[0] - timedelta(days=1)), str(b[-1] + timedelta(days=1))
        con = sum(1 for x in b if commit.get(str(x)))
        righe.append({"ultima_data": prima, "primo_giorno": str(b[0]), "ultimo_giorno": str(b[-1]), "giorni": len(b),
                      "giorni_con_commit": con, "istituti_ultima_data": len(per.get(prima, ())),
                      "istituti_dopo": len(per.get(dopo, ())),
                      "esito": "scheda ferma" if con == len(b) else "in parte letture mancate",
                      "verifica_wayback": verifica(b, prima, ver)})
    with (DS / "schede_ferme.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(righe)
    ferme = [r for r in righe if r["esito"] == "scheda ferma"]
    print(f"buchi {len(righe)} ({sum(r['giorni'] for r in righe)} giorni); schede ferme {len(ferme)} "
          f"({sum(r['giorni'] for r in ferme)} giorni); più lunghi: "
          + ", ".join(f"{r['primo_giorno']}..{r['ultimo_giorno']} ({r['giorni']})" for r in sorted(righe, key=lambda r: -r["giorni"])[:4]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
