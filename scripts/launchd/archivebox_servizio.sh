#!/usr/bin/env bash
# Servizio settimanale di ArchiveBox (launchd): tutto sul disco interno, mai il repository di lavoro.
#
#   ~/Library/Application Support/carceri-italia/
#     archivebox_servizio.sh      questo script (copiato qui all'installazione)
#     carceri-italia/             clone del repository pubblico (solo lettura: fetch + reset, mai commit né push)
#     carceri-italia-redazione/   clone del privato, per gli URL della rassegna stampa
#     venv/                       Python con pyyaml, per l'elenco degli URL
#   ~/ArchiveBoxData              archivio ArchiveBox
#   ~/carceri-italia-release      terza copia dei JSON completi delle schede (copia_release_schede.py)
#
# A ogni giro: se un clone manca lo crea; poi git fetch + git reset --hard origin/main; poi
# carceri-italia/scripts/archivebox_local.sh. Niente sul volume esterno: niente permessi speciali.
# Con --prova aggiorna i cloni e stampa solo il numero di URL, senza archiviare.
#
# Quando (9.12.2026): launchd lo lancia all'avvio e ogni ora. Il giro si fa solo se manca quello dell'ultimo lunedì
# (dalle 09:00): così, se il Mac era spento il lunedì, il giro si recupera al primo avvio utile. Lo stato è in
# $BASE/ultimo_giro (data del lunedì coperto). Le schede si archiviano se uno dei lunedì saltati era tra l'1 e il 7
# del mese (decisione sulla data del lunedì, non su quella di oggi); il frammento #data degli URL resta la data
# del giro effettivo.
# Prima di partire: almeno 5 GB liberi sul disco interno e `archivebox version` funzionante; altrimenti errore nel
# log e una issue "segnale" nel privato (una al giorno per motivo; se gh non è autenticato basta il log).
set -euo pipefail

BASE="$HOME/Library/Application Support/carceri-italia"
export ARCHIVEBOX_DATA="$HOME/ArchiveBoxData"
export PATH="$BASE/venv/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/Current/bin:/usr/bin:/bin"
LOG="$HOME/Library/Logs/carceri-archivebox.log"
STATO="$BASE/ultimo_giro"
MIN_LIBERI_GB="${MIN_LIBERI_GB:-5}"  # sovrascrivibile solo per le prove
mkdir -p "$BASE"

# --- il giro è dovuto? (si decide prima di tutto, senza rete: il controllo orario deve costare niente)
lunedi_dovuto() {  # ultimo lunedì già "scattato" (lunedì dalle 09:00), AAAA-MM-GG
  python3 - <<'PY'
import datetime as dt
ora = dt.datetime.now()
l = ora.date() - dt.timedelta(days=ora.weekday())
if ora.weekday() == 0 and ora.hour < 9:
    l -= dt.timedelta(days=7)
print(l.isoformat())
PY
}
if [ ! -f "$STATO" ]; then  # prima volta col recupero: si riparte dall'ultimo giro finito nel log
  ultimo_log="$(grep -E '^=== [0-9-]+ [0-9:]+ fine$' "$LOG" 2>/dev/null | tail -1 | cut -d' ' -f2 || true)"
  if [ -n "$ultimo_log" ]; then
    python3 -c "import datetime as d,sys; x=d.date.fromisoformat(sys.argv[1]); print(x-d.timedelta(days=x.weekday()))" \
      "$ultimo_log" > "$STATO"
  fi
fi
DOVUTO="$(lunedi_dovuto)"
FATTO="$(cat "$STATO" 2>/dev/null || echo 2000-01-03)"
if [ "${1:-}" != "--prova" ] && [ -z "${GIA_AGGIORNATO:-}" ] && [[ ! "$FATTO" < "$DOVUTO" ]]; then
  exit 0  # giro dell'ultimo lunedì già fatto: niente da fare, niente nel log
fi
# schede: sì se almeno uno dei lunedì scoperti (dopo $FATTO, fino a $DOVUTO) era tra l'1 e il 7 del mese
if [ -z "${SCHEDE:-}" ]; then
  SCHEDE="$(python3 - "$FATTO" "$DOVUTO" <<'PY'
import datetime as dt, sys
a, b = (dt.date.fromisoformat(x) for x in sys.argv[1:3])
d = max(a + dt.timedelta(days=7), b - dt.timedelta(days=7 * 8))  # al più otto settimane indietro
salti = []
while d <= b:
    salti.append(d)
    d += dt.timedelta(days=7)
print("si" if any(x.day <= 7 for x in salti) else "no")
PY
)"
fi
export SCHEDE

# un solo giro alla volta (launchd non sovrappone lo stesso job, ma una prova a mano sì)
BLOCCO="$BASE/giro.lock"
if ! mkdir "$BLOCCO" 2>/dev/null; then
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') giro già in corso ($BLOCCO): esco"
  exit 0
