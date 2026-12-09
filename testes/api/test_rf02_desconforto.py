"""RF-02 Ajuste por desconforto: CT-14 e CT-15 (fronteiras entre as faixas leve, moderada e forte)."""

import pytest

from testes.apoio.myohub import CHECKIN_CT01, EXERCICIOS_P1, exercicio

OUTROS = EXERCICIOS_P1[1:]  # supino, remada e elevação lateral não usam o joelho


def _treino_com_dor_no_joelho(aluna, intensidade):
    resposta = aluna.registrar_checkin(**CHECKIN_CT01, dor_regiao="joelho", dor_intensidade=intensidade)
    assert resposta.status_code == 200
    return aluna.treino_do_dia().json()


def _iguais_ao_plano(ajuste):
    for nome in OUTROS:
        ex = exercicio(ajuste, nome)
        assert ex is not None and len(ex["series"]) == 3, nome


@pytest.mark.parametrize(
    ("intensidade", "regra", "series", "rpe"),
    [(3, "AD-03", 3, 7.0), (4, "AD-02", 2, 6.5)],
    ids=["leve_3", "moderada_4"],
)
def test_ct14_fronteira_entre_leve_e_moderada(aluna, intensidade, regra, series, rpe):
    """CT-14: intensidade 3 reduz o RPE em 1; intensidade 4 reduz 1,5 e tira uma série."""
    ajuste = _treino_com_dor_no_joelho(aluna, intensidade)
    assert regra in ajuste["regras_acionadas"]
    agachamento = exercicio(ajuste, "Agachamento frontal")
    assert len(agachamento["series"]) == series
    assert all(s["rpe_alvo"] == rpe for s in agachamento["series"])
    _iguais_ao_plano(ajuste)


def test_ct15_intensidade_6_ainda_e_moderada(aluna):
    """CT-15 (lado moderado): intensidade 6 → AD-02 e agachamento com 2 séries."""
    ajuste = _treino_com_dor_no_joelho(aluna, 6)
    assert "AD-02" in ajuste["regras_acionadas"]
    assert len(exercicio(ajuste, "Agachamento frontal")["series"]) == 2


def test_ct15_intensidade_7_retira_o_exercicio(aluna):
    """CT-15 (lado forte): intensidade 7 → AD-01, agachamento fora do treino e "Avise seu personal." """
    ajuste = _treino_com_dor_no_joelho(aluna, 7)
    assert "AD-01" in ajuste["regras_acionadas"]
    assert exercicio(ajuste, "Agachamento frontal") is None
    assert [e["nome"] for e in ajuste["sessao"]["exercicios"]] == OUTROS
    assert ajuste["resumo"].endswith("Avise seu personal.")
