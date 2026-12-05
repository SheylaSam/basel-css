#!/usr/bin/env bash
# SSH-Tunnel vom Mac zum Inferenzserver von Apertus CSS V2 auf CSCS Clariden.
#
#   scripts/clariden_tunnel.sh --job <ID>      # lokal 127.0.0.1:18800 -> Node:8000
#   scripts/clariden_tunnel.sh --job <ID> --check   # nur prüfen, keinen Tunnel öffnen
#   scripts/clariden_tunnel.sh --job <ID> --local-port 18801 --remote-port 8000 --host clariden
#
# Was das Skript tut:
#   1. fragt den bestehenden Slurm-Job ab (squeue, nur lesen) und ermittelt den Compute-Node,
#   2. prüft, ob SSH zum Node über den Login-Node erlaubt ist (ProxyJump, nur bei laufendem eigenem Job),
#   3. öffnet den Tunnel auf 127.0.0.1 des Macs zum 127.0.0.1 des Nodes,
#   4. prüft /health über den Tunnel und bleibt im Vordergrund (Ctrl+C schliesst ihn).
#
# Was es nie tut: Jobs starten, ändern oder abbrechen; Schlüssel oder Tokens lesen;
# Host-Key-Prüfung abschalten; Ports öffentlich binden (lokal nur 127.0.0.1).
# Es nutzt die vorhandene SSH-Konfiguration (Alias «clariden», Zertifikat aus deiner Sitzung).
set -euo pipefail

JOB=""
HOST=clariden
LOCAL_PORT=18800
REMOTE_PORT=8000
CHECK_ONLY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --job) JOB="$2"; shift 2 ;;
    --host) HOST="$2"; shift 2 ;;
    --local-port) LOCAL_PORT="$2"; shift 2 ;;
    --remote-port) REMOTE_PORT="$2"; shift 2 ;;
    --check) CHECK_ONLY=1; shift ;;
    -h|--help) sed -n '2,19p' "$0"; exit 0 ;;
    *) echo "Unbekanntes Argument: $1 (siehe --help)" >&2; exit 64 ;;
  esac
done

[ -n "$JOB" ] || { echo "Bitte die Job-Nummer angeben: --job <ID> (squeue --me auf Clariden)." >&2; exit 64; }
for value in "$JOB" "$LOCAL_PORT" "$REMOTE_PORT"; do
  case "$value" in ''|*[!0-9]*) echo "Job und Ports müssen Zahlen sein." >&2; exit 64 ;; esac
done
# Host nur als SSH-Alias oder Name, nie als Option («-oProxyCommand=…»).
case "$HOST" in ''|-*|*[!A-Za-z0-9._-]*) echo "Ungültiger --host: nur Buchstaben, Ziffern, . _ - und kein führendes -." >&2; exit 64 ;; esac

say() { printf '[tunnel] %s\n' "$*"; }
fail() { printf '[tunnel] FEHLER: %s\n' "$*" >&2; exit "${2:-1}"; }
health() { curl -sf --max-time 5 "http://127.0.0.1:${LOCAL_PORT}/health" >/dev/null 2>&1; }

command -v ssh >/dev/null || fail "ssh fehlt."
command -v curl >/dev/null || fail "curl fehlt."
command -v lsof >/dev/null || fail "lsof fehlt (braucht es für die Prüfung des lokalen Ports)."
# Prüfaufrufe nie interaktiv: Fragt SSH nach Passwort oder unbekanntem Host-Key, schlägt die Prüfung
# sichtbar fehl, statt unsichtbar zu warten. Host-Keys einmal von Hand bestätigen: ssh <host>.
probe() { ssh -o BatchMode=yes -o ConnectTimeout=15 "$@"; }

# Läuft schon ein Tunnel auf dem Port und antwortet der Server, ist nichts zu tun.
if lsof -nP -iTCP:"$LOCAL_PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  if health; then
    say "Auf 127.0.0.1:${LOCAL_PORT} antwortet V2 bereits (/health ok). Nichts zu tun."
    exit 0
  fi
  fail "Port ${LOCAL_PORT} ist lokal belegt, aber /health antwortet nicht. Anderen Port wählen: --local-port 18801" 3
fi

