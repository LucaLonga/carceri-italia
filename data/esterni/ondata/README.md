# data/esterni/ondata

**Ambito**: A (carceri per adulti).

Due fotografie delle schede trasparenza DAP estratte da **onData** per la campagna **"Liberiamoli tutti!"**
(newsletter datiBeneComune n. 11, 16.12.2024). Repository:
<https://github.com/ondata/liberiamoli-tutti>, cartella `istituti_penitenziari/data/`.

**Licenza: CC BY 4.0**, dichiarata nel README dei dati e nel repository. **Citazione obbligatoria**: "Fonte:
[Liberiamoli tutti!](https://datibenecomune.substack.com/)", con il link.

I loro file si sovrascrivono: le due fotografie stanno nella storia git del loro repository.

| Fotografia (data dichiarata) | Commit usato | Data del commit | Data reale della sezione capienza (vedi sotto) |
|---|---|---|---|
| 12.09.2024 | `ec4a1994fe9df85eaba13ad4427e8ade3ca9678c` (l'ultimo del 15.12.2024, campi già rinominati) | 15.12.2024 | **9.12.2024** |
| 07.01.2025 | `13df132cbbd2f086c802e51db0068775278eb452` | 02.07.2025 | **1.07.2025** |

Scaricate il 2026-11-30 con `scripts/importa_ondata.py`, che legge solo GitHub.

## File

| File | Contenuto |
|---|---|
| `indice.csv` | per ogni file e fotografia: commit, dimensione, sha256, indirizzo nella release `documenti-2026-11` |
| `originali/<data>/` | i 7 CSV di ogni fotografia come sono: anagrafica, capienza e presenze, data di aggiornamento, personale, spazi comuni, spazi d'incontro, stanze |
| `schede_<data>.csv` | normalizzato: una riga per istituto, codice DAP tramite `mii` (`id_pagina`), colonne con i nostri nomi (come `data/esterni/dalla-stella/schede/`). Numeri senza ".0" |
| `non_abbinati.csv` | mii senza codice DAP (nessuno: 190 su 190 abbinati) |
| `confronto/` | confronto con Dalla Stella (`riepilogo.csv`, `differenze.csv`) |

## Confronto con Dalla Stella: la data non è quella dichiarata

Il campo `data_aggiornamento` di onData vale 2024-09-12 in tutta la prima fotografia e 2025-01-07 in tutta la seconda. La newsletter dice: "la data di aggiornamento dei dati è al 12 settembre 2024".

I numeri però non sono di quei giorni.

| Fotografia | Dalla Stella alla data più vicina a quella dichiarata | Dalla Stella alla data con più coincidenze |
|---|---|---|
| 12.09.2024 | 5.10.2024 (Dalla Stella inizia lì): 1.129 valori uguali su 3.230. Presenti uguali in 6 istituti su 190 | **9.12.2024: 3.230 su 3.230** |
| 07.01.2025 | 7.01.2025: 2.350 su 3.230. Presenti uguali in 18 istituti su 190 | **1.07.2025: 3.230 su 3.230** |

Sono 17 campi per 190 istituti: posti, presenti, personale, stanze e dotazioni.

Le due fotografie coincidono in tutto con le schede del 9.12.2024 e del 1.07.2025, cioè di pochi giorni prima dei commit (15.12.2024 e 2.07.2025). La data dichiarata da onData è probabilmente un'altra data della pagina, non quella della sezione "Capienza e presenze" [DA CHIARIRE con onData].

Conseguenze:

- **Nessuna data nuova**: le fotografie non aggiungono date allo storico. Dalla Stella ha già le stesse schede, quindi servono come controllo indipendente: due fonti concordi al 100%.
- **Il file di Wired**: "Celle non disponibili", estratto da onData e datato 11.10.2024, coincide con la fotografia del commit `9a4674a` (15.12.2024) solo in 113 istituti su 190. È una lettura diversa da entrambe le fotografie pubblicate [DA CHIARIRE: lo chiediamo a Saporiti].
