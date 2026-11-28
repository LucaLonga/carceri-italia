# scripts/launchd

Lavori pianificati sul Mac con `launchd`. **Nessuno è installato in automatico**: si installano a mano,
uno per uno, solo se servono.

Attenzione: launchd non può leggere il volume esterno `other-eyes` (protezione privacy di macOS). Il servizio
ArchiveBox per questo gira da cloni sul disco interno; il plist della raccolta punta ancora al volume
esterno e, se servisse, va riscritto allo stesso modo [DA FARE solo se si usa]. Se il volume `other-eyes` non è montato all'ora prevista, il lavoro
fallisce e lo si vede nel log. Se il Mac dorme, `launchd` esegue il lavoro al risveglio.

## Raccolta (`it.lucalonga.carceri.raccolta.plist`)

Alternativa a `.github/workflows/raccolta.yml`, da usare **solo se i server di GitHub non raggiungono
giustizia.it** (il workflow si ferma al passo "giustizia.it raggiungibile?"). Esegue
`scripts/raccolta_locale.sh auto`: lunedì le schede trasparenza, il giorno 12 le tabelle mensili e
l'archivio delle fonti; poi commit e push su `main` con lo stesso messaggio del workflow.

Prima, una volta:

```bash
cd /Volumes/other-eyes/Carceri-2.0/carceri-italia
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./scripts/raccolta_locale.sh schede      # prova a mano: deve finire con un commit o "Nessun cambiamento."
```

Installazione:

```bash
cp scripts/launchd/it.lucalonga.carceri.raccolta.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/it.lucalonga.carceri.raccolta.plist
launchctl kickstart gui/$(id -u)/it.lucalonga.carceri.raccolta   # prova subito ("oggi niente da raccogliere" fuori calendario)
tail -f ~/Library/Logs/carceri-raccolta.log
```

Disinstallazione:

```bash
launchctl bootout gui/$(id -u)/it.lucalonga.carceri.raccolta
rm ~/Library/LaunchAgents/it.lucalonga.carceri.raccolta.plist
```

Se si usa la raccolta sul Mac, conviene togliere il calendario da `raccolta.yml` per non avere due
raccolte (lasciando `workflow_dispatch`). Il push usa le credenziali git del Mac (portachiavi o `gh auth`).

## ArchiveBox (`it.lucalonga.carceri.archivebox.plist`)

Terza copia delle fonti, ogni lunedì alle 09:00. **Non tocca mai il repository di lavoro** e gira tutto sul
disco interno, quindi non servono permessi speciali né "Accesso completo al disco" (launchd non può leggere
il volume esterno: "Operation not permitted", errore 126).

```
~/Library/Application Support/carceri-italia/
  archivebox_servizio.sh        copia di scripts/launchd/archivebox_servizio.sh (la esegue il plist)
  carceri-italia/               clone del pubblico: a ogni giro git fetch + git reset --hard origin/main
  carceri-italia-redazione/     clone del privato, per gli URL della rassegna stampa (stesso trattamento)
  venv/                         Python con pyyaml
~/ArchiveBoxData                archivio ArchiveBox
~/carceri-italia-release         terza copia dei JSON completi delle schede, dalla release (sha256 verificata)
~/Library/Logs/carceri-archivebox.log
```

I cloni si creano da soli al primo giro; nei cloni mai commit né push. Lo script lancia
`carceri-italia/scripts/archivebox_local.sh` del clone: fonti di `sources.yml` e le 190 schede (copia datata
a ogni giro), `archive/extra_urls.txt`, la rassegna pubblica e quella stampa del privato (una copia sola).
Prima di ArchiveBox, `copia_release_schede.py` scarica dalla release, senza autenticazione, i JSON completi
delle schede elencati in `data/raw/schede-trasparenza/json/indice.csv` che non ha ancora, verificando la
sha256 (circa 25 MB l'anno). Con `--prova` aggiorna i cloni e conta gli URL senza archiviare.

### Che cosa si archivia e quanto spesso (decisione del 2026-11-28)

| URL | Quando | |
|---|---|---|
| fonti di `sources.yml` (13 pagine) | ogni lunedì, copia datata | |
| 190 schede trasparenza | solo nei giri dei primi sette giorni del mese (il primo lunedì), copia datata | |
| documenti (`extra_urls.txt`, rassegna pubblica) e articoli (rassegna del privato) | una volta sola | |
| prova a vuoto del 30.11.2026 | 74 URL: 13 copie datate, 61 già in archivio (saltati) | |
| prova a vuoto del 7.12.2026 | 264 URL: 203 copie datate (13 + 190 schede) | |

`SCHEDE=si|no|auto` e `OGGI=AAAA-MM-GG` in `archivebox_local.sh` forzano o simulano (per le prove).

**Formati** (impostati con `archivebox config --set …_ENABLED=False` in `~/ArchiveBoxData/ArchiveBox.conf`;
la configurazione precedente è in `ArchiveBox.conf.prima-del-2026-11-28`):
- tenuti: WACZ (`ARCHIVEWEBPAGE`), `PDF`, `SCREENSHOT`, un solo testo estratto (`READABILITY`), `FAVICON`,
  `SSLCERTS`, `HASHES`, `TITLE`; per funzionare restano `CHROME`, `STATICFILE` (i PDF), `HEADERS`, `REDIRECTS`,
  `DNS`, `LITEPARSE` (testo dei PDF, pochi KB);
- spenti: `RESPONSES`, `SINGLEFILE`, `WGET`, `CHROME_MHTML`, `DOM`, `MERCURY`, `DEFUDDLE`, `TRAFILATURA`,
  `HTMLTOTEXT`, `ACCESSIBILITY`, `SEO`, `CONSOLELOG`, `CHROME_SCREENCAST`, `PARSE_HTML_URLS`,
  `PARSE_DOM_OUTLINKS`, `MOBILESIZE`, e `ARCHIVEDOTORG` (spento il 2026-11-28: mandava ogni URL alla Wayback
  Machine a ogni giro, doppione degli snapshot che chiedono già `archive_sources.py`, `documenti_ufficiali.py`
  e la sorveglianza, con le chiavi e le pause giuste).

Il primo giro (28.11.2026, 264 URL) occupava 5,3 GB con tutti i formati. Con i formati tenuti, misurati sullo
stesso giro: 2,9 MB per scheda, 4,5 MB per pagina, 2,1 MB per PDF. Stima con la nuova frequenza: circa
**11 GB all'anno** (schede 6,7; pagine settimanali 3,0; documenti e articoli nuovi circa 1,2).

Lo script si aggiorna da solo: a ogni giro, se nel clone c'è una versione diversa, la copia in
Application Support e riparte con quella. L'installazione si fa una volta:

```bash
mkdir -p ~/Library/Application\ Support/carceri-italia
cp scripts/launchd/archivebox_servizio.sh ~/Library/Application\ Support/carceri-italia/
cp scripts/launchd/it.lucalonga.carceri.archivebox.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/it.lucalonga.carceri.archivebox.plist
launchctl kickstart gui/$(id -u)/it.lucalonga.carceri.archivebox
tail -f ~/Library/Logs/carceri-archivebox.log
```

Disinstallazione:

```bash
launchctl bootout gui/$(id -u)/it.lucalonga.carceri.archivebox
rm ~/Library/LaunchAgents/it.lucalonga.carceri.archivebox.plist
```
