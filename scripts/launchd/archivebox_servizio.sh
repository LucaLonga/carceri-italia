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
set -euo pipefail

BASE="$HOME/Library/Application Support/carceri-italia"
export ARCHIVEBOX_DATA="$HOME/ArchiveBoxData"
export PATH="$BASE/venv/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/Current/bin:/usr/bin:/bin"
mkdir -p "$BASE"
echo "=== $(date '+%Y-%m-%d %H:%M:%S') servizio ArchiveBox"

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

command -v archivebox >/dev/null || { echo "archivebox non trovato nel PATH" >&2; exit 1; }
"$BASE/carceri-italia/scripts/archivebox_local.sh" "${1:-}" | { [ "${1:-}" = "--prova" ] && tail -0 || cat; }
echo "=== $(date '+%Y-%m-%d %H:%M:%S') fine"
