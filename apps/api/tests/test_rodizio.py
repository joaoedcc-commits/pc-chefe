"""Divisao dos nichos e reserva quando o nicho da vez nao tem produto."""
import sqlite3
from datetime import datetime

import pytest

import robo
import rodizio
from modules.pipeline.perfil import serve_ao_nicho


def test_roupa_estilosa_e_metade_e_nao_repete_seguida():
    seq = rodizio._sequencia(dict(rodizio.BASE))
    assert seq.count("masc_camisas") * 2 == len(seq)
    assert all(a != b for a, b in zip(seq, seq[1:] + seq[:1]))


def test_joia_continua_70_prata_30_ouro():
    prata, ouro = rodizio.BASE["masc_prata"], rodizio.BASE["masc_ouro"]
    assert 0.65 <= prata / (prata + ouro) <= 0.75


@pytest.mark.parametrize("da_vez,com_produto,esperado", [
    ("masc_ouro", {"masc_ouro", "masc_camisas"}, ["masc_ouro"]),
    ("masc_ouro", {"masc_camisas"}, ["masc_ouro", "masc_camisas"]),
    ("masc_camisas", {"masc_perfumes"}, ["masc_camisas", "masc_perfumes"]),
    ("masc_ouro", set(), ["masc_ouro", "masc_camisas", "masc_perfumes", "masc_cowboy"]),
])
def test_nicho_vazio_usa_a_reserva(monkeypatch, da_vez, com_produto, esperado):
    tentados, vazios = [], []

    def ciclo(cfg, *a, nicho="", registrar_vazio=True, **k):
        n = nicho or da_vez
        tentados.append(n)
        if nicho:
            assert cfg["palavras_de_busca"] == rodizio.NICHOS[nicho]
        if n in com_produto:
            return {"status": "enviado"}
        vazios.append(registrar_vazio)
        return {"status": "sem_produto"}

    monkeypatch.setattr(robo, "run_cycle", ciclo)
    monkeypatch.setattr(robo, "_nicho_atual", lambda: da_vez)
    robo.publicar_shopee({}, None, None, None, None, datetime(2026, 12, 30, 13), "g", "13:00")
    assert tentados == esperado
    # o horario so e marcado como vazio depois da ultima tentativa
    assert vazios.count(True) == (0 if com_produto else 1)


def test_relogio_nao_conta_como_roupa():
    assert not serve_ao_nicho({"productName": "Relógio Masculino Conjunto Relógio + Pulseira"}, "masc_camisas")


def test_fila_so_anda_quando_o_horario_e_usado(tmp_path, monkeypatch):
    monkeypatch.setattr(rodizio, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    db = sqlite3.connect(tmp_path / "data" / "modamasculina.db")
    db.execute("CREATE TABLE posts (created_at TEXT, slot TEXT)")
    seq, saiu = rodizio._sequencia(rodizio._pesos()), []
    for i in range(len(seq)):
        for _ in range(3):  # varias voltas do plantao no mesmo horario
            rodizio.main()
        saiu.append((tmp_path / "data" / "last_keyword.txt").read_text(encoding="utf-8"))
        db.execute("INSERT INTO posts VALUES (?, ?)", (f"2027-01-{i // 27 + 1:02d}T12:00:00", f"h{i % 27}"))
        db.commit()
    assert saiu == seq