fi
trap 'rmdir "$BLOCCO" 2>/dev/null || true' EXIT

segnala() {  # $1 = motivo breve (senza nomi né URL), $2 = dettaglio. Log sempre; issue al più una al giorno per motivo
  echo "ERRORE: $1. $2" >&2
  local chiave="$BASE/segnalato_$(echo "$1" | tr -c 'a-zA-Z0-9' '_')"
  [ "$(cat "$chiave" 2>/dev/null || true)" = "$(date +%F)" ] && return 0
  if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    gh issue create -R LucaLonga/carceri-italia-redazione --label segnale \
      --title "[segnale] ArchiveBox: $1 ($(date +%F))" \
      --body "Servizio ArchiveBox sul Mac, $(date '+%Y-%m-%d %H:%M'): $1. $2 Log: ~/Library/Logs/carceri-archivebox.log" \
      >/dev/null && echo "issue aperta nel privato" && date +%F > "$chiave" \
      || echo "issue non aperta (gh ha dato errore): basta il log"
  else
    echo "gh non disponibile o non autenticato sotto launchd: nessuna issue, solo il log"
  fi
}

echo "=== $(date '+%Y-%m-%d %H:%M:%S') servizio ArchiveBox (giro del lunedì $DOVUTO; ultimo fatto: $FATTO; schede: $SCHEDE)"

liberi_gb="$(df -Pk "$HOME" | awk 'NR==2 {print int($4 / 1048576)}')"
if [ "$liberi_gb" -lt "$MIN_LIBERI_GB" ]; then
  segnala "spazio insufficiente sul disco interno" "Liberi ${liberi_gb} GB, ne servono almeno ${MIN_LIBERI_GB}. Giro non fatto."
  exit 1
fi

aggiorna() {  # $1 = nome del repository su GitHub, $2 = cartella del clone
  if [ ! -d "$2/.git" ]; then
    git clone --quiet "https://github.com/LucaLonga/$1.git" "$2"
  fi
  git -C "$2" fetch --quiet origin main
  git -C "$2" reset --quiet --hard origin/main
  echo "$1: $(git -C "$2" log -1 --format='%h %cd' --date=short)"
}
aggiorna carceri-italia "$BASE/carceri-italia"
# il privato serve solo per l'elenco degli URL: se non si riesce ad aggiornarlo si va avanti senza
aggiorna carceri-italia-redazione "$BASE/carceri-italia-redazione" || echo "privato non aggiornato: proseguo senza"

# aggiornamento di sé: se nel clone c'è una versione diversa di questo script, la copia qui e riparte con quella
NUOVO="$BASE/carceri-italia/scripts/launchd/archivebox_servizio.sh"
if [ -z "${GIA_AGGIORNATO:-}" ] && [ -f "$NUOVO" ] && ! cmp -s "$0" "$NUOVO"; then
  cp "$NUOVO" "$BASE/archivebox_servizio.sh"
  echo "script del servizio aggiornato dal clone: riparto"
  rmdir "$BLOCCO" 2>/dev/null || true  # exec non passa dal trap: il blocco va tolto prima
  GIA_AGGIORNATO=1 exec /bin/bash "$BASE/archivebox_servizio.sh" "$@"
fi

if [ ! -x "$BASE/venv/bin/python" ]; then
  python3 -m venv "$BASE/venv"
  "$BASE/venv/bin/pip" install --quiet pyyaml
fi

# terza copia dei JSON completi delle schede (allegati della release); un errore qui non ferma ArchiveBox
if [ "${1:-}" != "--prova" ]; then
  python3 "$BASE/carceri-italia/scripts/launchd/copia_release_schede.py" \
    "$BASE/carceri-italia/data/raw/schede-trasparenza/json/indice.csv" "$ARCHIVEBOX_DATA/../carceri-italia-release" \
    || echo "copia dei JSON delle schede non completa: vedi sopra"
fi

if ! command -v archivebox >/dev/null; then
  segnala "archivebox non trovato" "Il comando archivebox non è nel PATH del servizio. Giro non fatto."
  exit 1
fi
if ! versione="$(cd "$ARCHIVEBOX_DATA" && archivebox version 2>&1)"; then
  segnala "archivebox version fallisce" "Ultime righe: $(echo "$versione" | tail -3 | tr '\n' ' ') Giro non fatto."
  exit 1
fi
"$BASE/carceri-italia/scripts/archivebox_local.sh" "${1:-}" | { [ "${1:-}" = "--prova" ] && tail -0 || cat; }
[ "${1:-}" != "--prova" ] && echo "$DOVUTO" > "$STATO"
echo "=== $(date '+%Y-%m-%d %H:%M:%S') fine"
