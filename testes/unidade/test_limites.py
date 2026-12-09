"""Unidade: treino.domain.limites (limite de requisições por usuário), com o relógio passado à mão."""

import pytest
from treino.domain.limites import JANELA_MINUTO, Balde, Janela, LimiteExcedido, classe_da_rota


@pytest.mark.parametrize(
    ("metodo", "caminho", "classe"),
    [
        ("GET", "/app/alunos/a1/plano", None),
        ("GET", "/publico/personal-x", "custo"),
        ("POST", "/app/alunos/a1/plano/gerar", "custo"),
        ("POST", "/app/alunos/a1/checkins-diarios", "escrita"),
        ("DELETE", "/app/alunos/a1/fotos/1", "escrita"),
        ("OPTIONS", "/app/alunos/a1/plano", None),
    ],
)
def test_classe_da_rota(metodo, caminho, classe):
    assert classe_da_rota(metodo, caminho) == classe


def test_janela_recusa_acima_do_limite_por_minuto():
    janela = Janela(por_minuto=2, por_dia=100)
    janela.consumir("u1", 0.0)
    janela.consumir("u1", 1.0)
    with pytest.raises(LimiteExcedido) as erro:
        janela.consumir("u1", 2.0)
    assert erro.value.janela == "minuto"
    janela.consumir("u2", 2.0)  # outro usuário tem a própria conta
    janela.consumir("u1", JANELA_MINUTO + 0.5)  # passado um minuto, libera


def test_janela_recusa_acima_do_limite_por_dia():
    janela = Janela(por_minuto=10, por_dia=3)
    for instante in (0, 100, 200):
        janela.consumir("u1", float(instante))
    with pytest.raises(LimiteExcedido) as erro:
        janela.consumir("u1", 300.0)
    assert erro.value.janela == "dia"
    janela.consumir("u1", 86400.0 + 1)  # o mais antigo saiu da janela de um dia


def test_balde_separa_as_classes():
    balde = Balde()
    for i in range(5):
        balde.consumir("custo", "u1", float(i))
    with pytest.raises(LimiteExcedido):
        balde.consumir("custo", "u1", 5.0)
    balde.consumir("escrita", "u1", 5.0)  # a escrita tem outro limite
