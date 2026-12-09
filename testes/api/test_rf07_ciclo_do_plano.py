"""RF-07 Ciclo do plano: CT-37 a CT-41, transições TP1 a TP9 (Quadro 17).

A Entrega 1 numerava as versões a partir de 1. No seed atual o plano aprovado da aluna já tem uma
versão própria, então o teste confere o salto relativo: editar cria a versão seguinte.
"""

import copy

import pytest

from testes.apoio.myohub import mensagem


def _com_repeticoes(plano, repeticoes):
    """Muda a 1ª série do Agachamento frontal, como no CT-37."""
    micro = copy.deepcopy(plano["microciclo"])
    for sessao in micro["sessoes"]:
        for ex in sessao["exercicios"]:
            if ex["nome"] == "Agachamento frontal":
                ex["series"][0]["repeticoes"] = repeticoes
                return micro
    raise AssertionError("pré-condição P4: o plano precisa ter Agachamento frontal")


def _primeira_serie_do_agachamento(plano):
    for sessao in plano["microciclo"]["sessoes"]:
        for ex in sessao["exercicios"]:
            if ex["nome"] == "Agachamento frontal":
                return ex["series"][0]["repeticoes"]
    return None


@pytest.fixture
def rascunho(personal, plano_p4):
    """TP1: a personal edita (8 → 6 repetições) e cria o rascunho na versão seguinte."""
    assert _primeira_serie_do_agachamento(plano_p4) == 8
    resposta = personal.salvar_plano(_com_repeticoes(plano_p4, 6), versao=plano_p4["versao"])
    assert resposta.status_code == 200
    return resposta.json()


def test_ct37_editar_cria_rascunho_e_aluna_continua_no_aprovado(rascunho, plano_p4, aluna):
    """CT-37 (TP1): o rascunho nasce na versão seguinte e a aluna segue vendo o aprovado."""
    assert rascunho["status"] == "rascunho"
    assert rascunho["versao"] == plano_p4["versao"] + 1

    visto = aluna.consultar_plano().json()
    assert visto["status"] == "aprovado"
    assert visto["versao"] == plano_p4["versao"]
    assert _primeira_serie_do_agachamento(visto) == 8


def test_ct37_aluna_nao_ve_rascunho_nem_pedindo_a_visao_do_personal(rascunho, aluna):
    """Regressão do BUG-02: o parâmetro visao=personal não pode expor o rascunho à aluna."""
    visto = aluna.http.get("/app/alunos/aluno-demo-regular/plano", params={"visao": "personal"}).json()
    assert visto["status"] == "aprovado"


def test_ct38_edicao_sobre_versao_desatualizada_e_recusada(personal, rascunho):
    """CT-38 (TP2, TP3): editar de novo gera a versão seguinte; reusar a versão antiga dá 409."""
    v = rascunho["versao"]
    segunda = personal.salvar_plano(_com_repeticoes(rascunho, 7), versao=v)
    assert segunda.status_code == 200
    assert segunda.json()["versao"] == v + 1

    conflito = personal.salvar_plano(_com_repeticoes(rascunho, 5), versao=v)
    assert conflito.status_code == 409
    assert mensagem(conflito) == "Alguém salvou este plano antes de você. Recarregue para ver a versão nova."


def test_ct39_aprovar_rascunho_arquiva_o_vigente(personal, rascunho, aluna):
    """CT-39 (TP4): aprovar o rascunho o torna vigente; a aluna passa a ver 6 repetições."""
    resposta = personal.aprovar_plano(versao=rascunho["versao"])
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "aprovado"

    aprovado = resposta.json()

    visto = aluna.consultar_plano().json()
    assert visto["status"] == "aprovado"
    assert visto["versao"] == aprovado["versao"]
    assert _primeira_serie_do_agachamento(visto) == 6

    # Segundo O5: a proposta já foi aprovada.
    de_novo = personal.aprovar_plano(versao=aprovado["versao"])
    assert de_novo.status_code == 404
    assert mensagem(de_novo).startswith("Não foi possível aprovar: esta proposta já foi aprovada ou rejeitada.")


def test_ct39_aprovar_sem_rascunho_e_recusado(personal, plano_p4):
    """CT-39 (TP5): sem rascunho não há o que aprovar."""
    resposta = personal.aprovar_plano(versao=plano_p4["versao"])
    assert resposta.status_code == 404


def test_ct40_rejeitar_arquiva_o_rascunho(personal, rascunho, aluna, plano_p4):
    """CT-40 (TP6, TP7): rejeitar arquiva o rascunho; a aluna segue no aprovado e ele não pode mais
    ser aprovado."""
    resposta = personal.rejeitar_plano("Aluno pediu para manter o treino atual.", versao=rascunho["versao"])
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "arquivado"

    assert aluna.consultar_plano().json()["versao"] == plano_p4["versao"]
    assert personal.aprovar_plano(versao=rascunho["versao"]).status_code == 404


def test_ct41_aluna_nao_aprova_nem_edita(aluna, personal, rascunho, plano_p4):
    """CT-41 (TP8, TP9): a aluna recebe 404 ao aprovar e ao editar, e o rascunho fica igual."""
    assert aluna.aprovar_plano(versao=rascunho["versao"]).status_code == 404
    assert aluna.salvar_plano(_com_repeticoes(plano_p4, 12), versao=rascunho["versao"]).status_code == 404

    atual = personal.consultar_plano().json()
    assert atual["versao"] == rascunho["versao"]
    assert _primeira_serie_do_agachamento(atual) == 6
