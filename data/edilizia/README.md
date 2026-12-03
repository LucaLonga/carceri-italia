# data/edilizia

**Ambito**: A (carceri per adulti), con le righe della giustizia minorile (DGMC) nella sintesi.

Piano di edilizia penitenziaria 2025-2027, **aggiornamento "May 2026"**, dagli allegati 1 e 2 della risposta del Governo italiano al CPT: **CPT/Inf (2026) 44**.

- **Documento**: copia integrale nella release `documenti-2026-12` (id `cpt-inf-2026-44`, sha256 in `archive/manifest.csv`), testo in `archive/text/cpt-inf-2026-44*.md`. Il documento è in inglese: i nomi degli istituti restano come nella fonte, refusi compresi.
- **Estrazione**: `scripts/estrai_edilizia_cpt.py` (pdftotext). Codice DAP con `scripts/istituti_nel_testo.py`, poi `abbinamento_manuale.csv`. Tutte le righe sono abbinate.

| File | Pagine del PDF | Contenuto |
|---|---|---|
| `piano_sintesi.csv` | 58 ("Total recap") | per ente attuatore (DAP, DGMC, MIT, CS = Commissario straordinario): posti consegnati (ott. 2022 - dic. 2024, 2025, 1° trimestre 2026, totale ott. 2022 - mar. 2026) e posti del piano 2025-2027 (2025, 2026 aggiornato, 2027, totale). "Totale" è la riga della fonte |
| `piano_interventi.csv` | 52-56 | un intervento per riga, per linea del Commissario: 1 progetti DAP, 2 moduli, 2 padiglioni, 3 manutenzione straordinaria (prima parte), 5 progetti MIT. Colonne: priorità, istituto, posti, gara, progettazione, inizio e fine lavori (date come nella fonte) |
| `posti_da_recuperare.csv` | 59-60 (allegato 2) | per azione: istituto, intervento, posti |
| `controlli.csv` | | ogni controllo dei totali e il suo esito |

## Controlli (42; 41 tornano)

- Sintesi: per ogni colonna, la somma degli enti è uguale alla riga del totale. Per ogni ente, i consegnati dei tre periodi danno il totale e gli anni del piano danno il 2025-2027.
- Linee: la somma degli interventi è uguale al "Total", i "Sub-Total" (prioritari e non prioritari) tornano, e il "Total" è uguale ai posti nell'intestazione della tabella.
- Allegato 2: le somme per azione sono uguali ai "Sub total" e ai "Total".
- **Non torna [VERIFICARE], incoerenza della fonte**: la linea 3 (manutenzione straordinaria) ha 1.917 posti nell'intestazione della tabella, ma 313 nella tabella (14 interventi). Il testo sotto parla di altri 31 interventi per 776 posti, per 1.089 in tutto. Né 313 né 1.089 coincidono con 1.917.

## Note dalla fonte

- I **508 posti "recuperati" dal DAP** nel 1° trimestre 2026 (p. 50) sono, secondo la stessa fonte, "the net balance between the places recovered through maintenance works and the places unavailable during the same period, mainly due to malicious destructions". È un saldo, non posti nuovi.
- **Linea 1**: Nuoro e Grosseto sono esclusi ("not consistent with the Program, due to times and costs"), con 242 posti in meno (da 808 a 566).
- **Linee 2 (moduli e padiglioni)**: i non prioritari dipendono dalla copertura finanziaria ("See note").
- **p. 58**: "Since the approval of the Plan by the Council of Ministers (July 2025) until today, the prison population increased by about 2,000 units".
- Nella colonna `intervento` dell'allegato 2 le descrizioni su due righe sono troncate alla prima, per esempio "Regulatory compliance for the".

Etichetta: [verificata] (valori come pubblicati), con il controllo dei totali.
