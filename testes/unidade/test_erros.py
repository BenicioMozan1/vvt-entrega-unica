"""Unidade: treino.api.erros (a frase de erro que o app mostra)."""

import asyncio
import json
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from treino.api.erros import (
    MENSAGEM_DADOS_INVALIDOS,
    MENSAGEM_INTERNA,
    erro_http,
    mensagem_de_validacao,
    mensagem_do_erro,
    resposta_de_erro_interno,
)


def test_mensagem_do_erro_prefere_a_frase_da_rota():
    assert mensagem_do_erro(409, {"mensagem": "Alguém salvou antes."}) == "Alguém salvou antes."
    assert mensagem_do_erro(404, "Aluno não encontrado.") == "Aluno não encontrado."


def test_mensagem_do_erro_troca_o_texto_do_framework():
    assert mensagem_do_erro(404, "Not Found").startswith("Não foi possível encontrar")
    assert mensagem_do_erro(418, None) == MENSAGEM_INTERNA


def test_validacao_sem_erro_e_campo_sem_faixa():
    assert mensagem_de_validacao([]) == MENSAGEM_DADOS_INVALIDOS
    assert mensagem_de_validacao([{"loc": ("body", "estresse"), "ctx": {}}]) == MENSAGEM_DADOS_INVALIDOS


def test_validacao_usa_a_mensagem_do_validador():
    erro = {"loc": ("body", "data"), "ctx": {"error": ValueError("A data não pode ser futura.")}}
    assert mensagem_de_validacao([erro]) == "A data não pode ser futura."


@pytest.mark.parametrize(("campo", "frase"), [("braco", "Informe o braço"), ("peso_kg", "Informe um peso")])
def test_validacao_de_faixa_cita_o_campo(campo, frase):
    assert mensagem_de_validacao([{"loc": ("body", campo)}]).startswith(frase)


@pytest.mark.bug("BUG-03")
@pytest.mark.xfail(reason="BUG-03: a frase de faixa diz 'entre', mas a faixa exclui os extremos")
def test_validacao_de_faixa_informa_intervalo_aberto():
    assert mensagem_de_validacao([{"loc": ("body", "braco")}]) == "Informe o braço acima de 10 e abaixo de 100 cm."


def test_erro_http_poe_mensagem_e_codigo_no_topo():
    """Mock: o `Request` do Starlette é substituído por um MagicMock; a função não depende dele."""
    excecao = HTTPException(status_code=409, detail={"codigo": "plano_desatualizado", "mensagem": "Recarregue."})
    resposta = asyncio.run(erro_http(MagicMock(), excecao))
    corpo = json.loads(resposta.body)
    assert resposta.status_code == 409
    assert corpo["mensagem"] == "Recarregue." and corpo["codigo"] == "plano_desatualizado"


def test_resposta_de_erro_interno_leva_o_id_da_requisicao():
    corpo = json.loads(resposta_de_erro_interno("req-1").body)
    assert corpo == {"codigo": "erro_interno", "mensagem": MENSAGEM_INTERNA, "request_id": "req-1"}
