"""RF-03 Ajuste por recuperação: CT-23 a CT-28, uma regra da tabela de decisão por caso (Quadro 15)."""

import pytest

from testes.apoio.myohub import PERGUNTA_TREINO_LEVE

# (caso, estresse, sono, qualidade, pergunta, sugere descanso)
REGRAS = [
    ("CT-23_R1", 3, 4, 1, False, False),
    ("CT-24_R2", 4, 6, 3, False, False),
    ("CT-25_R3", 4, 5.5, 3, True, False),
    ("CT-26_R4", 4, 7, 2, True, False),
    ("CT-27_R5", 5, 5, 2, True, False),
    ("CT-28_R6", 4, 4.5, 2, True, True),
]


@pytest.mark.parametrize(
    ("estresse", "sono", "qualidade", "pergunta", "descanso"),
    [r[1:] for r in REGRAS],
    ids=[r[0] for r in REGRAS],
)
def test_ct23_a_ct28_tabela_de_decisao(aluna, estresse, sono, qualidade, pergunta, descanso):
    checkin = {"estresse": estresse, "sono_horas": sono, "qualidade_sono": qualidade, "alimentacao": 4, "hidratacao": 4}
    assert aluna.registrar_checkin(**checkin).status_code == 200
    ajuste = aluna.treino_do_dia().json()

    # Em todas as regras o treino de O2 ainda é o do plano: o ajuste só entra depois da resposta.
    assert all(len(e["series"]) == 3 for e in ajuste["sessao"]["exercicios"])
    if pergunta:  # A1: pergunta o treino mais leve (AD-05)
        assert "AD-05" in ajuste["regras_acionadas"]
        assert ajuste["pergunta"] == PERGUNTA_TREINO_LEVE
        assert ajuste["aplicado"] is False
    else:  # A3: treino segue o plano (AD-09), sem pergunta
        assert ajuste["regras_acionadas"] == ["AD-09"]
        assert ajuste["pergunta"] == ""
    # A2: só a regra R6 sugere descanso (AD-06)
    assert ("AD-06" in ajuste["regras_acionadas"]) is descanso
    assert ajuste["sugerir_descanso"] is descanso
