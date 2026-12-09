"""Testes de unidade: importam os módulos do MyoHub da cópia local em ./myohub (sem servidor)."""

import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
for caminho in (RAIZ / "myohub" / "src", RAIZ / "myohub"):
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))

from treino.domain.aplicativo import CheckinDiario  # noqa: E402
from treino.domain.models import ExercicioPrescrito, Serie, Sessao  # noqa: E402


def _ex(nome, grupo, series=3, rpe=8.0, descanso=90):
    return ExercicioPrescrito(
        nome=nome,
        grupo_muscular=grupo,
        series=[Serie(repeticoes=10, rpe_alvo=rpe, descanso_seg=descanso) for _ in range(series)],
    )


@pytest.fixture
def sessao_p1():
    """A sessão da pré-condição P1, montada direto no modelo do domínio."""
    return Sessao(
        dia=2,
        foco="Corpo inteiro",
        exercicios=[
            _ex("Agachamento frontal", "quadríceps"),
            _ex("Supino reto com halteres", "peito", rpe=7.5),
            _ex("Remada sentada na polia", "costas", rpe=7.5),
            _ex("Elevação lateral", "ombros", rpe=7.0),
        ],
    )


@pytest.fixture
def checkin():
    def fazer(**campos):
        base = dict(sono_horas=7.5, qualidade_sono=4, alimentacao=4, hidratacao=4, estresse=2)
        base.update(campos)
        return CheckinDiario(
            id="c1", aluno_id="a1", data=date(2026, 9, 22), criado_em=datetime(2026, 9, 22, tzinfo=UTC), **base
        )

    return fazer
