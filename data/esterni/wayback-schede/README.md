# data/esterni/wayback-schede

**Ambito**: A (carceri per adulti).

Le schede trasparenza del DAP come le ha conservate la **Wayback Machine** di Internet Archive, al vecchio indirizzo
`www.giustizia.it/giustizia/it/dettaglio_scheda.page?s=MII…`, dal 2019. Raccolta: `scripts/importa_wayback_schede.py`
(2026-12-03). Legge solo la Wayback Machine, con una pausa tra le richieste, e usa lo stesso parser di
`scripts/fetch_schede.py` (`scheda_da_html`).

## L'indice: è confermato che le copie esistono

Indice CDX letto il 2026-12-03 (`cdx_2026-12-03.csv`):

| | Copie |
|---|---|
| Al vecchio indirizzo, in tutto | **20.665**, di **191** schede |
| Prima del 5.10.2024 (inizio dello storico di Dalla Stella) | 996, di cui 957 con risposta 200 |
| Dal 13 al 29.11.2024 (buco nello storico di Dalla Stella) | 486, di cui 291 con risposta 200 |
| Copie con risposta 200 e codice MII, per anno | 2019: 28 · 2020: 72 · 2021: 62 · 2022: 39 · 2023: 83 · 2024: 1.656 · 2025: 10.669 · 2026: 4.501 (con contenuti uguali raccolti in uno) |

Una bozza di revisione del 1.12.2026 citava circa 17.665 copie, 626 prima del 5.10.2024 e 272 nel buco di novembre. L'ordine di grandezza è confermato. Le cifre di oggi sono diverse perché l'indice cresce e i conteggi dipendono dai filtri.

## Che cosa si è scaricato

| Periodo | Copie distinte (stesso istituto e stesso contenuto contano una volta) | Lette | Senza la tabella della capienza |
|---|---|---|---|
| `prima` (prima del 5.10.2024) | 461 | **347** (136 istituti) | 114 |
| `buco` (13-29.11.2024) | 222 | **215** (175 istituti) | 7 |

Le pagine "senza la tabella della capienza" sono pagine vuote o gusci del sito senza dati, come li ha archiviati la Wayback.

| File | Contenuto |
|---|---|
| `indice.csv` | uno snapshot per riga: periodo, mii, codice DAP, timestamp, indirizzo originale e Wayback, **sha256** e dimensione dell'HTML scaricato, esito |
| `schede.csv` | campi della scheda (come `latest.csv`): posti regolamentari, non disponibili, presenti, stanze e dotazioni, personale (polizia, educatori, amministrativi), date "dati aggiornati al" (`agg_capienza`, `agg_spazi`) e link alla copia |
| `archivio_prima.json`, `archivio_buco.json` | archivio .tar delle pagine HTML (gzip) nella release `documenti-2026-12`, con sha256: `wayback-schede_prima_2026-12-03.tar` (7,7 MB), `wayback-schede_buco_2026-12-03.tar` (4,2 MB) |
| `confronto_dalla_stella.csv` | confronto campo per campo dove la data della scheda è anche nello storico di Dalla Stella |
| `verifica_f002.csv` | 19 copie lette una per una per verificare i blocchi delle schede (registro dei fatti, F-002) |

## Risultati

- **Le schede prima di Dalla Stella**: 347 letture di 136 istituti, con 59 date "dati aggiornati al" diverse, dal 14.7.2019 all'1.10.2024.
  - Per anno della data: 2019: 28, 2020: 71, 2021: 60, 2022: 38, 2023: 103, 2024: 47.
  - È una serie a campione, irregolare: non tutti gli istituti, non tutti gli anni. Copre però posti non disponibili e stanze dal 2019, prima di ogni altra fonte.
- **Il buco del novembre 2024**: tutte le 215 copie lette (175 istituti), prese tra il 13 e il 29.11.2024, riportano "dati aggiornati al **12/11/2024**".
  - Lo storico di Dalla Stella non ha date tra il 13 e il 29.11 perché la scheda era ferma, non perché mancavano letture (registro dei fatti, F-002).
- **Confronto con Dalla Stella**: sulle schede del 12.11.2024, **3.655 valori su 3.655** uguali (17 campi × 215 copie).

## Licenza e citazione

Le pagine sono del Ministero della Giustizia (dati pubblici, note legali di giustizia.it [VERIFICARE]). Le copie sono di Internet Archive (Wayback Machine): per ogni copia si cita l'indirizzo Wayback indicato in `indice.csv`.
