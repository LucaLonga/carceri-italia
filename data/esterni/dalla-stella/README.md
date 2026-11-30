# data/esterni/dalla-stella

**Ambito**: A (carceri per adulti).

Storico delle schede trasparenza del DAP raccolto ogni giorno da **Marco Dalla Stella**, progetto
*Sovraffollamento carcerario*:

- sito: <https://www.sovraffollamentocarcerario.it/>
- repository: <https://github.com/marcodallastella/sovraffollamento_carcerario>, cartella `outputs/clean/`

Il suo è lo **storico pubblico delle schede dal 5 ottobre 2024**. Le nostre copie partono dal 24 novembre 2026.

**Citazione obbligatoria.** Chi usa questi dati deve citare la fonte: "Marco Dalla Stella,
Sovraffollamento carcerario (sovraffollamentocarcerario.it)". Il suo README chiede di attribuire il
dataset a Marco Dalla Stella. Il sito dice che i dati sono "liberamente riutilizzabili citando la fonte"
(letto il 2026-11-30).

**Licenza: [DA CHIEDERE].** Il repository non ha un file di licenza. Da chiedere all'autore: licenza
esplicita (per esempio CC BY 4.0) e permesso di ripubblicare la copia qui.

## Versione usata

| | |
|---|---|
| commit del suo repository | `57cc1ce4a54da567bf9dbcb68fcbfc3c7e0a2876` (2026-11-29, "Automated data processing") |
| scaricato il | 2026-11-30 |
| script | `scripts/importa_dalla_stella.py` (importa), `scripts/confronta_dalla_stella.py` (confronto) |

Nessuna richiesta in più al Ministero: lo script legge solo GitHub. La nostra raccolta mantiene gli stessi ritmi.

## File

| File | Contenuto |
|---|---|
| `indice.csv` | per ogni file originale: commit, data, righe, dimensione, **sha256**, indirizzo nella release `documenti-AAAA-MM`, copia in git |
| `originali/` | i file sotto 1 MB **come sono** nel suo repository: `institutes_info.csv` (anagrafica degli istituti), `bulletines.csv` (tabelle mensili del Ministero dal 2019, raccolte da lui), `bulletines_links.csv` |
| `schede/AAAA.csv.gz` | `institutes.csv` normalizzato, un file per anno della data della scheda, compresso (tra 65 e 430 KB) |
| `non_abbinati.csv` | mii del suo file senza codice DAP in `data/reference/istituti_dap.csv` (oggi nessuno) |
| `senza_data.csv` | righe del suo file con tutti i campi vuoti e senza data (190, una per istituto) |
| `riepilogo.json` | righe, istituti, date coperte |
| `confronto/` | confronto con le nostre letture (sotto) |

L'originale completo di `institutes.csv` (20,6 MB, 117.799 righe) non è in git: è allegato alla release
`documenti-2026-11`, con sha256 in `indice.csv`. Per verificarlo:

```bash
curl -sL <release_url> | shasum -a 256
```

## Normalizzazione di `schede/`

Rispetto all'originale cambiano solo queste cose; i valori restano gli stessi:

- **Nomi delle colonne**: i nostri, come in `data/raw/schede-trasparenza/latest.csv`. In più:
  - `amm_eff`, `amm_prev`: amministrativi;
  - `agg_pp`, `agg_amm`: date di aggiornamento del personale;
  - `nome_dalla_stella`, `tipo_dalla_stella`: nome e tipo come li scrive lui.

  La corrispondenza completa è in `COLONNE` dentro lo script.
- **Codice DAP** (`code`): aggiunto tramite `mii`, il codice MII della scheda.
- **Numeri**: scritti senza ".0" (`545.0` diventa `545`).
- **Ordine delle righe**: per istituto e data, invece dell'ordine del suo file.
- **Righe senza data**: escluse, sono in `senza_data.csv`.

`agg_capienza` è la data "dati aggiornati al" della scheda, non il giorno in cui lui l'ha letta. Il suo file
non ha il giorno della lettura.

## Copertura (commit 57cc1ce)

- 190 istituti (mii), tutti abbinati a un codice DAP; nessun codice DAP manca.
- 117.609 righe con data e 620 date distinte, dal 2024-10-05 al 2026-11-28.
  - Su 785 giorni di calendario ne mancano 165, in 42 buchi.
  - I più lunghi: 29.10-23.11.2025 (26 giorni), 20.9-14.10.2026 (25), 13-29.11.2024 (17), 22.1-1.2.2026 (11).
  - Una data che manca può voler dire che lui non ha letto quel giorno, oppure che il Ministero non ha aggiornato la data della scheda [DA CHIARIRE].
- Tra le righe con data, i campi delle stanze (`stanze`, `st_*`, `agg_spazi`) sono vuoti in 2.279 e la data del personale di polizia penitenziaria (`agg_pp`) in 2.868.

## Confronto con le nostre letture

`scripts/confronta_dalla_stella.py` mette a confronto le stesse schede: stesso codice DAP e stessa data
"dati aggiornati al". Le nostre letture vengono da `data/raw/schede-trasparenza/AAAA-MM-GG_schede.csv` e
`attivita/personale.csv`. Le differenze si segnalano in `confronto/differenze.csv`, non si correggono.

Risultato al 2026-11-30:

- date della scheda in comune: 2026-11-24 e 2026-11-26;
- 6.460 valori confrontati, su 16 campi per 190 istituti nelle due date, più gli amministrativi del 26;
- **tutti uguali, nessuna differenza** (`confronto/riepilogo.csv`).

Prova del confronto: se si mette la nostra lettura del 24 accanto alla sua riga del 25, i presenti
risultano diversi in 116 istituti su 190. Il confronto quindi vede le differenze quando ci sono.
