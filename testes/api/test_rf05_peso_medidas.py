"""RF-05 Peso e medidas: CT-16 e CT-17 pela API (CT-18, pela tela, está na suíte de UI)."""

import pytest

from testes.apoio.myohub import hoje, mensagem

MSG_BRACO = "Informe o braço acima de 10 e abaixo de 100 cm."
MSG_PESO = "Informe um peso acima de 20 e abaixo de 350 kg."


@pytest.mark.parametrize(
    ("braco", "esperado"),
    [(9.9, 422), (10, 422), (10.1, 200), (99.9, 200), (100, 422), (100.1, 422)],
)
def test_ct16_limites_do_braco(aluna, braco, esperado):
    """CT-16: braço acima de 10 e abaixo de 100 cm; os extremos ficam de fora."""
    resposta = aluna.registrar_medidas(data=hoje().isoformat(), braco=braco)
    assert resposta.status_code == esperado
    if esperado == 200:
        assert resposta.json()["braco"] == braco


@pytest.mark.parametrize(
    ("peso", "esperado"),
    [(19.9, 422), (20, 422), (20.1, 200), (349.9, 200), (350, 422), (350.1, 422)],
)
def test_ct17_limites_do_peso(aluna, peso, esperado):
    """CT-17: peso acima de 20 e abaixo de 350 kg; os extremos ficam de fora."""
    resposta = aluna.registrar_peso(data=hoje().isoformat(), peso_kg=peso)
    assert resposta.status_code == esperado
    if esperado == 200:
        assert resposta.json()["peso_kg"] == peso


@pytest.mark.bug("BUG-03")
@pytest.mark.xfail(reason="BUG-03: a mensagem diz 'entre 10 e 100', como se os extremos valessem")
@pytest.mark.parametrize("braco", [10, 100])
def test_ct16_mensagem_informa_o_intervalo_aberto(aluna, braco):
    resposta = aluna.registrar_medidas(data=hoje().isoformat(), braco=braco)
    assert mensagem(resposta) == MSG_BRACO


@pytest.mark.bug("BUG-03")
@pytest.mark.xfail(reason="BUG-03: a mensagem diz 'entre 20 e 350', como se os extremos valessem")
@pytest.mark.parametrize("peso", [20, 350])
def test_ct17_mensagem_informa_o_intervalo_aberto(aluna, peso):
    resposta = aluna.registrar_peso(data=hoje().isoformat(), peso_kg=peso)
    assert mensagem(resposta) == MSG_PESO


def test_peso_com_data_futura_e_recusado(aluna):
    """Regressão do BUG-04: o registro de peso já recusa data futura (é a referência do defeito)."""
    from testes.apoio.myohub import MSG_DATA_FUTURA, dias

    resposta = aluna.registrar_peso(data=dias(2), peso_kg=70)
    assert resposta.status_code == 422
    assert mensagem(resposta) == MSG_DATA_FUTURA
