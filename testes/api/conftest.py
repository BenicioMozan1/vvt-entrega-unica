import pytest

from testes.apoio.myohub import ALUNA, PERSONAL, Cliente


@pytest.fixture(autouse=True)
def _base_limpa(base_limpa):
    yield


@pytest.fixture
def aluna():
    cliente = Cliente(ALUNA)
    yield cliente
    cliente.fechar()


@pytest.fixture
def personal():
    cliente = Cliente(PERSONAL)
    yield cliente
    cliente.fechar()


@pytest.fixture
def plano_p4(personal):
    """Pré-condição P4: plano aprovado da aluna, lido pela personal. Devolve o corpo de O6."""
    resposta = personal.consultar_plano()
    assert resposta.status_code == 200
    plano = resposta.json()
    assert plano["status"] == "aprovado", "pré-condição P4: o plano da aluna precisa estar aprovado"
    assert len(plano["microciclo"]["sessoes"]) == 3, "pré-condição P4: plano de 3 dias"
    return plano
