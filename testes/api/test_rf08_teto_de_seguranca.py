"""RF-08 Teto de segurança: CT-05, CT-06 (grafia do grupo) e CT-22 (fronteira de 20 séries)."""

import copy

import pytest

from testes.apoio.myohub import sem_acento


def _series(n, repeticoes=10):
    return [{"repeticoes": repeticoes, "rpe_alvo": 7.5, "descanso_seg": 90}] * n


def _sem_peito(plano):
    micro = copy.deepcopy(plano["microciclo"])
    for sessao in micro["sessoes"]:
        sessao["exercicios"] = [e for e in sessao["exercicios"] if sem_acento(e["grupo_muscular"]) != "peito"]
    return micro


def _supino_por_dia(plano, series_por_dia, grafias=("peito", "peito", "peito")):
    micro = _sem_peito(plano)
    for sessao, n, grupo in zip(micro["sessoes"], series_por_dia, grafias, strict=True):
        sessao["exercicios"].append({"nome": "Supino reto com halteres", "grupo_muscular": grupo, "series": _series(n)})
    return micro


def _violacoes(resposta):
    detalhe = resposta.json().get("detail", {})
    return [sem_acento(v) for v in detalhe.get("violacoes", [])] if isinstance(detalhe, dict) else []


def test_ct05_grupo_sem_acento_conta_no_mesmo_teto(personal, plano_p4):
    """CT-05: 3 x Cadeira extensora (5 séries, grupo "quadriceps") somam 21 séries de quadríceps."""
    micro = copy.deepcopy(plano_p4["microciclo"])
    for sessao in micro["sessoes"]:
        sessao["exercicios"].append(
            {"nome": "Cadeira extensora", "grupo_muscular": "quadriceps", "series": _series(5, 12)}
        )
    resposta = personal.salvar_plano(micro, versao=plano_p4["versao"])
    assert resposta.status_code == 422
    assert "volume_limitado:quadriceps:21:20" in _violacoes(resposta)
    assert personal.consultar_plano().json()["status"] == "aprovado"  # O5 não tem rascunho para aprovar


def test_ct06_maiusculas_diferentes_contam_no_mesmo_teto(personal, plano_p4):
    """CT-06: 3 x 8 séries de supino com o grupo escrito peito, Peito e PEITO somam 24."""
    micro = _supino_por_dia(plano_p4, (8, 8, 8), ("peito", "Peito", "PEITO"))
    resposta = personal.salvar_plano(micro, versao=plano_p4["versao"])
    assert resposta.status_code == 422
    assert "volume_limitado:peito:24:20" in _violacoes(resposta)


@pytest.mark.parametrize(
    ("series_por_dia", "esperado"),
    [((7, 6, 6), 200), ((7, 7, 6), 200), ((7, 7, 7), 422)],
    ids=["19_series", "20_series", "21_series"],
)
def test_ct22_fronteira_de_20_series_semanais(personal, plano_p4, series_por_dia, esperado):
    """CT-22: 19 e 20 séries semanais de peito passam; 21 é recusado com volume_limitado:peito:21:20."""
    resposta = personal.salvar_plano(_supino_por_dia(plano_p4, series_por_dia), versao=plano_p4["versao"])
    assert resposta.status_code == esperado
    if esperado == 422:
        assert "volume_limitado:peito:21:20" in _violacoes(resposta)
