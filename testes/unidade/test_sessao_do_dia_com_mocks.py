"""Unidade com dublês: a rota do treino do dia (treino.api.rotas.sessoes._ajuste_de_hoje).

O repositório (Supabase, dependência externa) é trocado por um `Mock`, e o relógio do produto
(`hoje_local`) e a leitura do plano aprovado por `patch`. Assim a rota é testada sozinha: sem banco,
sem servidor e num dia fixo (terça-feira, 22/09/2026, a data de referência da Entrega 1).
"""

from datetime import date
from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException
from treino.api.rotas import sessoes
from treino.domain.models import Microciclo

TERCA = date(2026, 9, 22)  # isoweekday() == 2


@pytest.fixture
def plano(sessao_p1):
    return Mock(microciclo=Microciclo(semana=1, tipo_ajuste="manutencao", sessoes=[sessao_p1]))


@pytest.fixture
def repo():
    repositorio = Mock(name="SupabaseRepo")
    repositorio.buscar_praticante.return_value = None
    return repositorio


def _chamar(repo, plano):
    with (
        patch.object(sessoes, "hoje_local", return_value=TERCA),
        patch.object(sessoes, "ultimo_plano_aprovado", return_value=plano) as leitura,
        patch.object(sessoes, "_praticante_ou_none", return_value=None),
    ):
        resultado = sessoes._ajuste_de_hoje(repo, "a1")
    leitura.assert_called_once_with(repo, "a1")
    return resultado


def test_sem_checkin_devolve_a_sessao_do_plano(repo, plano, sessao_p1):
    repo.buscar_checkin_diario.return_value = None
    ajuste = _chamar(repo, plano)
    repo.buscar_checkin_diario.assert_called_once_with("a1", "2026-09-22")
    assert ajuste.sessao == sessao_p1 and ajuste.regras_acionadas == []


def test_com_checkin_ruim_de_ontem_e_de_hoje_a_decisao_e_do_personal(repo, plano, checkin):
    hoje = checkin(estresse=5, sono_horas=4.5, qualidade_sono=1)
    ontem = hoje.model_copy(update={"data": date(2026, 9, 21)})
    amanha = hoje.model_copy(update={"data": date(2026, 9, 23)})  # data futura não conta
    repo.buscar_checkin_diario.return_value = hoje
    repo.listar_checkins_diarios.return_value = [hoje, ontem, amanha]
    ajuste = _chamar(repo, plano)
    assert ajuste.decisao == "personal"


def test_sem_plano_aprovado_responde_404(repo):
    with pytest.raises(HTTPException) as erro:
        _chamar(repo, None)
    assert erro.value.status_code == 404
    repo.buscar_checkin_diario.assert_not_called()


def test_dia_sem_treino_responde_404(repo, plano, sessao_p1):
    plano.microciclo = Microciclo(semana=1, tipo_ajuste="manutencao", sessoes=[sessao_p1.model_copy(update={"dia": 5})])
    with pytest.raises(HTTPException) as erro:
        _chamar(repo, plano)
    assert erro.value.detail == "Nenhum treino programado para hoje."
