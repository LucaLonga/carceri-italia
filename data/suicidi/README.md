# data/suicidi

**Ambito**: A. Solo dati aggregati (nazionali, regionali o per istituto). Nessun nome, nessun dettaglio sul metodo,
nessun dato individuale: i dossier nominativi restano fuori dal repository pubblico. Linee guida OMS per i media
(§7 del piano). Il tema è uno dei capitoli possibili dell'inchiesta, non il centro.

| File | Contenuto | Fonti |
|---|---|---|
| `dentro_fuori.csv` | suicidi in carcere e nella popolazione, 2008-2025: numeri assoluti, tassi grezzi per 100.000, rapporto tra i tassi | DAP, "Eventi critici negli istituti penitenziari - Anni 1992-2025" (`data/serie/eventi_critici.csv`); Istat, Annuario statistico italiano 2025, cap. 4, Prospetto 4.2 (2008-2022) e Annuario 2026 (2023) |

Limiti:

- i valori Istat 2008-2022 sono stati letti con un'estrazione automatica del PDF, il 2023 dalla stampa: [VERIFICARE sul PDF];
- Istat pubblica con circa due anni di ritardo: per il 2024-2026 manca il confronto;
- i tassi sono grezzi: la popolazione detenuta è quasi tutta maschile e più giovane della popolazione generale
  (per un confronto corretto: tassi maschili per classe d'età, [DA FARE]);
- definizioni diverse: Istat conta i residenti per causa di morte, il DAP gli eventi negli istituti; DAP e Garante
  differiscono di 1-2 casi l'anno (`data/eventi_critici/confronto_fonti.csv`).

Usato in: `docs/affermazioni-ufficiali.md`, verifiche V-002, V-003, V-005.

Etichetta: [verificata] i valori come pubblicati; [calcolato] tassi per 100.000 e rapporti.
