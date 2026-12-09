"""UI-03 Revisão do plano pela personal (RF-07): aprovar ou rejeitar a proposta da semana.

Fluxo crítico: é a única porta pela qual um treino novo chega ao aluno.
Aluna desta revisão no seed: Marina Costa (aluno-demo-ativo), com rascunho de revisão pendente.
"""

import re

from playwright.sync_api import Page, expect

from testes.apoio.myohub import PERSONAL, Cliente, esperar_ate
from testes.ui.conftest import entrar_como_personal

MARINA = "aluno-demo-ativo"


def abrir_proposta_da_marina(pagina: Page):
    entrar_como_personal(pagina)
    pendencia = pagina.get_by_role("button", name=re.compile(r"^Marina Costa, ")).filter(
        has_text="Revisão da semana pronta para você aprovar."
    )
    pendencia.first.click()
    pagina.get_by_role("button", name="Ver a proposta", exact=True).click()
    expect(pagina.get_by_text("O que foi encontrado")).to_be_visible()


def plano_da_marina():
    cliente = Cliente(PERSONAL)
    plano = cliente.consultar_plano(MARINA).json()
    cliente.fechar()
    return plano


def test_ui03_aprovar_e_publicar_a_revisao(pagina: Page):
    """TP4 pela tela: "Aprovar e publicar" torna a proposta o plano vigente."""
    antes = plano_da_marina()
    assert antes["status"] == "rascunho"

    abrir_proposta_da_marina(pagina)
    pagina.get_by_role("button", name="Aprovar e publicar", exact=True).click()
    expect(pagina.get_by_role("button", name="Voltar para Hoje", exact=True)).to_be_visible()

    depois = plano_da_marina()
    assert depois["status"] == "aprovado"
    assert depois["versao"] > antes["versao"]


def test_ui03_rejeitar_exige_motivo_e_arquiva(pagina: Page):
    """TP6 pela tela: rejeitar pede motivo, arquiva o rascunho e a aluna segue no plano anterior."""
    antes = plano_da_marina()
    abrir_proposta_da_marina(pagina)
    pagina.get_by_role("button", name="Rejeitar proposta", exact=True).first.click()

    confirmar = pagina.get_by_role("button", name="Rejeitar proposta", exact=True).last
    expect(confirmar).to_be_disabled()  # sem motivo, o botão não age
    pagina.get_by_role("textbox", name="Por que está rejeitando?").fill("Aluno pediu para manter o treino atual.")
    expect(confirmar).to_be_enabled()
    confirmar.click()

    # A personal volta a ler o plano vigente (o aprovado anterior), e não mais o rascunho.
    plano = esperar_ate(lambda: plano_da_marina(), lambda p: p["status"] == "aprovado")
    assert plano["versao"] < antes["versao"] or plano["id"] != antes["id"]
