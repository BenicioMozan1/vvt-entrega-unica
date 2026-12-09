#!/usr/bin/env bash
# Roda uma suíte (unidade | api | ui) ou todas, com relatório HTML e JUnit XML em relatorios/.
set -uo pipefail
cd "$(dirname "$0")/.."
[ -f .venv/bin/activate ] && . .venv/bin/activate
mkdir -p relatorios
COBERTURA="--cov=treino.domain.ajuste_diario --cov=treino.domain.politica --cov=treino.domain.limites --cov=treino.api.erros --cov-report=html:relatorios/cobertura --cov-report=term"
falhou=0
for suite in ${1:-unidade api ui}; do
  extra=""; [ "$suite" = unidade ] && extra="$COBERTURA"
  python -m pytest -m "$suite" $extra --html="relatorios/$suite.html" --self-contained-html \
    --junitxml="relatorios/$suite.xml" || falhou=1
done
exit $falhou
