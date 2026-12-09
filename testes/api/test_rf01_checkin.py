"""RF-01 Check-in diário: CT-01 a CT-03 (particionamento) e CT-07 a CT-13 (valor-limite)."""

import pytest

from testes.apoio.myohub import (
    CHECKIN_CT01,
    EXERCICIOS_P1,
    MSG_DATA_FUTURA,
    MSG_SEM_SINAIS,
    campos_com_erro,
    dias,
    hoje,
    mensagem,
)


def test_ct01_checkin_sem_sinais_mantem_o_plano(aluna):
    """CT-01: check-in válido sem desconforto → HTTP 200 e treino do dia igual ao plano (AD-09)."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01)
    assert resposta.status_code == 200
    assert resposta.json()["data"] == hoje().isoformat()

    ajuste = aluna.treino_do_dia().json()
    assert ajuste["regras_acionadas"] == ["AD-09"]
    assert ajuste["resumo"] == MSG_SEM_SINAIS
    assert [e["nome"] for e in ajuste["sessao"]["exercicios"]] == EXERCICIOS_P1
    assert all(len(e["series"]) == 3 for e in ajuste["sessao"]["exercicios"])


@pytest.mark.bug("BUG-05")
@pytest.mark.xfail(reason="BUG-05: desconforto sem intensidade é aceito (HTTP 200) e ignorado")
def test_ct02_regiao_sem_intensidade_e_recusada(aluna):
    """CT-02: região informada sem intensidade → HTTP 422 em dor_intensidade e nada gravado."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, dor_regiao="joelho")
    assert resposta.status_code == 422
    assert "dor_intensidade" in campos_com_erro(resposta)
    assert aluna.checkins() == []


@pytest.mark.bug("BUG-05")
@pytest.mark.xfail(reason="BUG-05: intensidade sem região é aceita (HTTP 200) e ignorada")
def test_ct03_intensidade_sem_regiao_e_recusada(aluna):
    """CT-03: intensidade informada sem região → HTTP 422 em dor_regiao e nada gravado."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, dor_intensidade=8)
    assert resposta.status_code == 422
    assert "dor_regiao" in campos_com_erro(resposta)
    assert aluna.checkins() == []


@pytest.mark.parametrize(
    ("sono", "esperado"),
    [(-0.5, 422), (0, 200), (0.5, 200), (23.5, 200), (24, 200), (24.5, 422)],
)
def test_ct07_limites_das_horas_de_sono(aluna, sono, esperado):
    """CT-07: horas de sono nas fronteiras 0 e 24 h."""
    resposta = aluna.registrar_checkin(**{**CHECKIN_CT01, "sono_horas": sono})
    assert resposta.status_code == esperado
    if esperado == 422:
        assert "sono_horas" in campos_com_erro(resposta)


NOTAS = [(0, 422), (1, 200), (2, 200), (2.5, 422), (4, 200), (5, 200), (6, 422)]


@pytest.mark.parametrize(
    ("caso", "campo"),
    [("CT-08", "estresse"), ("CT-09", "qualidade_sono"), ("CT-10", "alimentacao"), ("CT-11", "hidratacao")],
)
@pytest.mark.parametrize(("nota", "esperado"), NOTAS)
def test_ct08_a_ct11_limites_das_notas_de_1_a_5(aluna, caso, campo, nota, esperado):
    """CT-08 a CT-11: cada nota de 1 a 5 nas fronteiras, e o valor não inteiro 2,5 (CE07)."""
    resposta = aluna.registrar_checkin(**{**CHECKIN_CT01, campo: nota})
    assert resposta.status_code == esperado, caso
    if esperado == 422:
        assert campo in campos_com_erro(resposta)


@pytest.mark.parametrize(
    ("intensidade", "esperado"),
    [(0, 422), (1, 200), (2, 200), (3.5, 422), (9, 200), (10, 200), (11, 422)],
)
def test_ct12_limites_da_intensidade_do_desconforto(aluna, intensidade, esperado):
    """CT-12: intensidade do desconforto nas fronteiras 1 e 10, e o valor não inteiro 3,5 (CE11)."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, dor_regiao="joelho", dor_intensidade=intensidade)
    assert resposta.status_code == esperado
    if esperado == 422:
        assert "dor_intensidade" in campos_com_erro(resposta)


@pytest.mark.parametrize("deslocamento", [0, 1], ids=["hoje", "amanha"])
def test_ct13_aceita_hoje_e_amanha(aluna, deslocamento):
    """CT-13 (parte válida): hoje e amanhã, pela tolerância de fuso, são aceitos."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, data=dias(deslocamento))
    assert resposta.status_code == 200


@pytest.mark.bug("BUG-04")
@pytest.mark.xfail(reason="BUG-04: o check-in diário aceita data futura")
@pytest.mark.parametrize("deslocamento", [2, 365], ids=["depois_de_amanha", "um_ano_depois"])
def test_ct13_recusa_data_futura(aluna, deslocamento):
    """CT-13 (parte inválida): depois de amanhã em diante → HTTP 422 com a mensagem de data futura."""
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, data=dias(deslocamento))
    assert resposta.status_code == 422
    assert mensagem(resposta) == MSG_DATA_FUTURA
