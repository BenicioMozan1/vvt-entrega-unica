#!/usr/bin/env bash
cd "$(dirname "$0")/.."
for f in relatorios/.api.pid relatorios/.web.pid; do [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null; rm -f "$f"; done
pkill -f "uvicorn treino.api.app:app" 2>/dev/null; pkill -f "expo start --web" 2>/dev/null; true
