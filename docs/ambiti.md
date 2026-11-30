# Ambiti A-E: perimetro della raccolta

Dal 2026-11-30 la raccolta copre cinque ambiti, secondo il §3 bis "Perimetro e ciclo" del piano: **raccogliere
tutto da subito, raccontare una cosa alla volta**.

- **A** è l'inchiesta principale (primavera 2027).
- **B** sta dentro l'inchiesta principale (domanda 15).
- **C** è un passaggio dell'inchiesta principale, con un episodio possibile.
- **D** ed **E**: per ora solo archivio, serie e sorveglianza. L'analisi arriva negli episodi del ciclo dopo la primavera; E possibilmente con giuristi e associazioni che ci lavorano già [DA DECIDERE].

| Ambito | Che cosa | Fonti principali | Raccolta | Sorveglianza (privato) |
|---|---|---|---|---|
| **A** | carceri per adulti | DAP (schede, tabelle mensili), Antigone, Garante, documenti ufficiali | workflow `raccolta`, `documenti`, `antigone` | quasi tutta la watchlist |
| **B** | fuori dal carcere: misure alternative, detenzione domiciliare, pene sostitutive | DGMC: UEPE, dati SIEPE | `scripts/fetch_uepe.py`, workflow `dgmc` (5 e 20 del mese) → `data/serie/uepe_*.csv` | `dgmc-uepe-statistiche` |
| **C** | REMS, misure di sicurezza detentive | Garante: Relazione al Parlamento (dati SMOP), rapporti di visita alle REMS | relazioni e rapporti con `documenti_ufficiali.py`; tabelle a mano con `estrai_rems_garante.py` → `data/rems/` | `garante-relazioni`, `garante-rapporti` |
| **D** | minori: IPM, CPA, comunità, USSM | DGMC servizi minorili; Osservatorio minori del Garante; Antigone (ragazzidentro.it) | `scripts/fetch_dgmc_minori.py`, workflow `dgmc` (5 e 20 del mese, come le edizioni quindicinali) → `data/minori/` | `dgmc-minori-statistiche` |
| **E** | persone migranti trattenute: CPR, hotspot, centri di frontiera, Albania (Gjadër), locali idonei nelle questure | Garante: relazioni, rapporti di visita ai CPR, FAMI; Ministero dell'Interno | documenti ufficiali (`garante-rapporti`, `garante-fami`); cruscotto sbarchi ogni lunedì (`interno-cruscotto-sbarchi`); Gjadër in `docs/schede/gjader.md` | `garante-*`, `interno-centri-immigrazione`, SOS Patto (`sospatto-*`, solo privato) |

## Dove si legge l'ambito

- **Le fonti** lo dichiarano:
  - `sources.yml`: campo `ambito`, e `elenco_pubblico` per le fonti fuori da A;
  - `archive/elenchi_ufficiali.yml`;
  - la watchlist del privato.
- **Ogni riga di rassegna** lo ha nella colonna `ambito`:
  - pubblica: `data/rassegna/documenti.csv`;
  - privata: `rassegna/stampa.csv` e `parlamento.csv`.

  Si calcola dal testo con `scripts/ambito.py`.
  - Per i documenti lunghi un ambito entra con almeno 3 parole chiave, e almeno il 5% di quelle dell'ambito più citato.
  - Per gli articoli basta una parola chiave.
  - Le liste B-E sono strette di proposito: "IPM", non "minori"; "CPR", non "migranti".
- **I README dei dataset** lo dichiarano nella prima riga.

Un documento ufficiale è pertinente se ha almeno 3 parole chiave in uno qualunque degli ambiti, non più solo
sul carcere per adulti. Lo stesso vale per gli articoli delle testate con filtro.

## Vuoti noti, fuori da A

