# data/esterni/saporiti-wired-2024

**Ambito**: A (carceri per adulti).

Dati dell'inchiesta di **Riccardo Saporiti** sulle carceri italiane per **Wired.it** (ottobre 2024).
Repository: <https://github.com/sapomnia/Le-carceri-in-Italia>.

**Licenza: CC BY 4.0.** Il testo è nel file `LICENSE (1).md` del repository; GitHub non lo riconosce
per il nome del file. **Citazione obbligatoria**: "Riccardo Saporiti, Wired.it (2024), dati in
github.com/sapomnia/Le-carceri-in-Italia". Per le stanze va citata anche onData ("Liberiamoli tutti"),
per i dati sugli eventi il Garante nazionale.

| | |
|---|---|
| commit usato | `d83e820684b7484f2449d739ec4c960152e5b2aa` (2024-10-27, l'ultimo del repository) |
| scaricato il | 2026-11-30 |
| script | `scripts/importa_saporiti_wired.py` (richiede `xlrd` per l'.xls) |

## Originali

`indice.csv` registra commit, dimensione e **sha256** di ogni file, con l'indirizzo nella release
`documenti-2026-11`. I file:

| File della fonte | Che cosa contiene | Dove |
|---|---|---|
| `Celle non disponibili.csv` | stanze e stanze non disponibili per istituto, estratte l'**11.10.2024** da **onData** (campagna "Liberiamoli tutti") dalle schede DAP | release + `originali/` |
| `Foia detenuti + organico.csv` | capienza, presenti, organico di polizia penitenziaria previsto e presente al **30.06.2024**, ottenuti dal Ministero con **accesso civico generalizzato** | release + `originali/` |
| `Garante 11 ottobre.xls` | suicidi, tentati suicidi, autolesionismo nel 2024, dalla relazione del Garante dell'**11.10.2024** | **solo nel repository privato** (sotto) |
| `LICENSE (1).md` | testo della CC BY 4.0 | release + `originali/` |

**Perché l'.xls non è qui.** Tre fogli su cinque hanno un record per ogni suicidio, dal 1° gennaio all'11 ottobre 2024:

- genere, nazionalità, età;
- istituto, data;
- posizione giuridica, fine pena, reati;
- grado di istruzione, lavoro;
- modalità e strumento.

Non ci sono nomi, ma sono dati individuali. La regola del progetto è che nel pubblico vadano solo aggregati: la copia sta in `esterni/saporiti-wired-2024/` del repository privato, con la sua sha256 (la stessa di `indice.csv`).

## Versioni normalizzate

Valori come nella fonte. Le uniche modifiche:

- **nomi delle colonne**: i nostri;
- **numeri**: virgola decimale sostituita dal punto;
- **codice DAP** aggiunto;
- **righe**: ordinate per codice.

Nessuna correzione dei refusi della fonte: per esempio "Miснele" con lettere cirilliche e "Caltanisetta".

| File | Righe | Colonne principali |
|---|---|---|
| `stanze_non_disponibili_2024-10-11.csv` | 190 | `codice_dap` (tramite `mii`), `stanze`, `stanze_non_disp`, `pct_stanze_non_disp_fonte` |
| `accesso_civico_2024-06-30.csv` | 187 | `codice_dap`, `pp_prev`, `pp_eff`, `capienza`, `presenti`, `scarto_organico_pct_fonte`, `scarto_occupazione_pct_fonte` |
| `garante_2024-10-11_eventi_per_istituto.csv` | 108 | `evento`, `periodo`, `codice_dap`, `istituto_fonte`, `valore`, `come` |

Note sui file:

- **`capienza`** del file di accesso civico: la fonte non dice se sono posti regolamentari [VERIFICARE].
- **Colonne `_pct_fonte`**: sono calcolate da Saporiti.
  - "Organico" è (presenti − previsti) / previsti × 100.
  - "Occupazione" è (presenti / capienza − 1) × 100.

  Si tengono come sono.
- **`tipo_diverso`**: tre istituti hanno un tipo diverso da `istituti.csv`.
  - Castelfranco Emilia: CL nella fonte.
  - Arienzo: CC nella fonte, oggi CR.
  - Pozzuoli: CC nella fonte, CCF in `istituti.csv`.

**Eventi critici (solo aggregati).**

| Evento | Istituti | Totale | Come |
|---|---|---|---|
| Suicidi | 49 | 72 | contati dai 72 record individuali [calcolato] |
| Tentati suicidi | 29 | 954 | come pubblicati; solo gli istituti elencati nella fonte |
| Autolesionismo | 30 | 5.834 | come pubblicati; solo gli istituti elencati nella fonte |

- Periodo: 1.1-11.10.2024.
- Gli stessi numeri sono in `data/eventi_critici/confronto_fonti.csv`:
  - suicidi nazionali (72);
  - una riga per istituto e per evento.
- Il dato nazionale non è confrontabile con l'anno intero (83 il Ministero, 84 il Garante) perché il periodo è parziale.

**Abbinamento.**

- Stanze: tramite `mii` e `data/reference/istituti_dap.csv`.
- Gli altri file: prima `scripts/istituti_nel_testo.py`, poi 33 nomi scritti a mano in `abbinamento_manuale.csv`.
- `non_abbinati.csv` è vuoto.
