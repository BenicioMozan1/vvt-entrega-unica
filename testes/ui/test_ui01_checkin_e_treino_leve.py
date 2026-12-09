"""UI-01 Check-in diário e treino mais leve (RF-01, RF-03, RF-04), pela tela Hoje da aluna.

Fluxo crítico: é o caminho que muda o treino do dia a partir do que a aluna informa.
"""

from playwright.sync_api import Page, expect

from testes.apoio.myohub import ALUNA, Cliente
from testes.ui.conftest import entrar_como_aluna


def preencher_checkin(pagina: Page, qualidade: int, estresse: int, alimentacao=4, hidratacao=4):
    pagina.get_by_role("button", name="Check-in de hoje", exact=True).click()
    expect(pagina.get_by_text("Como você está?")).to_be_visible()
    pagina.get_by_label("Aumentar").click()  # o primeiro toque marca 7 h de sono
    pagina.get_by_label(f"Qualidade do sono: {qualidade} de 5", exact=True).click()
    pagina.get_by_label(f"Alimentação: {alimentacao} de 5", exact=True).click()
    pagina.get_by_label(f"Hidratação: {hidratacao} de 5", exact=True).click()
    pagina.get_by_label(f"Estresse: {estresse} de 5", exact=True).click()
    pagina.get_by_role("button", name="Registrar check-in", exact=True).click()


def series_do_treino(pagina: Page) -> str:
    pagina.get_by_role("button", name="Ver os exercícios do treino").click()
    return pagina.locator("body").inner_text()


def test_ui01_checkin_sem_sinais_segue_o_plano(pagina: Page):
    """CT-01 pela tela: check-in bom não pergunta nada e o treino segue com 12 séries."""
    entrar_como_aluna(pagina)
    preencher_checkin(pagina, qualidade=4, estresse=2)
    expect(pagina.get_by_text("Check-in de hoje feito")).to_be_visible()
    expect(pagina.get_by_text("Quer treinar mais leve hoje?")).to_have_count(0)
    expect(pagina.get_by_text("4 exercícios · 12 séries")).to_be_visible()


def test_ui01_checkin_ruim_pergunta_e_aceite_aplica_o_treino_leve(pagina: Page):
    """CT-29 pela tela: check-in de P2 → pergunta → "Treinar leve" → 2 séries por exercício."""
    entrar_como_aluna(pagina)
    preencher_checkin(pagina, qualidade=2, estresse=4)

    expect(pagina.get_by_text("Quer treinar mais leve hoje?")).to_be_visible()
    expect(pagina.get_by_text("4 exercícios · 12 séries")).to_be_visible()  # ainda o plano
    pagina.get_by_role("button", name="Treinar leve", exact=True).click()

    expect(pagina.get_by_text("4 exercícios · 8 séries")).to_be_visible()
    expect(pagina.get_by_text("Ajuste de hoje")).to_be_visible()
    texto = series_do_treino(pagina)
    for exercicio, series in [
        ("Agachamento frontal", "2×8"),
        ("Supino reto com halteres", "2×10"),
        ("Remada sentada na polia", "2×10"),
        ("Elevação lateral", "2×12"),
    ]:
        assert f"{exercicio}\n{series}" in texto

    # O que a tela mostra é o que ficou gravado: a API confirma o aceite e o descanso de 120 s.
    cliente = Cliente(ALUNA)
    ajuste = cliente.treino_do_dia().json()
    cliente.fechar()
    assert ajuste["treino_leve"] == "aceito"
    assert {s["descanso_seg"] for e in ajuste["sessao"]["exercicios"] for s in e["series"]} == {120}


def test_ui01_checkin_ruim_e_recusa_mantem_o_plano(pagina: Page):
    """CT-30 pela tela: "Seguir o plano" mantém as 12 séries e some com a pergunta."""
    entrar_como_aluna(pagina)
    preencher_checkin(pagina, qualidade=2, estresse=4)
    pagina.get_by_role("button", name="Seguir o plano", exact=True).click()
    expect(pagina.get_by_role("button", name="Treinar leve", exact=True)).to_have_count(0)
    expect(pagina.get_by_text("4 exercícios · 12 séries")).to_be_visible()