- **D**: il DGMC non pubblica la capienza degli IPM.
- **C**: i dati SMOP non hanno una pubblicazione propria: stanno solo nelle tabelle della Relazione del Garante. Il Ministero della Salute non ha una statistica nazionale pubblica [DA CERCARE].
- **E**:
  - Ministero dell'Interno:
    - la pagina dei centri elenca le città sede di CPR (9), senza capienze e senza Gjadër;
    - il cruscotto giornaliero degli sbarchi tiene solo l'ultimo PDF, senza archivio pubblico: dal 30.11.2026 ne salviamo una copia ogni lunedì;
    - decreti e comunicazioni sui posti non hanno un elenco dedicato.
  - CPR (capienza, transitati, rimpatriati) e locali idonei: i dati stanno solo nelle tabelle della Relazione del Garante, con fonte il Dipartimento libertà civili e immigrazione.

## Estrazioni rimandate

- **E · CPR e locali idonei** (decisione del 2026-11-30): le tabelle del Garante su CPR (capienza, transitati, rimpatriati, permanenza) e su locali idonei e camere di sicurezza stanno nelle Relazioni al Parlamento (fonte Dipartimento libertà civili e immigrazione). Sono annotate qui e si estraggono **dopo la primavera 2027**, con l'episodio sull'ambito E. I documenti sono già in archivio.
- **C · REMS**: la serie degli ospiti per regione è in `data/rems/ospiti_regione.csv` (rilevazioni del 15.4.2021, 31.12.2021, 31.12.2022, 31.12.2025). La Relazione 2024 non ha tabelle SMOP.

## Costo stimato in più, all'anno

Le stime usano le dimensioni misurate il 2026-11-30 (manifest, testi, durate dei workflow degli ultimi giorni).

Ci sono anche tre costi una tantum:

- arretrato dei PDF minorili, scaricato il 2026-11-30: 91 PDF (dal 2020), 65,6 MB nella release, 6,8 MB di testo in git;
- arretrato del Garante, scaricato il 2026-11-30: 6 rapporti di visita (35,8 MB: sono **scansioni**, circa 6 MB l'una e senza testo) e 9 rapporti FAMI (17,1 MB);
- circa un'ora di macchina in locale.

| Voce | B | C+E | D | Totale |
|---|---|---|---|---|
| Documenti nuovi all'anno | circa 17 PDF (quindicinali e annuali UEPE, 0,64 MB in media) | circa 10-15 rapporti di visita (scansioni, circa 6 MB l'uno) e 2-3 rapporti FAMI (circa 2 MB) [stima sul ritmo del 2026] | circa 24 quindicinali (0,7 MB) + 5 flussi annuali (circa 2 MB) | circa 60 |
| **Release** (copie integrali) | circa 11 MB | circa 65-95 MB | circa 30 MB | **circa 110-140 MB l'anno** |
| **Repository** (testi in `archive/text/`, tabelle, inventari) | circa 0,7 MB | circa 0,3 MB (le scansioni non hanno testo) | circa 2,2 MB testo + 0,1 MB tabelle | **circa 3,5 MB l'anno**, sotto la regola di 1 MB per file |
| **Repository privato** (copie dei testi delle pagine sorvegliate, stati) | 7 pagine nuove: poche decine di cambi l'anno × 5-50 KB | | | **meno di 2 MB l'anno** |
| **ArchiveBox** (in locale) | stesse copie della release + pagine | | | **circa 120-160 MB l'anno** |
| **Minuti di Actions**, pubblico | workflow `dgmc`: due esecuzioni al mese, circa 6-10 minuti | `documenti`: due elenchi in più, circa 10 s al giorno | (in `dgmc`) | **circa 200 minuti l'anno**, gratuiti nei repository pubblici |
| **Minuti di Actions**, privato | 5 fonti settimanali in più, circa 1 minuto a settimana | | | **circa 50 minuti l'anno**, su una base di circa 280 minuti al mese (sorveglianza giornaliera e settimanale), dentro i 2.000 minuti al mese del piano gratuito |

Le richieste in più al Ministero della Giustizia sono qualche decina al mese con il workflow `dgmc`: le pagine dei due inventari (minori, una decina; UEPE, fino a 30) e le voci nuove. Le pagine già viste non si riaprono, i PDF già archiviati non si riscaricano, le tabelle si leggono solo dalle edizioni nuove.
