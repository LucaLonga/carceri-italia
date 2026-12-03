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

**Stato**: aperta, aggiornata il 2026-12-03 (decreto istitutivo trovato). Scheda completa: [`docs/schede/gjader.md`](schede/gjader.md).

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
- **Esito al 2026-11-30: l'ipotesi restava [ipotesi].** I documenti confermavano che a Gjadër opera personale
  dell'amministrazione penitenziaria in una "struttura penitenziaria", non che i 12-24 posti fossero quella struttura.

**Aggiornamento del 2026-12-03: la struttura penitenziaria esiste per decreto [verificata].**

Il **Decreto ministeriale 4 luglio 2024** "Istituzione della struttura penitenziaria di Gjader – Albania" è nel Bollettino Ufficiale del Ministero della Giustizia n. 18 del 30.9.2024, p. 1:

- [PDF](https://www.bv.ipzs.it/bv-pdf/003/MOD_BP_24_071_183_6762_1.pdf);
- [Wayback del 24.3.2025](https://web.archive.org/web/20250324052953/https://www.bv.ipzs.it/bv-pdf/003/MOD_BP_24_071_183_6762_1.pdf), con la stessa sha256;
- copia nella release `documenti-2026-12`, id `min-bollettino-2024-18`; rassegna `doc-0075`.

Che cosa dice il testo:

- **Art. 1**: nell'area del Protocollo Italia-Albania (art. 1, par. 1, lett. c) "è istituita una struttura penitenziaria capace di ospitare un numero massimo di **venti detenuti adulti di sesso maschile**".
  - È destinata "esclusivamente" ai migranti a cui l'autorità giudiziaria italiana applica la **custodia cautelare in carcere** per reati commessi nelle aree del Protocollo.
  - È quindi detenzione penale, non trattenimento amministrativo.
- **Art. 2**: dipende dal DAP, rientra nel Provveditorato regionale per il **Lazio**, l'Abruzzo e il Molise ed è "collegata, sotto il profilo amministrativo e contabile, alla Direzione della **Casa Circondariale "Regina Coeli" di Roma**".
- **Art. 3**: la dirige un dirigente penitenziario. Ha un nucleo di polizia penitenziaria (art. 3, c. 1, lett. g, legge 14/2024).

Che cosa spiega e che cosa no:

- **Spiegato**:
  - la riga delle tabelle si chiama ROMA "GJADER" e sta sotto Lazio, provincia RM, tipo CC, perché la struttura è collegata a Regina Coeli;
  - le tabelle contano una struttura penitenziaria distinta dal CPR e dal centro per la procedura di frontiera.
- **Non spiegato [DA CHIARIRE]**:
  - la capienza: il decreto dice al massimo 20; le tabelle dicono 12 (aprile e maggio 2025) e poi 24;
  - perché la riga compare solo in 7 mesi su 93, sempre con le presenze vuote;
  - perché a settembre 2026 è fuori dal totale nazionale.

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

---

## F-002 · Il Ministero smette di aggiornare le schede

**Stato**: aperta, 2026-11-30. Dati: `data/esterni/dalla-stella/schede_ferme.csv` (`scripts/schede_ferme.py`).

### Affermazione e numero

Le schede trasparenza del DAP dovrebbero aggiornarsi ogni giorno. In più periodi la data "dati aggiornati al" resta ferma, per **tutti i 190 istituti insieme**.

1. **38 periodi** in cui la scheda resta ferma, per **142 giorni** in tutto, tra il 5.10.2024 e il 28.11.2026 (785 giorni). [calcolato]
2. **I più lunghi** [verificata per i due più lunghi, calcolato per gli altri]:

   | Data ferma ("dati aggiornati al") | Giorni senza aggiornamento | Periodo |
   |---|---|---|
   | 28.10.2025 | **26** | 29.10 - 23.11.2025 |
   | 19.09.2026 | **25** | 20.09 - 14.10.2026 |
   | 21.01.2026 | 11 | 22.01 - 1.02.2026 |
   | 10.02.2025 | 9 | 11.02 - 19.02.2025 |
   | 15.06.2026 | 8 | 16.06 - 23.06.2026 |

   Gli altri 33 periodi durano da 1 a 6 giorni.
3. **Istituti coinvolti**: tutti. In ogni periodo l'ultima data è la stessa per i 190 istituti, e anche la data successiva compare per tutti e 190. [calcolato]
4. **Letture mancate**: altri 4 buchi dello storico di Dalla Stella (23 giorni) sono letture mancate, almeno in parte, non schede ferme. Il più lungo va dal 13 al 29.11.2024: 17 giorni, con commit in 14. [calcolato]

### Fonti

- **Storico di Marco Dalla Stella**: `outputs/clean/institutes.csv` al commit `57cc1ce`, importato in `data/esterni/dalla-stella/`. Ha una riga per istituto e per data "dati aggiornati al".
- **Commit del suo repository**: <https://github.com/marcodallastella/sovraffollamento_carcerario/commits/main>, letti con l'API di GitHub il 2026-11-30.
  - Lo scraper fa un commit ogni giorno.
  - Nei giorni normali `institutes.csv` cresce di circa 190 righe, per esempio il commit `3962f2e` del 27.10.2025.
  - Nei giorni di scheda ferma il file è riscritto uguale e il file dei totali non cambia: commit `d4e19df` (5.11.2025), `d8a31e3` (15.11.2025), `f9bcdcc` (25.9.2026), `1081c3a` (5.10.2026).
- **Conferme indipendenti**:
  - **29.10-23.11.2025**: snapshot Wayback della scheda di Genova Marassi (`MII152284`) dell'[8.11.2025](https://web.archive.org/web/20251108062939/https://www.giustizia.it/giustizia/it/dettaglio_scheda.page?s=MII152284) e del [22.11.2025](https://web.archive.org/web/20251122103749/https://www.giustizia.it/giustizia/it/dettaglio_scheda.page?s=MII152284). Tutti e due dicono "dati aggiornati al 28/10/2025", con 535 posti, 0 non disponibili e 683 presenti: gli stessi valori di Dalla Stella al 28.10.2025.
  - **20.09-14.10.2026**: le letture settimanali di Riccardo Saporiti del 21.09, 28.09, 5.10 e 12.10.2026 (`data/esterni/saporiti-monitor/`) danno tutte la scheda "aggiornata al 19/09/2026", con gli stessi valori.

### Metodo ed etichetta

- **Periodi**: i giorni senza data nuova nello storico di Dalla Stella, incrociati con i giorni in cui il suo scraper ha fatto un commit. "Scheda ferma" vuol dire commit in tutti i giorni del buco. [calcolato]
- **Due periodi più lunghi**: confermati da una seconda fonte indipendente (Wayback, Saporiti). [verificata]
- **Gli altri**: dedotti solo dai commit. [calcolato]

### Robustezza

- **Alta** per i due periodi più lunghi: tre fonti concordano (storico, commit, conferma indipendente).
- **Media** per gli altri. Un commit può esserci anche se lo scraper ha letto male. I campioni guardati (file riscritto uguale) vanno nella direzione della scheda ferma, ma non sono stati controllati tutti.
- **Limite**: si vede solo la data della sezione "Capienza e presenze". Non sappiamo se nei periodi fermi le altre sezioni (personale, stanze) cambiassero.

### Controprova

- **Che cosa smentirebbe il fatto**: una copia della scheda, presa in un giorno dentro un periodo fermo, con una data "dati aggiornati al" più recente di quella ferma. Per esempio uno snapshot Wayback, ArchiveBox o una lettura di terzi.
- **Per i periodi brevi**: un errore del suo scraper in quei giorni, risolvibile chiedendo i log a Dalla Stella.

### Notiziabilità

- **Nuovo**: non risulta che sia stato notato che il Ministero lascia ferme tutte le schede per settimane [VERIFICARE in rassegna].
- **Sorprendente**:
  - due fermi di quasi un mese, a un anno di distanza, sempre in autunno: 29.10-23.11.2025 e 20.09-14.10.2026;
  - nei giorni fermi il sito mostra dati vecchi come se fossero quelli del giorno.
- **Rilevante**:
  - le schede sono la sola fonte pubblica dei posti non disponibili istituto per istituto;
  - chi le legge in un giorno fermo usa dati vecchi fino a 26 giorni senza saperlo;
  - incide anche sulle serie: un buco nello storico non è un dato mancante, è un dato fermo.

**Domande per il DAP** (diritto di replica):

- perché le schede non si aggiornano in quei periodi;
- se i dati sottostanti continuano a essere raccolti;
- se esiste uno storico interno.
