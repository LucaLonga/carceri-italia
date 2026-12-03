# Gjadër nelle fonti: scheda fattuale

Compilata il 2026-11-30 dai file di questo repository. Solo fatti, nessuna interpretazione. Dove qualcosa
non torna c'è [DA CHIARIRE]. Gjadër **non** è nella tabella di raccordo (`data/reference/istituti.csv`) e
per ora non ci va: le sue righe sono escluse di proposito in `data/reference/alias_ministero_storici.csv`
(codice `nessuno`).

## 1. Tabelle mensili del Ministero, "Detenuti italiani e stranieri presenti e capienze per istituto"

Fonte: Ministero della Giustizia, DAP, Sezione statistica. Copie: `data/raw/ministero/AAAA-MM-GG_capienze-per-istituto.csv`
(estratte dall'HTML in `data/raw/ministero/html/`), riprese in `data/storico/per_istituto_mensile/AAAA.csv`.
Pagine scaricate il 2026-11-28 (indice: `data/raw/ministero/indice.json`).

Una riga di Gjadër c'è in **7 tabelle** su 93 (gennaio 2019 - ottobre 2026):

| Data | Nome nella tabella | Regione / prov. | Tipo | Capienza regolamentare | Presenti | Donne | Stranieri | Pagina |
|---|---|---|---|---|---|---|---|---|
| 30.4.2025 | ROMA "GJADER- ALBANIA" | LAZIO / RM | CC | 12 | vuoto | vuoto | vuoto | [SST1453639](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1453639) |
| 31.5.2025 | ROMA "GJADER- ALBANIA" | LAZIO / RM | CC | 12 | vuoto | vuoto | vuoto | [SST1456995](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1456995) |
| 30.6.2025 | ROMA "GJADER ALBANIA" | LAZIO / RM | CC | 24 | vuoto | vuoto | vuoto | [DA CHIARIRE] indirizzo, vedi sotto |
| 31.7.2025 | ROMA "GJADER ALBANIA" | LAZIO / RM | CC | 24 | vuoto | vuoto | vuoto | [SST1466193](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1466193) |
| 31.8.2025 | ROMA "GJADER- ALBANIA" | LAZIO / RM | CC | 24 | vuoto | vuoto | vuoto | [SST1470079](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1470079) |
| 30.9.2025 | ROMA "GJADER- ALBANIA" | LAZIO / RM | CC | 24 | vuoto | vuoto | vuoto | [SST1474218](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1474218) |
| 30.9.2026 | ROMA "GJADER- ALBANIA" | LAZIO / (nessuna colonna provincia) | CC | 24 | vuoto | vuoto | vuoto | [SST1522607](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1522607) |

"Vuoto": nell'HTML la cella contiene solo `&nbsp;`, non uno zero.

Non c'è nelle tabelle da gennaio 2019 a marzo 2025, da ottobre 2025 ad agosto 2026, né in quella del 31.10.2026.

Che cosa non torna:

- **Giugno 2025** [DA CHIARIRE]:
  - la tabella per istituto è in `data/raw/ministero/html/2025-06-30.html.gz`, con la riga di Gjadër;
  - manca invece in `data/raw/ministero/` (nessun CSV) e in `data/storico/per_istituto_mensile/2025.csv`;
  - in `data/storico/inventario_ministero.csv` non c'è un titolo "capienze per istituto" per giugno 2025.
    Il totale nazionale di giugno in `nazionale_mensile.csv` cita SST1460719, che l'inventario chiama
    "Detenuti presenti - aggiornamento al 30 giugno 2025".
- **Nome**: "GJADER- ALBANIA" (con trattino) e "GJADER ALBANIA" (senza) si alternano. Il tipo è sempre CC.
- **Settembre 2026** [DA CHIARIRE]: la riga ricompare per un solo mese, dopo 11 mesi di assenza. La tabella non ha la colonna provincia (7 colonne invece di 8).
- **Somme**: nei mesi in cui c'è la riga, la somma delle righe è uguale al totale dichiarato in fondo alla tabella. I 12 o 24 posti di Gjadër sono quindi dentro il totale nazionale di quei mesi.

## 2. Tabelle mensili "Detenuti presenti" per regione (totali regionali e nazionali)

Fonte: `data/storico/regionale_mensile.csv` e `nazionale_mensile.csv` (colonna `fonte` per l'indirizzo di ogni mese).

| Periodo | Istituti nel Lazio (tabella regionale) | Righe Lazio nella tabella per istituto | Capienza Lazio: regionale / somma per istituto |
|---|---|---|---|
| 31.10.2024 | 14 | 14 | 5.282 / 5.282 |
| 30.11.2024 - 31.3.2025 | **15** | 14 | 5.282 / 5.282 |
| 30.4.2025 - 30.9.2025 | 15 | 15 | uguali ogni mese (es. 5.294 / 5.294 ad aprile) |
| 31.10.2025 - 31.8.2026 | 14 | 14 | uguali, tranne febbraio 2026: 5.336 / 5.312 [DA CHIARIRE, non riguarda Gjadër] |
| 30.9.2026 | 14 | **15** | **5.307 / 5.331** |

- Il numero di istituti nazionale nella riga "Totale" della tabella regionale è 190 da novembre 2024 a settembre 2025 e 189 negli altri mesi.
- **Da novembre 2024 a marzo 2025** [DA CHIARIRE]: la tabella regionale conta 15 istituti nel Lazio, ma quella per istituto ha 14 righe. La capienza regionale (5.282) non cambia.
- **Settembre 2026** [DA CHIARIRE]: le due tabelle danno numeri diversi.
  - Tabella per istituto: 190 righe, capienza 51.319, cioè 51.295 + 24.
  - Tabella nazionale: 189 istituti, capienza 51.295 ([SST1522518](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1522518)).

## 3. Schede trasparenza e mappa del DAP

Gjadër non c'è:

- nelle schede trasparenza: `data/raw/schede-trasparenza/latest.csv` (190 schede, letture del 2026-11-24 e del 2026-11-27) e il JSON completo del 2026-11-27;
- nella mappa degli istituti del DAP (`https://www.giustizia.it/giustizia/page/it/istituti_penitenziari`), letta da `scripts/fetch_schede.py`: `data/reference/istituti_dap.csv`, 190 righe.

Prima del 24.11.2026 non abbiamo copie di schede e mappa [DA CHIARIRE]. Si può controllare negli snapshot Wayback della mappa e nello storico giornaliero delle schede di Dalla Stella, dal 5.10.2024.

## 4. Documenti ufficiali della rassegna

Ricerca di "Gjader" / "Gjadër" nei testi di `archive/text/` (97 file, scaricati il 2026-11-28). Nessuna risposta alle interrogazioni del 2026 in archivio nomina Gjadër né l'Albania.

**Relazione sull'amministrazione della giustizia, anno 2025, volume I** (Doc. IX n. 4, trasmessa alla Camera il 21.1.2026; rassegna `doc-0013`)
[PDF](https://documenti.camera.it/_dati/leg19/lavori/documentiparlamentari/indiceetesti/009/004v01/INTERO.pdf)
- p. 64: protocollo Italia-Albania del 6.11.2023; centro di trattenimento a Gjader con "capienza massima di 3000 posti". Il D.L. 28 marzo 2025, n. 37 consente il trattenimento nel "Centro per il rimpatrio (CPR) di Gjadër".
- p. 124: corso "In service training" per il personale della Polizia penitenziaria e del Comparto funzioni centrali "presso la struttura penitenziaria di Gjader in Albania (40 unità)".

**Garante nazionale, Relazione al Parlamento 2024** (rassegna `doc-0048`; data di pubblicazione non registrata [DA CHIARIRE])
[pagina](https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2024?contentId=PBZ38560) ·
[PDF](https://www.garantenazionaleprivatiliberta.it/gnpl/resources/cms/documents/Relazione_al_Parlamento_2024.pdf) ·
[Wayback](https://web.archive.org/web/20261128084057/https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2024?contentId=PBZ38560)
- p. 178 del PDF: la struttura è inaugurata a ottobre 2024, nell'ambito del protocollo ratificato con legge 21 febbraio 2024 n. 14.
- p. 212: elenco dei CPR, "Gjader (Albania) 144 posti".
- p. 218, tabella 69 (centri per richiedenti asilo in procedura di frontiera, 2024): "Gjader (Albania) 880 posti".

**Garante nazionale, Relazione al Parlamento 2025** (rassegna `doc-0047`; data di pubblicazione non registrata [DA CHIARIRE])
[pagina](https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2025?contentId=PBZ39132) ·
[PDF](https://www.garantenazionaleprivatiliberta.it/gnpl/resources/cms/documents/Relazione_GNPL_Parlamento_2025.pdf) ·
[Wayback](https://web.archive.org/web/20261128084003/https://www.garantenazionaleprivatiliberta.it/gnpl/page/it/relazione_al_parlamento_2025?contentId=PBZ39132)
- p. 235 del PDF: "Da aprile 2025, il CPR di Gjader è entrato in funzione come CPR di seconda assegnazione".
- Capitolo 3.2 "Il CPR di Gjadër" (sommario p. 227 della relazione): visita del Garante del 2.10.2025, rapporto del 23.3.2026.
- p. 274, tabella con fonte Dipartimento per le libertà civili e l'immigrazione: Gjadër, capienza 144, posti 96 [DA CHIARIRE il significato esatto delle due colonne].
- p. 276, tabella anno 2025: Gjadër, 273 persone transitate, permanenza media 22,55 giorni, 59 rimpatriate (21,61%).
- p. 339: personale di Polizia penitenziaria per la "Missione Internazionale presso la struttura detentiva di Gjadër (Albania)".

Che cosa non torna [DA CHIARIRE]:

- **Capienza**: nelle tabelle del DAP 12 e poi 24 posti, tipo CC, in provincia di Roma. Nei documenti 144 posti di CPR e 880 per la procedura di frontiera; la relazione del Ministero dice 3.000 come massimo. Nessun documento della rassegna spiega a che cosa corrispondano i 12 e i 24 posti delle tabelle.
- **Date**: nelle tabelle la riga compare ad aprile 2025, il mese in cui il CPR entra in funzione secondo il Garante. Dalla tabella regionale, però, il Lazio ha 15 istituti già da novembre 2024.

## 4 bis. Il decreto istitutivo (aggiunto il 2026-12-03)

**Decreto ministeriale 4 luglio 2024**, "Istituzione della struttura penitenziaria di Gjader – Albania". Bollettino Ufficiale del Ministero della Giustizia n. 18 del 30.9.2024, p. 1:

- [PDF](https://www.bv.ipzs.it/bv-pdf/003/MOD_BP_24_071_183_6762_1.pdf);
- [Wayback](https://web.archive.org/web/20250324052953/https://www.bv.ipzs.it/bv-pdf/003/MOD_BP_24_071_183_6762_1.pdf);
- copia: release `documenti-2026-12`, id `min-bollettino-2024-18`.

Che cosa stabilisce:

- **Capienza**: struttura penitenziaria per "un numero massimo di venti detenuti adulti di sesso maschile".
- **Chi ospita**: solo migranti in custodia cautelare in carcere per reati commessi nelle aree del Protocollo.
- **Da chi dipende**: dal DAP, dal Provveditorato di Lazio, Abruzzo e Molise; è "collegata, sotto il profilo amministrativo e contabile, alla Direzione della Casa Circondariale "Regina Coeli" di Roma".

Questo spiega nome, regione, provincia e tipo della riga nelle tabelle (ROMA "GJADER", Lazio, RM, CC).

Resta da chiarire [DA CHIARIRE]:

- la capienza: 20 nel decreto, 12 e poi 24 nelle tabelle;
- l'intermittenza della riga;
- le presenze vuote.

## 5. Altre fonti (non ufficiali)

- **SOS Patto**, [mappa dei luoghi di privazione della libertà](https://www.sospatto.it/mappa-luoghi-detenzione): Gjadër è tra i luoghi della mappa. I suoi dati non si riportano qui finché i termini d'uso del sito sono contraddittori [VERIFICARE]; la mappa è sorvegliata dal repository privato.