say "Frage Job ${JOB} auf ${HOST} ab …"
if ! info=$(probe "$HOST" "squeue -j ${JOB} -h -o '%T %N'" 2>/dev/null); then
  fail "SSH zu ${HOST} fehlgeschlagen (ohne Rückfrage). Zertifikat abgelaufen, nicht geladen oder Host-Key unbekannt? Zuerst «ssh ${HOST}» von Hand testen." 2
fi
state=$(printf '%s' "$info" | awk 'NR==1{print $1}')
nodes=$(printf '%s' "$info" | awk 'NR==1{print $2}')
[ -n "$state" ] || fail "Job ${JOB} steht nicht mehr in der Warteschlange (beendet?). Das Skript startet keinen neuen Job." 4
if [ "$state" != "RUNNING" ]; then
  fail "Job ${JOB} ist ${state}, noch kein Compute-Node zugeteilt. Später erneut versuchen." 4
fi
# Ausgabe von squeue prüfen, bevor sie in einen Fernbefehl kommt (z.B. nid[001-002],nid005).
case "$nodes" in ''|*[!A-Za-z0-9,\[\]-]*) fail "Unerwartete Node-Liste: ${nodes}" 4 ;; esac
node=$(probe "$HOST" "scontrol show hostnames '${nodes}' | head -n 1" 2>/dev/null || true)
[ -n "$node" ] || fail "Compute-Node aus «${nodes}» nicht ermittelbar." 4
case "$node" in *[!A-Za-z0-9.-]*) fail "Unerwarteter Node-Name: ${node}" 4 ;; esac
say "Job läuft auf ${node}."

# Variante A (bevorzugt): SSH über den Login-Node auf den Node; der Dienst darf auf 127.0.0.1 des Nodes lauschen.
mode=""
if probe -J "$HOST" "$node" true 2>/dev/null; then
  mode=jump
  say "SSH zum Compute-Node über ${HOST} ist erlaubt."
else
  say "SSH zum Compute-Node ist nicht möglich. Prüfe, ob der Dienst vom Login-Node aus erreichbar ist …"
  # Variante B: nur wenn der Dienst auf der Node-Adresse lauscht (nicht nur auf 127.0.0.1 des Nodes).
  if probe "$HOST" "curl -sf --max-time 5 http://${node}:${REMOTE_PORT}/health >/dev/null" 2>/dev/null; then
    mode=login
    say "Der Dienst ist vom Login-Node aus erreichbar."
  else
    fail "Weder SSH zum Node noch Zugriff vom Login-Node auf ${node}:${REMOTE_PORT}. Lauscht der Server nur auf 127.0.0.1 des Nodes, braucht es SSH zum Node (Variante A). Job-Log und Port in scripts/serve_apertus_v2.slurm auf Clariden prüfen." 5
  fi
fi

if [ "$CHECK_ONLY" = 1 ]; then
  say "Prüfung ok (Variante ${mode}). Tunnel öffnen: $0 --local-port ${LOCAL_PORT}"
  exit 0
fi

if [ "$mode" = jump ]; then
  ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
    -L "127.0.0.1:${LOCAL_PORT}:127.0.0.1:${REMOTE_PORT}" -J "$HOST" "$node" &
else
  ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
    -L "127.0.0.1:${LOCAL_PORT}:${node}:${REMOTE_PORT}" "$HOST" &
fi
pid=$!
trap 'kill "$pid" 2>/dev/null || true; say "Tunnel geschlossen."' EXIT INT TERM

for _ in $(seq 1 20); do
  kill -0 "$pid" 2>/dev/null || fail "SSH-Tunnel wurde sofort beendet (Port belegt oder Weiterleitung verweigert)." 6
  if health; then
    say "Tunnel steht: http://127.0.0.1:${LOCAL_PORT} -> ${node}:${REMOTE_PORT} (/health ok)."
    say "Sprachserver starten (zweites Terminal, Repo-Wurzel):"
    say "  python3 src/voice/run.py --core core:answer --apertus-v2 http://127.0.0.1:${LOCAL_PORT}"
    say "Ctrl+C schliesst den Tunnel."
    wait "$pid"
    exit 0
  fi
  sleep 1
done
fail "Tunnel offen, aber /health antwortet nicht innerhalb von 20 s. Läuft der Server im Job auf Port ${REMOTE_PORT}? (--remote-port)" 7
