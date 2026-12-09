"""Configuração comum às suítes.

A suíte de API e a de UI falam com o MyoHub no ar (README, "Executar"). A de unidade importa os
módulos do MyoHub direto da cópia local em ./myohub e não precisa de servidor.
"""

import pytest

from testes.apoio.myohub import API_URL, api_no_ar, reiniciar_base


def pytest_collection_modifyitems(config, items):
    # A pasta decide o marcador: `pytest -m api`, `-m ui` e `-m unidade` selecionam cada suíte.
    for item in items:
        for nome in ("api", "ui", "unidade"):
            if f"testes/{nome}/" in item.nodeid.replace("\\", "/"):
                item.add_marker(nome)


@pytest.fixture(scope="session")
def myohub_no_ar():
    if not api_no_ar():
        pytest.exit(
            f"A API do MyoHub não respondeu em {API_URL}. Suba o sistema antes "
            "(scripts/subir_myohub.ps1 no Windows ou scripts/subir_myohub.sh no Linux).",
            returncode=3,
        )


@pytest.fixture
def base_limpa(myohub_no_ar):
    """Critério do plano de teste: base reiniciada antes de cada caso, para nenhum herdar estado."""
    reiniciar_base()
