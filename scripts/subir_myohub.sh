#!/usr/bin/env bash
# Sobe a API (modo de demonstração, em memória) e o app web do MyoHub, e espera os dois responderem.
# Logs em relatorios/api.log e relatorios/web.log. Para parar: bash scripts/parar_myohub.sh
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p relatorios
RAIZ="$(pwd)"
PY="${PYTHON:-.venv/bin/python}"; [ -x "$PY" ] || PY=python

MODO_DEMO=1 CORS_ORIGINS=http://localhost:8081 PYTHONPATH="myohub:myohub/src" \
  nohup "$PY" -m uvicorn treino.api.app:app --host 127.0.0.1 --port 8000 > relatorios/api.log 2>&1 < /dev/null &
echo $! > relatorios/.api.pid

(cd myohub/mobile && EXPO_PUBLIC_API_URL=http://127.0.0.1:8000 CI=1 \
  nohup npx expo start --web --port 8081 > "$RAIZ/relatorios/web.log" 2>&1 < /dev/null & echo $! > "$RAIZ/relatorios/.web.pid")

esperar() {
  for _ in $(seq 1 180); do
    curl -sf -o /dev/null "$1" && return 0
    sleep 1
  done
  echo "Não respondeu: $1 (veja relatorios/*.log)"; exit 1
}
esperar http://127.0.0.1:8000/docs
esperar http://localhost:8081
# Primeira montagem do pacote do app (o Metro compila sob demanda): evita que o 1º teste de UI pague.
PACOTE=$(curl -s http://localhost:8081 | grep -o 'src="/index[^"]*' | head -1 | cut -d'"' -f2 | sed 's/&amp;/\&/g')
[ -n "$PACOTE" ] && curl -sf -o /dev/null --max-time 300 "http://localhost:8081$PACOTE" || true
echo "MyoHub no ar: API http://127.0.0.1:8000 · app web http://localhost:8081"
