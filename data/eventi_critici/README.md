# data/eventi_critici

**Ambito**: A (carceri per adulti); le sezioni A.T.S.M. sono articolazioni per la salute mentale dentro gli istituti, non REMS (C).

Eventi critici, morti e sanità in carcere: **solo aggregati** (per istituto, regione o nazionali). I dati
individuali, dove esistono (dossier, articoli), stanno solo nel repository privato del progetto.
Dove le fonti non coincidono si riportano tutti i valori, senza sceglierne uno (`confronto_fonti.csv`).

## Fonti

| Fonte | Che cosa dà | Livello | Dove |
|---|---|---|---|
| Ministero della Giustizia, DAP: "Eventi critici negli istituti penitenziari - Anni 1992-2025" | suicidi e decessi per cause naturali (valori assoluti e ogni 10.000), presenza media | nazionale, annuale | `data/serie/eventi_critici.csv` |
| Garante nazionale, Relazione al Parlamento 2026 (dati 2025) | principali eventi critici 2019-2025 (aggressioni, autolesionismo, decessi, suicidi, tentati suicidi, proteste, invii in ospedale, sanzioni…); primi 25 istituti per invii urgenti in ospedale; sezioni S.A.I. e A.T.S.M. per istituto | nazionale; **istituto** | qui (`scripts/estrai_eventi_garante.py`) |
| Garante nazionale, report sui decessi in carcere (primi otto mesi 2026) | decessi per causa | nazionale [VERIFICARE se anche per istituto] | rassegna pubblica, release `documenti-2026-11` [DA FARE: estrarre] |
| Antigone, Osservatorio | autolesionismi, suicidi, tentati suicidi, morti per altre cause, isolamento nell'anno precedente la visita | **istituto**, per visita | `data/antigone/eventi_critici.csv` |
| Ristretti Orizzonti, dossier "Morire di carcere" | elenco nominativo dei morti | individuale | **non raccolto nel pubblico**; eventuale uso solo nel privato e solo come conteggi [DA DECIDERE] |

## File

| File | Contenuto | Controlli |
|---|---|---|
| `garante_eventi_nazionali.csv` | Tabella 34: 19 voci × 2019-2025, formato lungo | la somma degli eventi coincide con "Totale tendenza annuale" in tutti gli anni; invii in ospedale 2025 = Tabella 29 (14.762) |
| `garante_invii_ospedale_2025.csv` | Tabella 30: i 25 istituti con più invii urgenti in ospedale nel 2025, con `codice_dap` | 25 righe, tutte abbinate |
| `garante_sezioni_sai_2025.csv` | Tabella 31: istituti con sezioni di assistenza intensificata e posti | somma = totale della fonte (601 posti) |
| `garante_sezioni_atsm_2025.csv` | Tabella 32: istituti con articolazioni per la salute mentale, posti, chiusure temporanee | la fonte non dà un totale (32 istituti, 421 posti) |
| `eventi_critici_da_verificare.csv` | celle dubbie: un refuso (Canta/Santa Maria Capua Vetere), Roma Rebibbia N.C. ripetuto con due valori (286 e 211), il totale mancante della Tabella 32 | |
| `confronto_fonti.csv` | stessa grandezza da fonti diverse, una accanto all'altra (suicidi, decessi, presenza media, 2019-2025), con nota "fonti concordi" o "fonti diverse" | |

**Suicidi, Ministero contro Garante**: le due fonti coincidono solo nel 2022 (84). Negli altri anni il Garante
conta da 1 a 2 suicidi in più (2024: 83 il Ministero, 84 il Garante; 2025: 74 e 76) [DA CHIARIRE: date di
rilevazione, definizioni, decessi dopo il ricovero]. Per i decessi le definizioni sono diverse (cause naturali
contro tutti i decessi): il confronto è indicativo.

Etichetta: [verificata] i valori come pubblicati; [calcolato] gli abbinamenti ai codici DAP.
