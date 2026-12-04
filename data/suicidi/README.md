# data/suicidi

**Ambito**: A. Solo dati aggregati (nazionali, regionali o per istituto). Nessun nome, nessun dettaglio sul metodo,
nessun dato individuale: i dossier nominativi restano fuori dal repository pubblico. Linee guida OMS per i media
(§7 del piano). Il tema è uno dei capitoli possibili dell'inchiesta, non il centro.

| File | Contenuto | Fonti |
|---|---|---|
| `dentro_fuori.csv` | suicidi in carcere e nella popolazione, 2008-2025: numeri assoluti, tassi grezzi per 100.000, rapporto tra i tassi | DAP, "Eventi critici negli istituti penitenziari - Anni 1992-2025" (`data/serie/eventi_critici.csv`); Istat, Annuario statistico italiano 2025, cap. 4, Prospetto 4.2 (2008-2022); Istat, IstatData, cause di morte (2023) |
| `istat_eta_sesso.csv` | suicidi nella popolazione per sesso e classe d'età (fino a 24, 25-44, 45-64, 65 e oltre), numeri e tassi per 100.000, 2008-2022; 2023 solo i totali per sesso | Istat, Annuario 2025, Prospetto 4.2; IstatData (2023) |

Limiti:

- valori Istat verificati il 4.12.2026: 2008-2022 sul PDF dell'Annuario 2025 (Prospetto 4.2, archivio `istat-asi-2025-c04`), tutti uguali; 2023 su IstatData (decessi avvenuti in Italia, causa "suicidio e autolesione intenzionale", codice 17_2), che per il 2015-2022 restituisce gli stessi valori dell'Annuario. Il tasso 2023 è [calcolato] sulla popolazione media Istat;
- Istat pubblica con circa due anni di ritardo: per il 2024-2026 manca il confronto;
- i tassi sono grezzi: la popolazione detenuta è quasi tutta maschile e più giovane della popolazione generale
  (tassi maschili per classe d'età in `istat_eta_sesso.csv`; standardizzazione sulla struttura per età dei detenuti [DA FARE]);
- definizioni diverse: Istat conta i residenti per causa di morte, il DAP gli eventi negli istituti; DAP e Garante
  differiscono di 1-2 casi l'anno (`data/eventi_critici/confronto_fonti.csv`).

Usato in: `docs/affermazioni-ufficiali.md`, verifiche V-002, V-003, V-005.

Etichetta: [verificata] i valori come pubblicati; [calcolato] tassi per 100.000 e rapporti.
