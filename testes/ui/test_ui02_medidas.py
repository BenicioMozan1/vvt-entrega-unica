"""UI-02 Registrar peso e medidas (RF-05), em Evolução > Medidas > Registrar medidas (pré-condição P3).

Fluxo crítico: é a única entrada de dado corporal do aluno e tem regra de faixa de saúde.
"""

import pytest
from playwright.sync_api import Page, expect

from testes.ui.conftest import entrar_como_aluna


def abrir_registro_de_medidas(pagina: Page):
    entrar_como_aluna(pagina)
    pagina.get_by_role("tab", name="Evolução").click()
    pagina.get_by_role("tab", name="Medidas", exact=True).click()
    pagina.get_by_role("button", name="Registrar medidas", exact=True).click()
    expect(pagina.get_by_role("button", name="Salvar registro", exact=True)).to_be_visible()


def campo(pagina: Page, rotulo: str):
    return pagina.get_by_role("textbox", name=rotulo, exact=True)


def test_ui02_registro_valido_aparece_na_lista(pagina: Page):
    abrir_registro_de_medidas(pagina)
    campo(pagina, "Peso").fill("72")
    campo(pagina, "Braço").fill("35,5")
    pagina.get_by_role("button", name="Salvar registro", exact=True).click()
    expect(pagina.get_by_text("Peso 72 kg · Braço 35,5 cm")).to_be_visible()


def test_ui02_braco_com_10_cm_e_recusado(pagina: Page):
    """CT-18 (recusa): 10 cm está fora do intervalo aberto e o registro não é salvo."""
    abrir_registro_de_medidas(pagina)
    campo(pagina, "Braço").fill("10")
    pagina.get_by_role("button", name="Salvar registro", exact=True).click()
    expect(pagina.get_by_text("Informe o braço", exact=False)).to_be_visible()
    expect(pagina.get_by_role("button", name="Salvar registro", exact=True)).to_be_visible()  # folha aberta


@pytest.mark.bug("BUG-03")
@pytest.mark.xfail(reason="BUG-03: a tela mostra 'Informe o braço entre 10 e 100 cm.'")
def test_ui02_ct18_mensagem_informa_o_intervalo_aberto(pagina: Page):
    """CT-18 (mensagem): a tela deve dizer "acima de 10 e abaixo de 100 cm"."""
    abrir_registro_de_medidas(pagina)
    campo(pagina, "Braço").fill("10")
    pagina.get_by_role("button", name="Salvar registro", exact=True).click()
    expect(pagina.get_by_text("Informe o braço acima de 10 e abaixo de 100 cm.")).to_be_visible(timeout=10000)
