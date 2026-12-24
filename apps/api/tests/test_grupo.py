import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("LLM_PROVIDER", "ollama")

from robo import conferir_grupo  # noqa: E402


class WA:
    def groups(self):
        return [{"id": "1@g.us", "nome": "Bolso Feliz"}, {"id": "2@g.us", "nome": "PC  Chefe"}]


def test_grupo_certo_passa():
    assert conferir_grupo(WA(), "2@g.us", "PC CHEFE") == ""


def test_outro_grupo_ou_id_desconhecido_barra_sem_mostrar_o_id():
    for gid in ("1@g.us", "9@g.us", ""):
        motivo = conferir_grupo(WA(), gid, "PC CHEFE")
        assert motivo and "@g.us" not in motivo and "Bolso" not in motivo
