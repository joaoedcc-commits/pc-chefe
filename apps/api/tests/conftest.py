"""Os testes nao podem depender do nicho em que o robo parou (data/last_keyword.txt)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def nicho_neutro(monkeypatch):
    from modules.pipeline import pipeline
    monkeypatch.setattr(pipeline, "_nicho_atual", lambda: "modamasculina")
