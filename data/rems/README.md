# data/rems

**Ambito**: C (REMS e misure di sicurezza detentive); un passaggio nell'inchiesta principale (§3 bis del piano).

Residenze per l'esecuzione delle misure di sicurezza (REMS). Non esiste una statistica pubblica nazionale del
Ministero della Salute [DA CERCARE]; i dati vengono dal **SMOP** (Sistema informativo per il monitoraggio del
superamento degli OPG, gestito dalla Regione Campania, usato da tutte le regioni tranne la Valle d'Aosta),
pubblicati nella **Relazione al Parlamento del Garante nazionale** (copia integrale nella release
`documenti-2026-11`, testo in `archive/text/garante-relazioni-pbz39132*.md`).

Estrazione: `scripts/estrai_rems_garante.py` (pdftotext, in locale), con il controllo che ogni colonna sommi
alla riga "Totale" della tabella. Etichetta: [verificata] (valori della fonte, totali controllati).

| File | Tabella della Relazione 2026 | Contenuto |
|---|---|---|
| `rems_2025.csv` | 57 | per REMS (30): regione, comune, capienza, ospiti, posti disponibili al 31.12.2025. Totale: 709 posti, 623 ospiti, 86 liberi |
| `lista_attesa_2025.csv` | 59, 60, 61 | per regione di competenza: persone in lista al 31.12.2025 (808: prioritari, in istituto penitenziario senza titolo, in SPDC, non prioritari, temporaneamente non inseribili…); tempi di permanenza in lista nel 2025; nuove assegnazioni, revoche, inserimenti |

La regione di ogni REMS si ricava dalla sigla di provincia (le etichette nel PDF sono centrate sul gruppo
di righe). Le note della fonte sulla qualità dei dati (Basilicata, Calabria, Liguria e Puglia "suscettibili
di variazioni") valgono anche qui. Le relazioni degli anni precedenti (2021-2025, già in archivio) hanno
tabelle simili solo in parte: vedi la serie qui sotto.

## Serie degli ospiti per regione: `ospiti_regione.csv`

Estrazione: `scripts/estrai_rems_serie.py` (pdftotext, in locale). Una riga per relazione, regione e data di
rilevazione, più la riga "Totale". Colonne: `ospiti` = somma delle 12 celle (6 fasce d'età × donne/uomini), `donne`,
`uomini`, `totale_fonte` (il totale di riga stampato nella fonte), `controllo`.

| Relazione del Garante | Tabella | Rilevazione | Ospiti | Fonte nel repository |
|---|---|---|---|---|
| 2021, volume "Mappe e dati" | 3.6 | 15.4.2021 | 588 | `garante-relazioni-pbz35157-mappe-dati` (archiviato il 2026-11-30) |
| 2022, volume "Mappe e dati" | 3.4 | 31.12.2021 | 573 (Basilicata n.d.) | `garante-relazioni-pbz35162-mappe-dati` (archiviato il 2026-11-30) |
| 2023 | 3.4 | 31.12.2022 | 587 (Basilicata n.d.) | `garante-relazioni-pbz35199` (archiviato il 2026-11-30: la raccolta automatica l'aveva scartata, testo non letto) |
| 2025 | 57 | 31.12.2025 | 623 | da `rems_2025.csv`, sommato per regione |

- **Controllo**: in ogni edizione la somma delle regioni coincide, colonna per colonna, con la riga "Totale" della fonte.
- **Incoerenze della fonte [VERIFICARE], non corrette**: nella Relazione 2021 il totale di riga stampato non coincide con la somma delle celle in 4 regioni.
  - Piemonte: celle 39, totale 24.
  - Marche: celle 24, totale 25.
  - Sardegna: celle 16, totale 17.
  - Trentino-Alto Adige: celle 8, totale 10.

  Il totale nazionale stampato è 577; la somma delle celle (e delle colonne) è 588. Si tengono entrambi i valori.
- **Buchi**:
  - la **Relazione 2024 non ha tabelle SMOP** (solo testo), quindi mancano il 31.12.2023 e il 31.12.2024 [DA CHIARIRE: chiedere al Garante];
  - le date di rilevazione non sono omogenee (15.4.2021, poi 31 dicembre);
  - la Basilicata è n.d. nel 2021-2022.
- **Altre tabelle SMOP** delle stesse relazioni (capienza per REMS, ingressi e uscite, posizione giuridica, liste d'attesa) sono nei testi in `archive/text/` [DA FARE, se servono].

