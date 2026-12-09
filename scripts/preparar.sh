#!/usr/bin/env bash
# Prepara tudo uma vez: cópia do MyoHub no commit testado, ambiente Python, Chromium e app web.
# Uso: bash scripts/preparar.sh [origem-do-myohub]
#   origem: URL do repositório (padrão) ou o caminho de um clone que você já tem na máquina.
set -euo pipefail
cd "$(dirname "$0")/.."
ORIGEM="${1:-${MYOHUB_ORIGEM:-https://github.com/DaviAssuncaoPinheiro/tcc.git}}"
COMMIT="715b54edb0f1aa98ef2821a1fac26e172f73176a"

if [ ! -d myohub/.git ]; then
  # Um clone novo, só para os testes: o repositório de origem não é alterado.
  git clone --no-checkout "$ORIGEM" myohub
fi
git -C myohub checkout --quiet --detach "$COMMIT"

python3 -m venv .venv
. .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt -e ./myohub
python -m playwright install chromium

(cd myohub/mobile && npm ci --no-audit --no-fund)
echo "Pronto. Agora: bash scripts/subir_myohub.sh"
