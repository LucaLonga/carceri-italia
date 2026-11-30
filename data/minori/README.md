# data/minori

**Ambito**: D (minori: istituti penali per i minorenni e servizi della giustizia minorile). Solo archivio e
serie, nessuna analisi.

Fonte: Ministero della Giustizia, **Dipartimento per la giustizia minorile e di comunità (DGMC)**, Sezione
statistica, pagina [statistiche › minorenni](https://www.giustizia.it/giustizia/page/it/statistiche?selectedNode=0_6).
Raccolta: `scripts/fetch_dgmc_minori.py`, workflow `dgmc` il 5 e il 20 di ogni mese (le edizioni sono quindicinali) e a mano.

## Che cosa si raccoglie

Della pagina si prendono solo le voci dell'**area penale**. Si escludono adozioni, sottrazione internazionale,
tutela civile e Autorità centrali.

- **"Minorenni e giovani adulti in carico ai Servizi minorili"**: edizioni quindicinali, circa 30 pagine. Sono dati provvisori fino alla convalida semestrale.
- **Flussi annuali** di istituti penali per i minorenni (IPM), centri di prima accoglienza (CPA), comunità, uffici di servizio sociale (USSM) e centri diurni.
- **Report semestrali**, fino al 2020.

Ogni PDF:

- va nella release `documenti-AAAA-MM`, con sha256 in `archive/manifest.csv`;
- il suo testo va in `archive/text/dgmc-minori-*.md`;
- un PDF già nel manifest non si riscarica;
- una pagina già vista non si riapre.

## File

| File | Contenuto |
|---|---|
| `inventario_dgmc_minori.csv` | voci dell'area penale: data, tipo (quindicinale, annuale, semestrale), titolo, pagina, PDF |
| `servizi_presenti.csv` | da ogni edizione quindicinale: presenti nei servizi residenziali (CPA, IPM, comunità ministeriali, comunità private, totale) per sesso, alla data dell'edizione |
| `ipm_sede.csv` | da ogni edizione quindicinale: ingressi e presenze negli IPM **per sede**. Colonne: ingressi stabili, trasferimenti da altro IPM, totale ingressi, presenza media giornaliera, presenti alla data. `controllo` dice se la somma delle sedi coincide con la riga "Totale" |

- **Ingressi e presenza media** sono cumulati dall'inizio dell'anno fino alla data dell'edizione.
- **Note della fonte**: per esempio "Dal 23.2.2026 è stata sospesa l'attività dell'IPM di Treviso ed è stato attivato l'IPM di Rovigo" (edizione del 31.10.2026). Si leggono nel testo in `archive/text/`.
- **Tabelle dei flussi annuali**: restano solo come testo [DA FARE, se servono].

Etichetta: [verificata] (valori come pubblicati), con il controllo dei totali.

## Il vuoto

**Il DGMC non pubblica la capienza degli IPM**: non c'è né nei report quindicinali né nei flussi annuali. Le capienze note vengono da altre fonti (`sources.yml`):

- l'Osservatorio minori del Garante nazionale: capienze DGMC al 31.03.2025;
- la risposta all'interrogazione 4-06110 del 18.11.2025: L'Aquila, Lecce, Rovigo;
- le schede di Antigone su ragazzidentro.it: capienze rilevate nelle visite.

Riferimento esterno, non importato: Riccardo Saporiti, [carceri-minorili](https://github.com/sapomnia/carceri-minorili).
