"""Acesso ao MyoHub usado pelas suítes: endereços, usuários fictícios, datas e operações O1 a O10.

Os nomes das operações seguem o Quadro 6 da Entrega 1 (O1 = registrar check-in, O2 = consultar o
treino do dia etc.), para o teste ler como o caso de teste manual.
"""

from __future__ import annotations

import os
import unicodedata
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import requests

API_URL = os.environ.get("MYOHUB_API", "http://127.0.0.1:8000").rstrip("/")
WEB_URL = os.environ.get("MYOHUB_WEB", "http://localhost:8081").rstrip("/")

# Usuários fictícios do modo de demonstração (Quadro 5 da Entrega 1).
ALUNA = "aluno-demo-regular"  # Ana Ribeiro
PERSONAL = "personal-demo"  # Camila Souza

# O MyoHub conta os dias no fuso do produto (src/treino/domain/tempo.py). O teste usa o mesmo
# calendário: com a data do relógio da máquina, entre 21h e meia-noite o "hoje" do teste já era o
# amanhã do servidor.
FUSO_DO_PRODUTO = ZoneInfo("America/Sao_Paulo")

# Pré-condição P1: o treino do dia da aluna fictícia.
EXERCICIOS_P1 = [
    "Agachamento frontal",
    "Supino reto com halteres",
    "Remada sentada na polia",
    "Elevação lateral",
]

PERGUNTA_TREINO_LEVE = "Quer treinar mais leve hoje?"
MSG_SEM_SINAIS = "Check-in sem sinais de atenção. O treino de hoje segue o plano."
MSG_DATA_FUTURA = "A data não pode ser futura. Escolha hoje ou uma data anterior."

# Check-in "bom" do CT-01, base de quase todos os casos do RF-01.
CHECKIN_CT01 = {"sono_horas": 7.5, "qualidade_sono": 4, "alimentacao": 4, "hidratacao": 4, "estresse": 2}
# Check-in da pré-condição P2 (estresse alto e sono ruim).
CHECKIN_P2 = {"sono_horas": 7, "qualidade_sono": 2, "alimentacao": 4, "hidratacao": 4, "estresse": 4}
# Check-in "ruim" do CT-35 (prontidão baixa).
CHECKIN_RUIM = {"sono_horas": 4.5, "qualidade_sono": 1, "alimentacao": 4, "hidratacao": 4, "estresse": 5}


def hoje() -> date:
    return datetime.now(FUSO_DO_PRODUTO).date()


def dias(n: int) -> str:
    """A data de hoje somada de `n` dias, no formato da API."""
    return (hoje() + timedelta(days=n)).isoformat()


def sem_acento(texto: str) -> str:
    forma = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in forma if not unicodedata.combining(c)).lower()


def esperar_ate(ler, condicao, tempo_limite=30.0, intervalo=0.2):
    """Relê `ler()` até `condicao` valer: espera pelo estado, não por um tempo fixo."""
    import time

    fim = time.monotonic() + tempo_limite
    while True:
        valor = ler()
        if condicao(valor):
            return valor
        if time.monotonic() > fim:
            raise AssertionError(f"condição não atingida em {tempo_limite} s; último valor: {valor!r}")
        time.sleep(intervalo)


def api_no_ar() -> bool:
    try:
        return requests.get(f"{API_URL}/docs", timeout=3).status_code == 200
    except requests.RequestException:
        return False


def reiniciar_base() -> None:
    """Volta a base de demonstração ao estado de fábrica (Quadro 5: base reiniciada antes de cada caso)."""
    resposta = requests.post(f"{API_URL}/app/demo/seed", params={"reinicial": 1}, timeout=60)
    resposta.raise_for_status()


class _Sessao:
    """requests.Session com o endereço da API na frente de cada caminho e tempo-limite padrão."""

    def __init__(self, usuario: str):
        self._sessao = requests.Session()
        self._sessao.headers["X-Demo-Usuario"] = usuario

    def _pedir(self, metodo, caminho, **kwargs):
        kwargs.setdefault("timeout", 30)
        return self._sessao.request(metodo, f"{API_URL}{caminho}", **kwargs)

    def get(self, caminho, **kwargs):
        return self._pedir("GET", caminho, **kwargs)

    def post(self, caminho, **kwargs):
        return self._pedir("POST", caminho, **kwargs)

    def put(self, caminho, **kwargs):
        return self._pedir("PUT", caminho, **kwargs)

    def close(self):
        self._sessao.close()


