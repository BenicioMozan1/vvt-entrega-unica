"""RF-06 Registro de séries: CT-04 (tipo de série) e CT-19 a CT-21 (valor-limite)."""

import pytest

from testes.apoio.myohub import serie_de_supino


@pytest.mark.parametrize(("tipo", "esperado"), [("dropset", 200), ("cluster", 422)])
def test_ct04_tipo_de_serie(aluna, tipo, esperado):
    """CT-04: tipos válidos (normal, aquecimento, dropset, falha) passam; outro texto é recusado."""
    resposta = aluna.registrar_sessao(serie_de_supino(tipo=tipo))
    assert resposta.status_code == esperado
    if esperado == 200:
        assert resposta.json()["exercicios"][0]["series"][0]["tipo"] == tipo


@pytest.mark.parametrize(
    ("carga", "esperado"),
    [(-0.5, 422), (0, 200), (0.5, 200), (499.5, 200), (500, 200), (500.5, 422)],
)
def test_ct19_limites_da_carga(aluna, carga, esperado):
    assert aluna.registrar_sessao(serie_de_supino(carga_kg=carga)).status_code == esperado


@pytest.mark.parametrize(
    ("rpe", "esperado"),
    [
        (-0.5, 422),
        (0, 200),
        pytest.param(
            0.5,
            200,
            marks=[
                pytest.mark.bug("BUG-07"),
                pytest.mark.xfail(reason="BUG-07: RPE 0,5 é recusado, mas o RF-06 aceita RPE de 0 a 10"),
            ],
        ),
        (9.5, 200),
        (10, 200),
        (10.5, 422),
    ],
)
def test_ct20_limites_do_rpe(aluna, rpe, esperado):
    assert aluna.registrar_sessao(serie_de_supino(rpe=rpe)).status_code == esperado


@pytest.mark.parametrize(
    ("repeticoes", "esperado"),
    [(-1, 422), (0, 200), (1, 200), (10.5, 422), (499, 200), (500, 200), (501, 422)],
)
def test_ct21_limites_das_repeticoes(aluna, repeticoes, esperado):
    """CT-21: repetições inteiras de 0 a 500, e o valor não inteiro 10,5 (CE36)."""
    assert aluna.registrar_sessao(serie_de_supino(repeticoes=repeticoes)).status_code == esperado
