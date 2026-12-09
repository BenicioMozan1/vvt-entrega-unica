"""Unidade: treino.domain.ajuste_diario (regras AD-01 a AD-09 e o teto do que o personal aprovou)."""

import pytest
from treino.domain.ajuste_diario import (
    COM_O_PERSONAL,
    PISO_RPE,
    RECUSADO,
    TREINO_LEVE,
    _lista,
    _normalizar,
    ajustar_sessao_do_dia,
    limitar_ao_prescrito,
)
from treino.domain.models import ExercicioPrescrito, Serie, Sessao


def _ex(ajuste, nome):
    return next((e for e in ajuste.sessao.exercicios if e.nome == nome), None)


def test_sem_sinais_segue_o_plano(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin())
    assert ajuste.regras_acionadas == ["AD-09"]
    assert ajuste.resumo.startswith("Check-in sem sinais")
    assert ajuste.sessao == sessao_p1
    assert ajuste.decisao is None


@pytest.mark.parametrize(
    ("intensidade", "regra", "series", "rpe"),
    [(1, "AD-03", 3, 7.0), (3, "AD-03", 3, 7.0), (4, "AD-02", 2, 6.5), (6, "AD-02", 2, 6.5)],
)
def test_dor_leve_e_moderada_no_joelho(sessao_p1, checkin, intensidade, regra, series, rpe):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(dor_regiao="joelho", dor_intensidade=intensidade))
    assert regra in ajuste.regras_acionadas
    agachamento = _ex(ajuste, "Agachamento frontal")
    assert len(agachamento.series) == series
    assert {s.rpe_alvo for s in agachamento.series} == {rpe}
    assert len(_ex(ajuste, "Supino reto com halteres").series) == 3
    assert ajuste.decisao == "automatico"


def test_dor_forte_retira_os_exercicios_da_regiao(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(dor_regiao="joelho", dor_intensidade=8))
    assert "AD-01" in ajuste.regras_acionadas
    assert _ex(ajuste, "Agachamento frontal") is None
    assert ajuste.resumo.endswith("Avise seu personal.")
    assert ajuste.sugerir_descanso is False


def test_dor_forte_que_esvazia_o_treino_sugere_descanso(checkin):
    sessao = Sessao(
        dia=1,
        foco="Pernas",
        exercicios=[
            ExercicioPrescrito(
                nome="Agachamento",
                grupo_muscular="quadríceps",
                series=[Serie(repeticoes=8, rpe_alvo=8, descanso_seg=90)] * 3,
            ),
            ExercicioPrescrito(
                nome="Stiff",
                grupo_muscular="posteriores",
                series=[Serie(repeticoes=8, rpe_alvo=8, descanso_seg=90)] * 3,
            ),
        ],
    )
    ajuste = ajustar_sessao_do_dia(sessao, checkin(dor_regiao="joelho", dor_intensidade=9))
    assert ajuste.sessao.exercicios == []
    assert ajuste.sugerir_descanso is True


def test_dor_em_regiao_sem_exercicio_atingido(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(dor_regiao="punho", dor_intensidade=5))
    assert "AD-02" in ajuste.regras_acionadas
    assert "Nenhum exercício de hoje envolve essa região" in ajuste.resumo


def test_rpe_nao_cai_abaixo_do_piso(checkin):
    sessao = Sessao(
        dia=1,
        foco="Leve",
        exercicios=[
            ExercicioPrescrito(
                nome="Leg press",
                grupo_muscular="quadriceps",
                series=[Serie(repeticoes=12, rpe_alvo=5.5, descanso_seg=60)] * 3,
            )
        ],
    )
    ajuste = ajustar_sessao_do_dia(sessao, checkin(dor_regiao="joelho", dor_intensidade=5))
    assert {s.rpe_alvo for s in ajuste.sessao.exercicios[0].series} == {PISO_RPE}


def test_recuperacao_baixa_pergunta_antes_de_aplicar(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(estresse=4, qualidade_sono=2, sono_horas=7))
    assert ajuste.regras_acionadas == ["AD-05"]
    assert ajuste.decisao == "aluno"
    assert ajuste.aplicado is False
    assert ajuste.pergunta == "Quer treinar mais leve hoje?"
    assert TREINO_LEVE in ajuste.resumo
    assert ajuste.sessao == sessao_p1