class Cliente:
    """Um usuário autenticado no modo de demonstração (cabeçalho X-Demo-Usuario)."""

    def __init__(self, usuario: str):
        self.usuario = usuario
        self.http = _Sessao(usuario)

    def fechar(self):
        self.http.close()

    # O1
    def registrar_checkin(self, aluno: str = ALUNA, **campos) -> requests.Response:
        return self.http.post(f"/app/alunos/{aluno}/checkins-diarios", json=campos)

    # O2
    def treino_do_dia(self, aluno: str = ALUNA) -> requests.Response:
        return self.http.get(f"/app/alunos/{aluno}/sessao-do-dia")

    # O3
    def responder_treino_leve(self, aceitar: bool, aluno: str = ALUNA) -> requests.Response:
        return self.http.post(f"/app/alunos/{aluno}/sessao-do-dia/treino-leve", json={"aceitar": aceitar})

    # O4
    def salvar_plano(self, microciclo: dict, versao: int | None, aluno: str = ALUNA) -> requests.Response:
        params = {} if versao is None else {"versao": versao}
        return self.http.put(f"/app/alunos/{aluno}/plano", params=params, json=microciclo)

    # O5
    def aprovar_plano(self, versao: int | None, aluno: str = ALUNA) -> requests.Response:
        params = {} if versao is None else {"versao": versao}
        return self.http.post(f"/app/alunos/{aluno}/plano/aprovar", params=params)

    # O6
    def consultar_plano(self, aluno: str = ALUNA) -> requests.Response:
        return self.http.get(f"/app/alunos/{aluno}/plano")

    # O7
    def registrar_sessao(self, sessao: dict, aluno: str = ALUNA) -> requests.Response:
        return self.http.post(f"/app/alunos/{aluno}/sessoes", json=sessao)

    # O8
    def registrar_medidas(self, aluno: str = ALUNA, **campos) -> requests.Response:
        return self.http.post(f"/app/alunos/{aluno}/medidas", json=campos)

    # O9
    def registrar_peso(self, aluno: str = ALUNA, **campos) -> requests.Response:
        return self.http.post(f"/app/alunos/{aluno}/peso", json=campos)

    # O10
    def rejeitar_plano(self, motivo: str, versao: int | None, aluno: str = ALUNA) -> requests.Response:
        params = {} if versao is None else {"versao": versao}
        return self.http.post(f"/app/alunos/{aluno}/plano/rejeitar", params=params, json={"motivo": motivo})

    # Leitura auxiliar para conferir o que foi gravado
    def checkins(self, aluno: str = ALUNA) -> list[dict]:
        resposta = self.http.get(f"/app/alunos/{aluno}/checkins-diarios")
        resposta.raise_for_status()
        return resposta.json()


def exercicio(ajuste: dict, nome: str) -> dict | None:
    """O exercício `nome` da sessão devolvida por O2/O3, ou None se ele saiu do treino."""
    return next((e for e in ajuste["sessao"]["exercicios"] if e["nome"] == nome), None)


def mensagem(resposta: requests.Response) -> str:
    """A frase de erro que o app mostra: o MyoHub põe `mensagem` no topo de toda resposta de erro."""
    corpo = resposta.json()
    return corpo.get("mensagem") or str(corpo.get("detail", ""))


def campos_com_erro(resposta: requests.Response) -> set[str]:
    """Os campos citados no 422 de validação (loc[-1] de cada erro)."""
    detalhe = resposta.json().get("detail")
    if not isinstance(detalhe, list):
        return set()
    return {str(erro.get("loc", [""])[-1]) for erro in detalhe}


def serie_de_supino(**troca) -> dict:
    """Sessão de treino do CT-04 e CT-19 a CT-21: uma série de supino com 10 x 40 kg, RPE 8, normal."""
    serie = {"repeticoes": 10, "carga_kg": 40, "rpe": 8, "tipo": "normal", **troca}
    return {
        "praticante_id": ALUNA,
        "data": hoje().isoformat(),
        "semana": 1,
        "exercicios": [{"nome": "Supino reto com halteres", "grupo_muscular": "peito", "series": [serie]}],
    }
