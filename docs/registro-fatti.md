# Registro dei fatti

Un fatto per voce, con la struttura del §6 del piano (*Metodo d'inchiesta*, punto 2). Etichette come nel
resto del progetto: [verificata] (letto in una fonte), [calcolato] (ricavato con un metodo dichiarato),
[ipotesi] (da verificare). Un fatto entra nel racconto solo se ha due fonti o un metodo dichiarato e
riproducibile (§6, punto 3).

Campi di ogni voce:

- **Affermazione e numero**
- **Fonti**: con link e data
- **Metodo ed etichetta**
- **Robustezza**: alta, media o bassa, e perché
- **Controprova**: che cosa la smentirebbe
- **Notiziabilità**: nuovo, sorprendente, rilevante
- **Stato**: aperta, verificata, scartata; data dell'ultimo aggiornamento

---

## F-001 · Gjadër nelle statistiche del Ministero

**Stato**: aperta, 2026-11-30. Scheda completa: [`docs/schede/gjader.md`](schede/gjader.md).

### Affermazione e numero

Nelle tabelle mensili del Ministero "Detenuti italiani e stranieri presenti e capienze per istituto" compare
una riga **ROMA "GJADER- ALBANIA"** (anche senza trattino), tipo CC, Lazio:

1. Compare in **7 tabelle mensili su 93** (gennaio 2019 - ottobre 2026): da aprile a settembre 2025 e a settembre 2026. [verificata]
2. **Capienza regolamentare 12** ad aprile e maggio 2025, **24** da giugno 2025. [verificata]
3. **Presenti, donne, stranieri: celle vuote** in tutte le 7 tabelle, non zero. [verificata]
4. **Settembre 2026**: la riga c'è nella tabella per istituto (190 righe, capienza 51.319), ma non nella tabella regionale. La riga "Totale" di quella tabella conta 189 istituti e 51.295 posti, cioè senza i 24 di Gjadër. [verificata] [calcolato]
5. **Conteggio regionale del Lazio incoerente con la tabella per istituto**:
   - novembre 2024 - marzo 2025: 15 istituti nella tabella regionale, 14 righe nella tabella per istituto, capienza uguale;
   - settembre 2026: 14 istituti nella tabella regionale, 15 righe nella tabella per istituto.

   [verificata] [calcolato]
6. **Capienze nei documenti ufficiali, diverse da 12 e 24**:
   - 144 posti di CPR: Garante, Relazione 2024, p. 212; Relazione 2025, p. 274, "144" e "96";
   - 880 posti per la procedura di frontiera: Garante, Relazione 2024, tabella 69, p. 218; Relazione 2025;
   - massimo 3.000 posti per il centro di trattenimento: Relazione sull'amministrazione della giustizia 2025, p. 64.

   [verificata]

**Possibile spiegazione [ipotesi]**: i 12-24 posti delle tabelle sarebbero una **sezione penitenziaria interna
al complesso**, distinta dal centro per i rimpatri (CPR) e dal centro per la procedura di frontiera.

Ricerca nei documenti ufficiali già archiviati (`archive/text/`, 97 testi, 2026-11-30; nessuna ricerca altrove):

- **A favore, in parte.** Due documenti nominano una struttura **penitenziaria** o **detentiva** a Gjadër,
  servita da Polizia penitenziaria:
  - Relazione sull'amministrazione della giustizia, anno 2025, vol. I, p. 124: personale formato per la
    "missione internazionale presso la struttura penitenziaria di Gjader in Albania (40 unità)";
  - Garante, Relazione al Parlamento 2025, p. 339, nota 16: corso per "il personale di Polizia
    Penitenziaria e del Comparto delle Funzioni Centrali da integrare nel contingente della Missione
    Internazionale presso la struttura detentiva di Gjadër (Albania)".
- **Non detto da nessuno.** Nessun documento archiviato:
  - dà il numero di posti di una sezione penitenziaria;
  - la distingue esplicitamente dal CPR e dal centro per la procedura di frontiera;
  - spiega le righe nelle tabelle del DAP.

  Il capitolo del Garante sul CPR (Relazione 2025, cap. 3.2, pp. 245-247) parla solo del CPR.
- **Esito: l'ipotesi resta [ipotesi].** I documenti confermano che a Gjadër opera personale dell'amministrazione
  penitenziaria in una "struttura penitenziaria". Non confermano che i 12-24 posti siano quella struttura.

### Fonti

Tabelle del Ministero (DAP, Sezione statistica), scaricate il 2026-11-28; indirizzi in `data/raw/ministero/indice.json`:

- per istituto: aprile 2025 [SST1453639](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1453639) ·
  maggio [SST1456995](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1456995) ·
  giugno (in `data/raw/ministero/html/2025-06-30.html.gz`; indirizzo [DA CHIARIRE]) ·
  luglio [SST1466193](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1466193) ·
  agosto [SST1470079](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1470079) ·
  settembre [SST1474218](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1474218) ·
  settembre 2026 [SST1522607](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1522607);
- regionale e nazionale di settembre 2026: [SST1522518](https://www.giustizia.it/giustizia/it/mg_1_14_1.page?contentId=SST1522518);
  serie in `data/storico/regionale_mensile.csv` e `nazionale_mensile.csv`.

Documenti (testi in `archive/text/`, scaricati il 2026-11-28):

- Relazione sull'amministrazione della giustizia, anno 2025, vol. I (Doc. IX n. 4, trasmessa il 21.1.2026):
  [PDF](https://documenti.camera.it/_dati/leg19/lavori/documentiparlamentari/indiceetesti/009/004v01/INTERO.pdf), pp. 64 e 124;
- Garante nazionale, Relazione al Parlamento 2024:
  [PDF](https://www.garantenazionaleprivatiliberta.it/gnpl/resources/cms/documents/Relazione_al_Parlamento_2024.pdf), pp. 178, 212, 218;
- Garante nazionale, Relazione al Parlamento 2025:
  [PDF](https://www.garantenazionaleprivatiliberta.it/gnpl/resources/cms/documents/Relazione_GNPL_Parlamento_2025.pdf), pp. 235, 245-247, 274, 276, 339.

Numeri di pagina: quelli del PDF (marcatori `<!-- pagina N -->` nei testi estratti).

### Metodo ed etichetta

- **Punti 1-3**: lettura diretta delle righe nelle 93 tabelle, nel CSV estratto e nell'HTML grezzo. Il giugno 2025 è solo nell'HTML. [verificata]
- **Punti 4-5**: confronto tra la somma delle righe della tabella per istituto e la riga "Totale" della tabella regionale, mese per mese. [calcolato]
- **Punto 6 e ipotesi**: ricerca di "Gjader", "Gjadër", "Albania", "struttura penitenziaria" nei testi archiviati, con lettura del contesto. [verificata]; la spiegazione resta [ipotesi].

### Robustezza

- **Alta per i punti 1-5.** Sono letture dirette di tabelle ufficiali, con copia grezza conservata e somme che tornano con i totali dichiarati.
- **Una cautela per il giugno 2025.** La pagina non ha un indirizzo registrato e manca nella serie per istituto: va riscaricata e ricontrollata.
- **Bassa per l'ipotesi.** Nessun documento collega i 12-24 posti a una sezione penitenziaria.

### Controprova

Che cosa smentirebbe i fatti o l'ipotesi:

- una versione corretta delle tabelle sul sito del Ministero, senza la riga di Gjadër o con numeri diversi. Le copie conservate valgono per la data dello scarico;
- una fonte ufficiale (DAP, risposta a un'interrogazione, Garante) che attribuisca i 12-24 posti a un'altra funzione: per esempio camere di sicurezza, una parte del CPR, posti non detentivi;
- per l'ipotesi: un documento che dica che a Gjadër non esistono posti per detenuti in esecuzione di pena o custodia cautelare, distinti dal trattenimento amministrativo.

### Notiziabilità

- **Nuovo.** Non risulta che sia stato notato che un luogo in Albania compare tra gli istituti penitenziari nelle statistiche mensili italiane, con una capienza propria [VERIFICARE in rassegna stampa].
- **Sorprendente.** La riga appare e scompare (7 mesi su 93), ha sempre le presenze vuote, e i suoi posti entrano ed escono dai totali nazionali in modo non coerente tra tabelle.
- **Rilevante.** Riguarda il perimetro del sistema penitenziario (che cosa conta come istituto) e l'affidabilità dei totali nazionali di capienza. Tocca un tema pubblico (protocollo Italia-Albania).

**Domande per il DAP** (diritto di replica, §6 punto 4):

- che cos'è la struttura con 12-24 posti;
- perché compare solo in alcuni mesi;
- perché le presenze sono vuote;
- perché a settembre 2026 è fuori dal totale nazionale.
