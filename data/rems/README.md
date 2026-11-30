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
tabelle simili [DA FARE: estrarre le stesse tabelle per avere una serie].