def test_treino_leve_aceito_corta_serie_e_soma_descanso(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(estresse=4, qualidade_sono=2, treino_leve="aceito"))
    assert ajuste.treino_leve == "aceito"
    assert {len(e.series) for e in ajuste.sessao.exercicios} == {2}
    assert {s.descanso_seg for e in ajuste.sessao.exercicios for s in e.series} == {120}


def test_treino_leve_recusado_mantem_o_plano(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(estresse=5, sono_horas=5.5, treino_leve="recusado"))
    assert ajuste.sessao == sessao_p1
    assert RECUSADO in ajuste.resumo


def test_sono_muito_curto_sugere_descanso(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(
        sessao_p1, checkin(estresse=4, sono_horas=4.5, qualidade_sono=2, treino_leve="aceito")
    )
    assert ajuste.regras_acionadas[:2] == ["AD-05", "AD-06"]
    assert ajuste.sugerir_descanso is True
    assert "troque o treino por descanso" in ajuste.resumo


def test_segundo_dia_ruim_passa_ao_personal(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(estresse=5, sono_horas=4.5, qualidade_sono=1), ruins_seguidos=2)
    assert ajuste.decisao == "personal"
    assert ajuste.pergunta == ""
    assert COM_O_PERSONAL in ajuste.resumo


def test_alimentacao_e_hidratacao_fracas(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(sessao_p1, checkin(alimentacao=2, hidratacao=1))
    assert ajuste.regras_acionadas == ["AD-07", "AD-08"]
    assert ajuste.sem_progressao is True
    assert "Beba água ao longo do treino." in ajuste.resumo


def test_dor_e_recuperacao_juntas(sessao_p1, checkin):
    ajuste = ajustar_sessao_do_dia(
        sessao_p1, checkin(dor_regiao="ombro", dor_intensidade=2, estresse=4, qualidade_sono=1, treino_leve="aceito")
    )
    assert ajuste.regras_acionadas[:2] == ["AD-03", "AD-05"]
    assert "dor leve no ombro" in ajuste.resumo


def test_teto_nao_deixa_o_dia_passar_do_plano():
    prescrita = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Supino",
                grupo_muscular="peito",
                series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90, carga_kg=40)] * 2,
            )
        ],
    )
    acima = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Supino",
                grupo_muscular="peito",
                series=[Serie(repeticoes=12, rpe_alvo=9, descanso_seg=90, carga_kg=50)] * 3,
            ),
            ExercicioPrescrito(
                nome="Crucifixo", grupo_muscular="peito", series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90)]
            ),
        ],
    )
    limitada, limites = limitar_ao_prescrito(prescrita, acima)
    assert [e.nome for e in limitada.exercicios] == ["Supino"]
    serie = limitada.exercicios[0].series[0]
    assert (len(limitada.exercicios[0].series), serie.repeticoes, serie.rpe_alvo, serie.carga_kg) == (2, 10, 7, 40)
    assert {"fora_do_plano:Crucifixo", "series_acima_do_plano:Supino", "carga_acima_do_plano:Supino"} <= set(limites)


def test_teto_tira_carga_que_o_plano_nao_prescreveu():
    prescrita = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Remada", grupo_muscular="costas", series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90)]
            )
        ],
    )
    com_carga = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Remada",
                grupo_muscular="costas",
                series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90, carga_kg=30)],
            )
        ],
    )
    limitada, limites = limitar_ao_prescrito(prescrita, com_carga)
    assert limitada.exercicios[0].series[0].carga_kg is None
    assert limites == ["carga_acima_do_plano:Remada"]


def test_substituto_autorizado_herda_o_teto():
    prescrita = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Supino", grupo_muscular="peito", series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90)]
            )
        ],
    )
    troca = Sessao(
        dia=1,
        foco="A",
        exercicios=[
            ExercicioPrescrito(
                nome="Flexão", grupo_muscular="peito", series=[Serie(repeticoes=10, rpe_alvo=7, descanso_seg=90)]
            )
        ],
    )
    limitada, limites = limitar_ao_prescrito(prescrita, troca, {"Flexão": "Supino"})
    assert [e.nome for e in limitada.exercicios] == ["Flexão"]
    assert limites == []


def test_apoios_de_texto():
    assert _normalizar("Quadríceps") == "quadriceps"
    assert _lista(["a"]) == "a"
    assert _lista(["a", "b", "c"]) == "a, b e c"
