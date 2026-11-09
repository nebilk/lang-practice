#!/usr/bin/env bash
# dev.sh — LinguaLab geliştirme servisleri
#
#   ./dev.sh            # hepsini ayağa kaldır (zaten açık olanı atlar)
#   ./dev.sh up         # aynısı
#   ./dev.sh down       # bu script'in başlattıklarını durdur
#   ./dev.sh status     # port durumu
#   ./dev.sh logs [ad]  # log izle (ad: ollama | voicestudio | app)
#   ./dev.sh restart    # yeniden başlat
#   ./dev.sh open       # tarayıcıda aç
#
# Servisler:
#   ollama       :11434  (sohbet / /chat)
#   voicestudio  :3900   (Ses Stüdyosu)
#   app.py       :8010   (LinguaLab arayüzü)
#
# Atlama: SKIP_OLLAMA=1 ./dev.sh | SKIP_VS=1 ./dev.sh | VS_OFFLINE=1 ./dev.sh

set -uo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STATE="${TMPDIR:-/tmp}"
STATE="${STATE%/}/lang-practice-dev"
LOGS="$STATE/logs"
PIDS="$STATE/pids"
mkdir -p "$LOGS" "$PIDS"

# lang-practice kendi venv'ine sahip değilse python-playground venv'ini kullan.
PY="$DIR/.venv/bin/python"
if [ ! -x "$PY" ]; then
  PY="$DIR/../python-playground/.venv/bin/python"
fi
[ -x "$PY" ] || PY="$(command -v python3)"

APP_PORT="${PORT:-8010}"
APP_URL="http://127.0.0.1:$APP_PORT/"

ok()   { printf '  \033[32m✓\033[0m %s\n' "$*"; }
warn() { printf '  \033[33m!\033[0m %s\n' "$*"; }
err()  { printf '  \033[31m✗\033[0m %s\n' "$*"; }

port_open() { lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1; }

# port açılana kadar bekle (saniye)
wait_port() {
  local port=$1 secs=${2:-40} i=0
  while [ "$i" -lt $((secs * 2)) ]; do
    port_open "$port" && return 0
    sleep 0.5; i=$((i + 1))
  done
  return 1
}

start_bg() { # start_bg <ad> <komut...>
  local name=$1; shift
  nohup "$@" >"$LOGS/$name.log" 2>&1 &
  echo $! >"$PIDS/$name.pid"
}

stop_name() { # stop_name <ad>
  local f="$PIDS/$1.pid"
  [ -f "$f" ] || return 0
  local pid; pid=$(cat "$f")
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null
    for _ in 1 2 3 4 5 6 7 8 9 10; do kill -0 "$pid" 2>/dev/null || break; sleep 0.2; done
    kill -9 "$pid" 2>/dev/null
    ok "$1 durduruldu (pid $pid)"
  fi
  rm -f "$f"
}

up_ollama() {
  [ "${SKIP_OLLAMA:-0}" = "1" ] && { warn "ollama atlandı (SKIP_OLLAMA=1)"; return; }
  if port_open 11434; then ok "ollama :11434 zaten açık"; return; fi
  if command -v ollama >/dev/null 2>&1; then
    start_bg ollama ollama serve
  else
    open -a Ollama
  fi
  if wait_port 11434 30; then ok "ollama :11434"; else err "ollama açılmadı → $LOGS/ollama.log"; fi
}

up_vs() {
  [ "${SKIP_VS:-0}" = "1" ] && { warn "voicestudio atlandı (SKIP_VS=1)"; return; }
  if port_open 3900; then ok "voicestudio :3900 zaten açık"; return; fi
  if [ ! -x "$DIR/voicestudio-backend.sh" ]; then err "voicestudio-backend.sh yok"; return; fi
  start_bg voicestudio "$DIR/voicestudio-backend.sh"
  if wait_port 3900 90; then ok "voicestudio :3900"
  else warn "voicestudio henüz hazır değil (model yüklüyor olabilir) → $LOGS/voicestudio.log"; fi
}

up_app() {
  if port_open "$APP_PORT"; then ok "app :$APP_PORT zaten açık"; return; fi
  ( cd "$DIR" && PORT="$APP_PORT" start_bg app "$PY" app.py )
  if wait_port "$APP_PORT" 20; then ok "app :$APP_PORT"; else err "app açılmadı → $LOGS/app.log"; fi
}

cmd_up() {
  echo "LinguaLab dev stack"
  up_ollama
  up_vs
  up_app
  echo
  echo "  LinguaLab     : $APP_URL"
  LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || true)"
  if [ -n "$LAN_IP" ]; then
    echo "  Aynı ağ      : http://$LAN_IP:$APP_PORT/"
  fi
  echo "  loglar        : $LOGS"
}

cmd_down() {
  echo "LinguaLab dev stack kapatılıyor"
  stop_name app
  stop_name voicestudio
  stop_name ollama
  # script dışından açılmış olabilecekler için port temizliği
  for p in "$APP_PORT" 3900; do
    if port_open "$p"; then
      pids=$(lsof -nP -tiTCP:"$p" -sTCP:LISTEN)
      [ -n "$pids" ] && kill $pids 2>/dev/null && ok "port $p kapatıldı"
    fi
  done
}

cmd_status() {
  echo "LinguaLab dev stack"
  for entry in "ollama:11434" "voicestudio:3900" "app:$APP_PORT"; do
    name=${entry%%:*}; port=${entry##*:}
    if port_open "$port"; then ok "$name :$port"; else err "$name :$port kapalı"; fi
  done
}

cmd_logs() {
  local name=${1:-app}
  local f="$LOGS/$name.log"
  [ -f "$f" ] || { err "log yok: $f"; exit 1; }
  tail -n 50 -f "$f"
}

cmd_open() {
  open "$APP_URL"
}

case "${1:-up}" in
  up)      cmd_up ;;
  down)    cmd_down ;;
  status)  cmd_status ;;
  logs)    cmd_logs "${2:-app}" ;;
  restart) cmd_down; cmd_up ;;
  open)    cmd_open ;;
  *) echo "kullanım: $0 [up|down|status|logs [ollama|voicestudio|app]|restart|open]"; exit 1 ;;
esac
