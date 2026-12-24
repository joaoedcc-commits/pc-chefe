import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from modules.shopee import client  # noqa: E402


class Resposta:
    status_code = 200

    def __init__(self, dados):
        self.dados = dados

    def json(self):
        return self.dados


ERRO = {"errors": [{"message": "error [10000]: System Error", "extensions": {"code": 10000}}]}


def _cliente(monkeypatch, respostas):
    monkeypatch.setattr(client.time, "sleep", lambda s: None)
    monkeypatch.setattr(client.httpx, "post", lambda *a, **k: Resposta(respostas.pop(0)))
    return client.ShopeeClient("id", "segredo")


def test_falha_passageira_tenta_de_novo(monkeypatch):
    assert _cliente(monkeypatch, [ERRO, {"data": {"ok": 1}}]).query("q") == {"ok": 1}


def test_falha_que_persiste_vira_erro(monkeypatch):
    with pytest.raises(client.ShopeeError):
        _cliente(monkeypatch, [ERRO, ERRO, ERRO]).query("q")
