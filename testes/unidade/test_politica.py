"""Unidade: treino.domain.politica (quem decide cada mudança)."""

import pytest
from treino.domain.politica import POLITICA, quem_decide, tipo_da_alternativa, tipo_do_ajuste_do_dia


@pytest.mark.parametrize(
    ("regras", "tipo"),
    [
        (["AD-01"], "dor_no_dia"),
        (["AD-03", "AD-05"], "dor_no_dia"),  # dor tem prioridade sobre a recuperação
        (["AD-05"], "checkin_ruim_pontual"),
        (["AD-05", "AD-06"], "checkin_ruim_pontual"),
        (["AD-07", "AD-08"], None),
        (["AD-09"], None),
    ],
)
def test_tipo_do_ajuste_do_dia(regras, tipo):
    assert tipo_do_ajuste_do_dia(regras) == tipo


def test_quem_decide_cada_tipo():
    assert quem_decide("dor_no_dia") == "automatico"
    assert quem_decide("checkin_ruim_pontual") == "aluno"
    assert quem_decide("checkin_ruim_seguido") == "personal"
    assert quem_decide("proposta_semanal") == "personal"


def test_tipo_desconhecido_fica_com_o_personal():
    assert quem_decide("qualquer_coisa_nova") == "personal"


@pytest.mark.parametrize(
    ("dentro", "pre", "esperado"),
    [
        (False, True, "alternativa_fora_do_limite"),
        (True, True, "alternativa_pre_aprovada"),
        (True, False, "alternativa_sem_aprovacao_previa"),
    ],
)
def test_tipo_da_alternativa(dentro, pre, esperado):
    assert tipo_da_alternativa(dentro, pre) == esperado
    assert esperado in POLITICA
