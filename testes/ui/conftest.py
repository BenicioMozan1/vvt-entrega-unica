"""Suíte de interface: Playwright (Chromium) no app web do MyoHub, em largura de celular (390 px).

Sem espera fixa: toda sincronização é por `expect`, que espera o elemento ou o texto aparecer.
Os seletores são os rótulos de acessibilidade e os papéis (button, tab, textbox) que o próprio app
declara, os mesmos que um leitor de tela usa.
"""

import os
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect, sync_playwright

from testes.apoio.myohub import ALUNA, WEB_URL

TEMPO_LIMITE_MS = int(os.environ.get("UI_TIMEOUT_MS", "60000"))
CAPTURAS = Path(__file__).resolve().parents[2] / "relatorios" / "capturas"


@pytest.fixture(autouse=True)
def _base_limpa(base_limpa):
    yield


@pytest.fixture(scope="session")
def navegador():
    with sync_playwright() as p:
        opcoes = {"headless": os.environ.get("HEADED", "") != "1"}
        if os.environ.get("CHROME_PATH"):
            opcoes["executable_path"] = os.environ["CHROME_PATH"]
            opcoes["args"] = ["--no-sandbox"]
        navegador = p.chromium.launch(**opcoes)
        yield navegador
        navegador.close()


@pytest.fixture
def pagina(navegador, request) -> Page:
    contexto = navegador.new_context(viewport={"width": 390, "height": 844}, locale="pt-BR")
    pagina = contexto.new_page()
    pagina.set_default_timeout(TEMPO_LIMITE_MS)
    expect.set_options(timeout=TEMPO_LIMITE_MS)
    yield pagina
    # Evidência: a tela do fim de cada teste, passe ou falhe.
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    pagina.screenshot(path=str(CAPTURAS / f"{request.node.name}.png"), full_page=True)
    contexto.close()


def entrar_como_aluna(pagina: Page, aluno: str = ALUNA) -> None:
    """Entrada de demonstração do app pelo lado do aluno, já como a aluna fictícia."""
    pagina.goto(f"{WEB_URL}/?demo=aluno&aluno={aluno}")
    pagina.get_by_role("button", name="Ver demonstração como aluno", exact=True).click()
    expect(pagina.get_by_role("button", name="Ver os exercícios do treino")).to_be_visible()


def entrar_como_personal(pagina: Page) -> None:
    pagina.goto(WEB_URL)
    pagina.get_by_role("button", name="Ver demonstração como personal", exact=True).click()
    expect(pagina.get_by_text("Bom trabalho, Camila")).to_be_visible()
