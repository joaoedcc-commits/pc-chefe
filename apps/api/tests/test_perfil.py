"""So moda masculina e perfume masculino passam. Titulos no estilo dos da Shopee."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import rodizio  # noqa: E402
from modules import settings  # noqa: E402
from modules.pipeline.perfil import no_perfil, serve_ao_nicho  # noqa: E402

PASSA = [
    "Kit 5 Camisetas Masculinas Básicas Algodão", "Calça Jeans Masculina Slim com Elastano",
    "Tênis Masculino Casual Leve", "Carteira Masculina Porta Cartão Couro", "Relógio Masculino Quartz",
    "Jaqueta Corta Vento Masculina Lisa", "Perfume Árabe Masculino 100ml EDP", "Deo Colônia Masculina Amadeirada",
    "Eau de Parfum for Men 100ml", "Camisa Segunda Pele Masculina", "Camiseta Masculina Unissex Oversized",
    "Perfume Masculino Homem Aranha", "Bota Texana Masculina Bico Quadrado", "Fivela Country Touro Prata",
    "Chapéu Cowboy Americano Preto Masculino", "Boné Country Aba Curva", "Cinto Country com Fivela Rodeio",
    "Calça Jeans Country Masculina", "Bracelete Masculino Aço Inox", "Kit Corrente + Pulseira Masculina Banhada",
    "Escapulário Masculino Prata",
]
BARRA = [
    "KIT BODY SPLASH MASCULINO BARBARIUS E MIDTOWN 200ML - PRIMACIAL PERFUME", "Bodysplash Masculino Perfume",
    "Body-Splash Homem Colônia", "Kit Perfume Masculino + Body Splach", "Splash Corporal Masculino Perfume",
    "Perfume Body Mist Masculino",
    "Perfume Feminino Floral 100ml", "Perfume Masculino e Feminino Kit", "Vestido Longo Floral",
    "Perfume Importado 100ml", "Camiseta Básica Algodão", "Camiseta Infantil Masculina", "Tênis Masculino Infantil",
    "Chapéu Country Gypsy palha durinha aba modelável praia rodeio sertanejo verão lançamento",
    "Chapéu Country Americano Cowboy Rodeio Barretos Sertanejo", "Chapéu Cowboy Australiano Sertanejo Rodeio Agro Ana Castela",
    "Chapéu Lauana Prado Cravo Sertanejo Barretos Club21 Country Unissex", "Boné Country Rosa Strass",
    "Bota Texana Feminina", "Bota Texana Country", "Chapéu Cowboy Festa Fantasia", "Chapéu Country Cowgirl",
    "Brinco Feminino Argola", "Corrente Portuguesa Dourada", "Fivela de Cabelo Country", "Chapéu Cowboy Infantil", "Fivela para Bolsa",
    "Camiseta Homem Aranha", "Barbeador Elétrico Masculino", "Máquina Corta Cabelo Masculino",
    "Porta Relógio Masculino 6 Lugares", "Organizador de Perfumes Masculino", "Óculos de Sol masculino e feminina3", "Shampoo Masculino Anticaspa",
    "Anel Peniano Masculino", "Air Fryer 4L", "Conjunto Tal Pai Tal Filho Masculino",
    "Camiseta Masculina Natal Papai Noel", "Perfume para Carro Masculino", "",
]


@pytest.mark.parametrize("nome", PASSA)
def test_passa(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", BARRA)
def test_barra(nome):
    assert not no_perfil({"productName": nome})


def test_rodizio_passa_por_todos_os_nichos_sem_mexer_no_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(rodizio, "ROOT", tmp_path)
    monkeypatch.setattr(settings, "ROOT", tmp_path)
    original = json.dumps({"modo": "teste", "palavras_de_busca": ["x"]})
    (tmp_path / "settings.json").write_text(original, encoding="utf-8")
    vistos = []
    for usados in range(sum(rodizio._pesos().values())):
        monkeypatch.setattr(rodizio, "_horarios_usados", lambda: usados)  # um horario usado por vez
        rodizio.main()
        nicho = (tmp_path / "data" / "last_keyword.txt").read_text(encoding="utf-8")
        assert settings.load_settings()["palavras_de_busca"] == rodizio.NICHOS[nicho]
        vistos.append(nicho)
    assert set(vistos) == set(rodizio.ATIVOS)
    assert all(a != b for a, b in zip(vistos, vistos[1:]))
    assert (tmp_path / "settings.json").read_text(encoding="utf-8") == original


@pytest.mark.parametrize("nome,preco", [
    ("Kit 2 Perfumes Ferrari Black + Red Masculino 100ml", "34.13"), ("Perfume Masculino Arabe Asaad 100ml", 29.99),
    ("Perfume Sauvage Dior Masculino 100ml", 89.9), ("KIT 5 PERFUMES MASCULINO IMPORTADO 100ML", 122.9),
    ("Perfume Contratipo Scandal Masculino", 183), ("Perfumes Brand Collection Masculino 25ml", 48.95),
])
def test_barra_perfume_com_preco_de_imitacao(nome, preco):
    assert not no_perfil({"productName": nome, "price": preco})


@pytest.mark.parametrize("nome,preco", [
    ("Miniatura Deo Colônia Masculino Kaiak Sonar 25 ml", 38.58), ("Le Parfum AUDACITY masculino 75ml", 35.9),
    ("Perfume Deo Colônia Lescent N13 FEROCE PROVENCE Masculino", 49.9), ("Eudora Club 6 Voyage Deo-colônia Masculino", 112.99),
    ("Nautica Voyage Masculino Eau de Toilette 100ml", 79.99), ("Perfume Dior Sauvage Masculino 60ml", 450),
    ("Perfume Masculino Lattafa Asad 100ml", 189.9), ("Camisa Polo Lacoste Masculina", 59.9),
])
def test_perfume_legitimo_e_roupa_continuam(nome, preco):
    assert no_perfil({"productName": nome, "price": preco})


@pytest.mark.parametrize("nome", [
    "Camisa Social Masculina Manga Longa Não Amassa Slim Estilosa BROSSARD Blusa Respirável Impermeável",
    "BROSSARD Camisa Social Masculina Manga Curta Slim Fit Blusa Não amassa Algodão Trabalho",
    "Camisa Branca Masculina Slim Fit Manga Longa Premium Elegante Esporte Fino Blusa Casual de Botão",
    "Camisa Masculina Social Manga Longa Premium Slim Fit Casual com Botão Esporte Fino",
    "Blusa Social Lisa Masculina Algodão Camisa De Trabalho", "Kit 3 Camisa Masculinas Social Casual Slim Manga Longa",
    "Kit Calça E Camisa Masculina Social Slim Para Congresso E Trabalho",
])
def test_camisa_social_de_botao_fica_fora(nome):
    assert not no_perfil({"productName": nome, "price": 60})


@pytest.mark.parametrize("nome", [
    "Kit 3 Polo Italiana texturizada sem botão, manga slim Camisa Polo Masculino Luxo",
    "No.33 Conjunto Masculino Verão Camisa Manga Curta + Bermuda Canelada Casual Premium",
    "Camiseta Masculina Tricô Modal Social Esporte Fino Poliamida",
    "Camisa Masculina Gola Polo com Zíper Tricô Premium Manga Curta Elegante Moderna Social Esporte Fino",
    "Camisa Manga Curta Gola Padre Masculina Festa Trabalho camiseta botão balada role social esporte fino",
    "Camisa Xadrez Manga Longa Masculina Social Country Bordada", "Calça Social Masculina Slim",
    "Sapato Social Masculino", "Camisa Térmica Segunda Pele Manga Longa Masculina",
])
def test_esporte_fino_e_outros_continuam(nome):
    assert no_perfil({"productName": nome, "price": 60})


@pytest.mark.parametrize("nome,nicho", [
    ("Corrente Fina Masculina Prata 925", "masc_prata"), ("Corrente Masculina Pingente Cruz Ouro/Prata", "masc_prata"),
    ("Corrente Masculina 2mm Banhada a Ouro 18k", "masc_ouro"), ("Pulseira Masculina Fina Dourada", "masc_ouro"),
    ("Relógio Masculino Quartz", "masc_acessorios"), ("Carteira Masculina Couro", "masc_acessorios"),
    ("Boné Masculino Aba Curva", "masc_acessorios"), ("Óculos de Sol Masculino", "masc_acessorios"),
    ("Bota Texana Masculina", "masc_cowboy"), ("Cinto Country com Fivela Prata", "masc_cowboy"),
    ("Conjunto Masculino Canelado", "masc_camisas"), ("Perfume Masculino 100ml", "masc_perfumes"),
])
def test_cada_oferta_serve_so_ao_seu_nicho(nome, nicho):
    assert [n for n in rodizio.ATIVOS if serve_ao_nicho({"productName": nome}, n)] == [nicho]


@pytest.mark.parametrize("nome", [
    "Kit Cueca Boxer Masculina", "Meia Masculina Cano Alto", "Pijama Masculino Longo", "Tênis Masculino Casual",
    "Pulseira Masculina Couro",
])
def test_o_que_saiu_do_rodizio_nao_serve_a_nenhum_nicho(nome):
    assert not any(serve_ao_nicho({"productName": nome}, n) for n in rodizio.ATIVOS)


def test_prata_e_ouro_ficam_em_70_30_mesmo_com_multiplicador(tmp_path, monkeypatch):
    monkeypatch.setattr(rodizio, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / rodizio.PESO_ARQUIVO).write_text(
        json.dumps({"masc_ouro": 5, "masc_camisas": 5, "masc_intima": 5}), encoding="utf-8")
    pesos = rodizio._pesos()
    assert abs(pesos["masc_prata"] / (pesos["masc_prata"] + pesos["masc_ouro"]) - 0.7) < 0.02  # "uns 70%"
    assert set(pesos) == set(rodizio.ATIVOS)
    seq = rodizio._sequencia(pesos)
    assert all(a != b for a, b in zip(seq, seq[1:]))


def test_camiseta_country_estampada_pausada():
    assert "masc_country" not in rodizio.ATIVOS and "masc_country" in rodizio.NICHOS


@pytest.mark.parametrize("nome,nicho", [
    ("Tênis masculino e feminino casual moderno elegante premium leve confortável macio promoção", "masc_sapatos"),
    ("Tênis masculino e feminino casual premium em camurça leve confortável macio envio imediato", "masc_sapatos"),
    ("Tênis Casual Masculino Camurça Premium Sola Reta", "masc_sapatos"),
    ("Kit 2 Bonés New York NY Bordado | Feminino Masculino | Premium | Aba Curva", "masc_bones"),
])
def test_unissex_so_nos_estilos_que_o_dono_mandou(nome, nicho):
    p = {"productName": nome}
    assert no_perfil(p)
    assert [n for n in rodizio.ATIVOS if serve_ao_nicho(p, n)] == [nicho]


@pytest.mark.parametrize("nome", [
    "Tenis Feminino kn Cadarço Grosso Camurça Feminino Masculino", "Tênis Casual Masculino e Feminino Confortável",
    "Boné de Tela Trucker Aba Curva Masculino Feminino", "Tênis Feminino Camurça",
    "Tênis Masculino Camurça Feminino Básico Dia a Dia Leve Casual Premium", "Boné NY Feminino",
    "Tênis Infantil Masculino e Feminino Camurça", "Boné NY Rosa Masculino Feminino",
])
def test_outros_unissex_continuam_fora(nome):
    assert not no_perfil({"productName": nome})


def test_so_o_tenis_do_estilo_aceita_50_vendas():
    from modules.pipeline.pipeline import _filters
    cfg = {"comissao_minima": 0.05, "nota_minima": 4.7, "vendas_minimas": 100, "preco_minimo": 10, "preco_maximo": 500}
    minimos = {n: _filters(cfg, n).min_sales for n in rodizio.ATIVOS}
    assert minimos.pop("masc_sapatos") == 50
    assert set(minimos.values()) == {100}


@pytest.mark.parametrize("nome", [
    "Tenis Bota Adventure Nobuck Camurça Masculino", "Tênis Mocassim Masculino Camurça Sola Alta",
    "Tênis Tesla Coil Masculino Camurça Bordado",
])
def test_outro_modelo_de_camurca_nao_entra_no_tenis(nome):
    assert not serve_ao_nicho({"productName": nome}, "masc_sapatos")


@pytest.mark.parametrize("nome", [
    "Bermuda Jortz Baggy Balão Streetwear Oversized Arte Japones Baggy Drip Estilosa Diferenciada Y2K Larga Shorts Masculina",
    "Bermuda Masculina Jeans Grafite Larga Streetwear Oversized", "Jorts dazzling larga festival masculino",
    "Bermuda Bermudão Masculina Folgado Lisa", "Bermuda Sarja baggy Masculina Shorts",
])
def test_bermuda_larga_fica_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Bermuda Masculina Sarja Premium Casual", "Kit 2 Bermudas Shorts Masculino Tactel Mauricinho Praia",
    "KIT 2 Bermuda Cargo Masculina Plus size P ao G3 com 5 Bolsos", "bermuda masculinas jeans estilo jogador estilosa",
    "Conjunto Masculino Camiseta Oversized e Bermuda", "Calça Jeans Baggy Masculina",
])
def test_outras_bermudas_continuam(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Kit 3 Camisetas Camisas Masculinas Long Line Blusas Estilosas Lisa", "Camiseta Masculina Longline Skull",
    "Camiseta Alongada Biker Destroyed Masculina", "Camiseta Masculina Slim Barra Arredondada",
    "Cardigan Masculino Swag Sobretudo",
])
def test_camiseta_long_line_fica_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Kit 3 Camisetas Masculinas Lisas Algodão", "Camiseta Oversized Masculina", "Camiseta Masculina Gola Redonda",
    "Suéter Masculino Tricô Manga Longa Liso", "Camiseta Masculina Gola Alongada Ribana",
])
def test_outras_camisetas_continuam(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Blusa Moletom Masculina Honda Esportiva Moto Grau Estilosa", "Blusa Moletom Masculina TRIUMP Esportiva",
    "Moletom Canguru Masculino Streetwear Grau 244", "Moletom Canguru Masculino Estampado Luxo BMW",
])
def test_moletom_de_moto_fica_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Moletom Masculino Slim Gola Alta com Zíper Premium Liso Inverno", "Moletom Masculino Canguru com Capuz Liso",
    "Sueter tricot masculino casaco blusa de frio gola redonda básico", "Bermuda Moletom Masculina Lisa",
])
def test_outros_moletons_continuam(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Camiseta Estampada Anjos Estilosa Streetwear Malha Diferenciada Top Algodão Moda Masculina",
    "Camiseta Masculina Estampada Anjo Blessed - Algodão Premium", "Camiseta São Miguel Arcanjo Masculina",
    "Kit 3 Camisetas Masculinas Estampada Streetwear Algodão", "Camiseta Urso Luxo Estiloso Masculino Unissex",
])
def test_camiseta_de_rua_com_desenho_grande_fica_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Kit 3 Camisas Paris Masculinas 100% Algodão Camiseta Estampada", "Camiseta Masculina Estampada 100%algodão Casual",
    "Kit 3 Camisetas Masculinas Básica Estampada NY Algodão Casual Streetwear Premium",
    "Camisa Polo Country Masculino Caveira Chile em Piquet",
])
def test_outras_estampadas_continuam(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "CALÇA DE MOLETOM MASCULINA ESTILOSA ESPORTIVA FLANELADO 100% ALGODÃO CAIMENTO PERFEITO VÁRIAS CORES",
    "Calça Wide Leg Masculina Estampada Com Estampa Estilosa de Cruz Pássaro Escritas Streetwear",
    "Calça Masculina Streetwear Dragão",
    "Conjunto Moletom Canguru Masculino Blusa De Frio + Calça Moletom Estampados",
])
def test_calca_estampada_fica_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Calça Jogger Masculina Moletom Moletinho Slim", "Calça Moletom Masculina Lisa", "Calça Jeans Masculina com Elastano",
    "Calça Moletom Masculina Sem Estampa", "Calça De Linho Masculina Rústica Leve",
    "Kit Conjunto Camiseta e Calça moletom masculina casual Paris",
])
def test_outras_calcas_continuam(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Kit 3 Camisetas Masculina Country TXR", "kit3 Camiseta Masculina Rodeio Texas Estilo Country",
    "Kit 5 Camisas Country Masculinas Fio 30.1 Algodão Premium Western", "Kit Camisa e Short Masculino Estampado Country Texas",
    "Kit 2 Camisetas Masculina Leão de Judá Estampada",
    "Anel de Pedra Masculina Dourado em Aço inoxidável 316L", "Kit 7 Anéis Masculino Prateado",
    "Dedeira Moeda Antiga Masculina", "Aliança Masculina Prata 925",
])
def test_camiseta_country_estampada_e_anel_ficam_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Camisa Xadrez Manga Longa Masculina Social Country Bordada Lida de Boiadeiro", "Calça Jeans Country Masculina",
    "Kit Camisa Uv Masculina Country Proteção Térmica", "Boné Texas Premium Original Masculino Country",
    "Corrente Masculina Prata 925", "Pulseira Masculina Prata",
])
def test_resto_do_country_e_das_joias_continua(nome):
    assert no_perfil({"productName": nome})


@pytest.mark.parametrize("nome,nicho", [  # os tres primeiros sao os exemplos do dono
    ("Correntinha Prata 925 Masculina Curta + Pingente Cristo Retangular Folheada", "masc_prata"),
    ("Corrente Cordão Masculino Banhado a Prata 925 4mm com Pulseira Opcional", "masc_prata"),
    ("Corrente + Pingente Cruz Palito Banhados a ouro 18k Cordão Masculina Crucifixo", "masc_ouro"),
    ("Pulseira Masculina Prata Fina 1.2mm Veneziana Banhada Prata 925", "masc_prata"),
    ("Corrente Masculina Prata Fina 2.5mm + Pingente Crucifixo", "masc_prata"),
])
def test_corrente_fina_passa(nome, nicho):
    assert no_perfil({"productName": nome}) and serve_ao_nicho({"productName": nome}, nicho)


@pytest.mark.parametrize("nome", [  # o primeiro e o exemplo do dono
    "Kit Colar Corrente Prata Masculina  Pulseira Aço inoxidável 70cm NÃO ESCURECE",
    "Corrente Masculina 7mm Aço Inox Prata Grummet Colar Cordão", "Corrente Masculina Grossa Dourada com Pingente",
    "Corrente de prata 925 3por1 10mm masculino com pingente sao jorge", "Pulseira Masculina 6m fina aço inox prata",
    "TB Moda Kit Corrente e Pulseira cordao masculino Cruz prata aço inox pingente Crucifixo",
    "Kit 12 Pcs Pulseira masculina fina aço inox prata", "Pulseira Elo Duplo 10mm Prata Mista 925 Masculina",
    "Pulseira Grumet 1x1 Masculina Aço Inox Prata 4mm", "Pulseira masculina fina aço inox prata 1×1",
])
def test_corrente_grossa_fica_fora(nome):
    assert not any(serve_ao_nicho({"productName": nome}, n) for n in rodizio.ATIVOS)


@pytest.mark.parametrize("nome", [  # os dois primeiros sao os exemplos do dono
    "Camiseta Masculina Pato estiloso Camisa 100% Algodão Malha 30.1",
    "Jaqueta Militar Marinha United States Air Marine Com Ziper Esportiva Casual Dia a Dia Estilosa Roupa Masculina",
    "Camiseta Camisa Patolino Pato Estiloso Blusa Masculina", "Camiseta Masculina Mickey Algodão",
    "Camiseta Masculina Homem Aranha", "Moletom Masculino Canguru Estampado", "Jaqueta Bomber Masculina Premium",
    "Blusa de Frio Masculina com Ziper", "Sueter Masculino Lã Tricot Xadrez Blusa de Frio Básica",
    "Jaqueta Masculina Lisa Militar com Patch", "Conjunto Moletom Masculino Blusa e Calça",
])
def test_personagem_e_frio_sem_ser_liso_ficam_fora(nome):
    assert not no_perfil({"productName": nome})


@pytest.mark.parametrize("nome", [
    "Suéter Masculino Tricô Liso Básico Gola Careca Inverno", "Jaqueta Corta Vento Masculino Plus Size Impermeável Liso",
    "Blusa de Frio Moletom com Ziper Masculino Liso", "Moletom Canguru Masculino Sem Estampa",
    "camiseta Suéter de Manga Curta de Tricô Canelado de Cor Sólida masculina", "Bermuda Moletom Masculina",
    "Camisa Masculina 100% Algodão Italy Estampada estilosa Camiseta Blusa Presente",
    "Kit Conjunto Camiseta e Calça moletom Moda masculina casual Paris",
])
def test_frio_liso_e_outras_estampas_passam(nome):
    assert no_perfil({"productName": nome})
