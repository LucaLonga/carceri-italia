# data/esterni/saporiti-monitor

**Ambito**: A (carceri per adulti).

**Fonte di controllo.** Lettura settimanale delle schede trasparenza DAP (sezione "Capienza e presenze")
fatta da **Riccardo Saporiti**: <https://github.com/sapomnia/MonitorCarceriItalia>. Ogni lunedì dal
13.07.2026 legge posti regolamentari, posti non disponibili e detenuti presenti di 188 istituti.

**Licenza: [DA CHIEDERE].** Il repository non ha licenza. Fino ad allora: solo controllo incrociato, non
fonte di numeri pubblicati. **Citazione obbligatoria** se usato: "Riccardo Saporiti, MonitorCarceriItalia
(github.com/sapomnia/MonitorCarceriItalia)".

| | |
|---|---|
| commit usato | `362c1af33d19933c228828fcad4b7f4c4b95ef83` (2026-11-23, "Rilevazione capienze del 23/11/2026") |
| scaricato il | 2026-11-30 |
| script | `scripts/importa_saporiti_monitor.py` (importa e confronta; legge solo GitHub, nessuna richiesta al Ministero) |

## File

| File | Contenuto |
|---|---|
| `indice.csv` | sha256, dimensione e indirizzo nella release `documenti-2026-11` di ogni originale |
| `originali/` | `storico_capienze.csv`, `istituti.csv`, `README.md` come sono nel suo repository |
| `schede.csv` | normalizzato: `codice_dap` (tramite `mii` = `id_pagina`), `data_lettura`, `agg_capienza` (data della scheda, AAAA-MM-GG), `posti_reg`, `posti_non_disp`, `presenti` |
| `non_abbinati.csv` | mii senza codice DAP (nessuno) |
| `riepilogo.json` | letture, date della scheda, istituti, esito dei confronti |
| `confronto/` | `riepilogo.csv`, `differenze.csv`, `buchi_dalla_stella.csv` |

## Copertura (commit 362c1af)

- **Letture**: 20 lunedì, dal 13.07 al 23.11.2026. In tutto 3.760 righe e 188 istituti.
- **Istituti assenti**: `BB32` (Milano San Vittore femminile) ed `EE28` (Roma Rebibbia femminile). Il suo `istituti.csv` ha 188 schede.
- **Date della scheda distinte**: 17. Le letture del 21.09, del 28.09, del 5.10 e del 12.10 riportano tutte "dati aggiornati al 19/09/2026" (vedi sotto).
- **Una riga vuota**: Torino (`AA42`) il 23.11, con scheda non letta e celle vuote.

## Confronto (2026-11-30)

Chiave del confronto: codice DAP e data della scheda. Campi confrontati: posti regolamentari, posti non disponibili, presenti.

- **Con Dalla Stella**: 17 date della scheda in comune, 9.585 valori, **nessuna differenza**.
- **Con le nostre letture**: nessuna data in comune. L'ultima scheda letta da Saporiti è del 22.11.2026, le nostre sono del 24 e del 26.11. Il confronto si potrà rifare dopo la sua lettura del 30.11.
- **Stesso istituto e stessa data letti più volte**: succede 188 volte (le quattro letture del 19.09), sempre con valori identici.

## Il buco di Dalla Stella dal 20.09 al 14.10.2026

Saporiti **non lo copre con dati nuovi**. Lo spiega però:

- le sue 4 letture nel periodo (21.09, 28.09, 5.10, 12.10) danno tutte la scheda **"aggiornata al 19/09/2026"**;
- i valori sono identici e coincidono con la riga di Dalla Stella del 19.09.

Quindi in quelle settimane il Ministero non ha aggiornato le schede, o almeno non la data e i tre campi.

Il buco nello storico di Dalla Stella vuol dire che non ci sono schede nuove, non che manchino letture. Un limite resta: le letture di Saporiti sono settimanali, quindi un aggiornamento durato meno di una settimana nel periodo non si vedrebbe [DA CHIARIRE].

`confronto/buchi_dalla_stella.csv`: nessuna data della scheda di Saporiti manca a Dalla Stella. L'unica riga è quella vuota di Torino.
