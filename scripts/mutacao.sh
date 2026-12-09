#!/usr/bin/env bash
# Mutation testing (extra): mutmut sobre treino.domain.politica e treino.domain.limites.
# Copia o pacote do MyoHub e os testes de unidade desses dois módulos para ./mutacao e roda lá,
# porque o mutmut exige o código em ./src e importação pelo nome do pacote.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf mutacao/src mutacao/tests mutacao/mutants
mkdir -p mutacao/src mutacao/tests
# Só os dois módulos (nenhum importa outro módulo do MyoHub) e os __init__ do pacote.
mkdir -p mutacao/src/treino/domain
cp myohub/src/treino/__init__.py mutacao/src/treino/
cp myohub/src/treino/domain/__init__.py myohub/src/treino/domain/politica.py myohub/src/treino/domain/limites.py \
   mutacao/src/treino/domain/
cp testes/unidade/test_politica.py testes/unidade/test_limites.py mutacao/tests/
cd mutacao
# Ambiente próprio, sem o MyoHub instalado: senão o teste importaria o treino original, e não o mutante.
python3 -m venv .venv-mutacao >/dev/null 2>&1 || true
. .venv-mutacao/bin/activate 2>/dev/null || . .venv-mutacao/Scripts/activate
pip install -q "mutmut>=3,<4" "pytest>=8"
mutmut run || true
mutmut results --all true > ../relatorios/mutacao.txt 2>&1 || mutmut results > ../relatorios/mutacao.txt 2>&1 || true
