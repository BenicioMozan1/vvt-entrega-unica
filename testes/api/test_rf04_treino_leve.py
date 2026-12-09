"""RF-04 Treino mais leve: CT-29 a CT-36, transições TL1 a TL13 (Quadro 16)."""

import pytest

from testes.apoio.myohub import CHECKIN_P2, CHECKIN_RUIM, PERGUNTA_TREINO_LEVE, dias, mensagem


def _series_e_descanso(ajuste):
    exercicios = ajuste["sessao"]["exercicios"]
    return {len(e["series"]) for e in exercicios}, {s["descanso_seg"] for e in exercicios for s in e["series"]}


@pytest.fixture
def p2(aluna):
    """Pré-condição P2: check-in de estresse 4 e qualidade do sono 2 já registrado hoje."""
    assert aluna.registrar_checkin(**CHECKIN_P2).status_code == 200
    return aluna


def test_ct29_pergunta_e_aceite_aplicam_o_treino_leve(aluna):
    """CT-29 (TL1, TL2): o check-in pergunta; aceitar tira uma série e soma 30 s ao descanso."""
    assert aluna.registrar_checkin(**CHECKIN_P2).status_code == 200
    antes = aluna.treino_do_dia().json()
    assert "AD-05" in antes["regras_acionadas"]
    assert antes["pergunta"] == PERGUNTA_TREINO_LEVE
    assert _series_e_descanso(antes) == ({3}, {90})

    depois = aluna.responder_treino_leve(True)
    assert depois.status_code == 200
    assert len(depois.json()["sessao"]["exercicios"]) == 4
    assert _series_e_descanso(depois.json()) == ({2}, {120})


def test_ct30_recusar_mantem_o_plano(p2):
    """CT-30 (TL3): recusar mantém 3 séries e 90 s e confirma a escolha."""
    resposta = p2.responder_treino_leve(False)
    assert resposta.status_code == 200
    assert _series_e_descanso(resposta.json()) == ({3}, {90})
    assert "Você preferiu seguir o plano hoje." in resposta.json()["resumo"]


def test_ct31_aluno_muda_a_resposta_no_dia(p2):
    """CT-31 (TL4, TL5): aceitar → recusar → aceitar de novo."""
    assert _series_e_descanso(p2.responder_treino_leve(True).json()) == ({2}, {120})
    assert _series_e_descanso(p2.responder_treino_leve(False).json()) == ({3}, {90})
    assert _series_e_descanso(p2.responder_treino_leve(True).json()) == ({2}, {120})


@pytest.mark.parametrize("resposta_anterior", [True, False], ids=["apos_aceitar_TL6", "apos_recusar_TL13"])
def test_ct32_refazer_o_checkin_volta_a_perguntar(p2, resposta_anterior):
    """CT-32 (TL6, TL13): refazer o check-in volta à pergunta pendente, com o treino do plano."""
    p2.responder_treino_leve(resposta_anterior)
    assert p2.registrar_checkin(**CHECKIN_P2).status_code == 200
    ajuste = p2.treino_do_dia().json()
    assert ajuste["pergunta"] == PERGUNTA_TREINO_LEVE
    assert ajuste["treino_leve"] is None
    assert _series_e_descanso(ajuste) == ({3}, {90})


def test_ct33_responder_sem_checkin_e_recusado(aluna):
    """CT-33 (TL7): sem check-in no dia, a resposta é recusada com HTTP 404."""
    resposta = aluna.responder_treino_leve(True)
    assert resposta.status_code == 404
    assert mensagem(resposta) == "Responda ao check-in de hoje antes de escolher o treino mais leve."


@pytest.mark.parametrize("estado", ["pendente_TL8", "aplicado_TL9", "mantido_TL10"])
def test_ct34_personal_nao_responde_pelo_aluno(p2, personal, estado):
    """CT-34 (TL8 a TL10): a personal recebe HTTP 403 nos três estados."""
    if estado == "aplicado_TL9":
        p2.responder_treino_leve(True)
    elif estado == "mantido_TL10":
        p2.responder_treino_leve(False)
    antes = p2.treino_do_dia().json()

    resposta = personal.responder_treino_leve(True)
    assert resposta.status_code == 403
    assert mensagem(resposta) == "Só o aluno pode responder a esta pergunta."
    assert p2.treino_do_dia().json()["sessao"] == antes["sessao"]


def _segundo_dia_ruim(aluna):
    assert aluna.registrar_checkin(**CHECKIN_RUIM, data=dias(-1)).status_code == 200
    assert aluna.registrar_checkin(**CHECKIN_RUIM).status_code == 200


def test_ct35_segundo_dia_ruim_passa_a_decisao_ao_personal(aluna):
    """CT-35 (TL11): no segundo check-in ruim seguido a decisão é da personal e não há pergunta."""
    _segundo_dia_ruim(aluna)
    ajuste = aluna.treino_do_dia().json()
    assert ajuste["decisao"] == "personal"
    assert ajuste["pergunta"] == ""
    assert "É o segundo dia seguido assim: o ajuste do treino fica com o seu personal" in ajuste["resumo"]


@pytest.mark.bug("BUG-06")
@pytest.mark.xfail(reason="BUG-06: a aluna aplica o treino leve depois que a decisão passou à personal")
def test_ct36_aluno_nao_decide_quando_a_decisao_e_do_personal(aluna):
    """CT-36 (TL12): com a decisão na personal, o aceite da aluna é recusado com HTTP 409."""
    _segundo_dia_ruim(aluna)
    antes = aluna.treino_do_dia().json()
    resposta = aluna.responder_treino_leve(True)
    assert resposta.status_code == 409
    assert mensagem(resposta) == "A decisão de hoje está com o seu personal."
    assert aluna.treino_do_dia().json()["sessao"] == antes["sessao"]
