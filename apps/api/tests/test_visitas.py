"""Testes da leitura do relatorio de conversoes (subId e deducao pelo produto)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import checar_visitas as cv  # noqa: E402


def test_subid_com_separadores_vazios():
    # a Shopee devolve o subId assim, e antes isso caia em "sem_marca"
    assert cv.nicho_da_conversao("masccamisas----", []) == ("masc_camisas", "subId")


def test_subid_sem_underline_volta_ao_nicho():
    assert cv.nicho_da_conversao("masccalcados----", []) == ("masc_calcados", "subId")


def test_link_antigo_sem_subid_deduz_pelo_produto():
    nomes = ["Kit 3 Camiseta Masculina Básica"]
    assert cv.nicho_da_conversao("----", nomes) == ("masc_camisetas", "nome")


def test_produto_desconhecido_fica_sem_marca():
    assert cv.nicho_da_conversao("----", ["Calça Jeans Masculina Slim"]) == ("masc_calcas", "nome")
    assert cv.nicho_da_conversao("----", ["Zzz produto sem palavra de nicho"]) == ("sem_marca", "sem_marca")


def test_multiplicador_sobe_quem_vende_mais_por_post():
    ordem = ["a", "b"]
    pesos = cv.multiplicadores({"a": 4}, {"a": 20, "b": 20}, ordem)
    assert pesos["a"] > 1
    assert pesos["b"] < 1


def test_sem_conversao_nao_mexe_no_rodizio():
    assert cv.multiplicadores({}, {"a": 10}, ["a", "b"]) == {}


def test_clique_por_post_sobe_quem_tem_mais_clique():
    ordem = ["a", "b"]
    pesos = cv.multiplicadores_cliques({"a": 12}, {"a": 20, "b": 20}, ordem)
    assert pesos["a"] > 1
    assert pesos["b"] == 1


def test_clique_sem_post_nao_mexe():
    assert cv.multiplicadores_cliques({"a": 5}, {}, ["a", "b"]) == {}


def test_importar_cliques_le_sub_id_com_separadores(tmp_path=None):
    import importar_cliques as ic
    assert ic.nicho_do_sub("mascperfumes----") == "masc_perfumes"
    assert ic.nicho_do_sub("masccalcados----") == "masc_calcados"
    assert ic.nicho_do_sub("----") is None


def test_importar_cliques_junta_janelas_sem_contar_duas_vezes(tmp_path):
    import importar_cliques as ic
    cab = "ID dos Cliques,Tempo dos Cliques,Regi\u00e3o dos Cliques,Sub_id,Referenciador\n"
    (tmp_path / "cliques_1.csv").write_text(
        cab + "a1,2026-12-05 10:00:00,Brazil,masccamisas----,Others\n"
              "a2,2026-12-05 11:00:00,Brazil,----,Others\n", encoding="utf-8")
    (tmp_path / "cliques_2.csv").write_text(
        cab + "a2,2026-12-05 11:00:00,Brazil,----,Others\n"
              "a3,2026-12-06 09:00:00,Brazil,mascperfumes----,Others\n", encoding="utf-8")
    dados = ic.resumir([str(tmp_path)])
    assert dados["total"] == 3  # a2 aparece nos dois arquivos e conta uma vez
    assert dados["por_nicho"] == {"masc_camisas": 1, "masc_perfumes": 1}


def test_subid_com_nicho_e_item():
    # link novo: subIds = [nicho, itemId] -> "masccamisas-1234567890----"
    assert cv.nicho_da_conversao("masccamisas-1234567890----", []) == ("masc_camisas", "subId")
    assert cv.nicho_da_conversao("masccalcados-9876543210---", []) == ("masc_calcados", "subId")


def test_importar_cliques_conta_clique_por_item(tmp_path):
    import importar_cliques as ic
    cab = "ID dos Cliques,Tempo dos Cliques,Regi\u00e3o dos Cliques,Sub_id,Referenciador\n"
    (tmp_path / "cliques_1.csv").write_text(
        cab + "a1,2026-12-05 10:00:00,Brazil,masccamisas-111----,Others\n"
              "a2,2026-12-05 11:00:00,Brazil,masccamisas-111----,Others\n"
              "a3,2026-12-05 12:00:00,Brazil,masccamisas-222----,Others\n"
              "a4,2026-12-05 13:00:00,Brazil,----,Others\n", encoding="utf-8")
    dados = ic.resumir([str(tmp_path)])
    assert dados["por_nicho"] == {"masc_camisas": 3}
    assert dados["por_item"] == {"111": 2, "222": 1}
    assert ic.item_do_sub("masccamisas-111----") == "111"
    assert ic.item_do_sub("masccamisas----") is None


def test_venda_do_bolso_feliz_nao_entra_na_conta_deste_grupo():
    assert cv.nicho_da_conversao("perfumes-123----", ["Perfume Masculino 100ml"]) == ("outro_robo", "outro_robo")
