"""So moda masculina e perfume masculino passam. Titulos no estilo dos da Shopee."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import rodizio  # noqa: E402
from modules import settings  # noqa: E402
from modules.pipeline.perfil import no_perfil  # noqa: E402

PASSA = [
    "Kit 5 Camisetas Masculinas Básicas Algodão", "Calça Jeans Masculina Slim com Elastano",
    "Tênis Masculino Casual Leve", "Carteira Masculina Porta Cartão Couro", "Relógio Masculino Quartz",
    "Jaqueta Corta Vento Masculina", "Perfume Árabe Masculino 100ml EDP", "Deo Colônia Masculina Amadeirada",
    "Eau de Parfum for Men 100ml", "Camisa Segunda Pele Masculina", "Camiseta Masculina Unissex Oversized",
    "Camiseta Masculina Homem Aranha", "Bota Texana Masculina Bico Quadrado", "Fivela Country Touro Prata",
    "Chapéu Cowboy Americano Preto", "Boné Country Aba Curva", "Cinto Country com Fivela Rodeio",
    "Calça Jeans Country Masculina", "Bracelete Masculino Aço Inox", "Kit Corrente + Pulseira Masculina Banhada",
    "Escapulário Masculino Prata",
]
BARRA = [
    "KIT BODY SPLASH MASCULINO BARBARIUS E MIDTOWN 200ML - PRIMACIAL PERFUME", "Bodysplash Masculino Perfume",
    "Body-Splash Homem Colônia", "Kit Perfume Masculino + Body Splach", "Splash Corporal Masculino Perfume",
    "Perfume Body Mist Masculino",
    "Perfume Feminino Floral 100ml", "Perfume Masculino e Feminino Kit", "Vestido Longo Floral",
    "Perfume Importado 100ml", "Camiseta Básica Algodão", "Camiseta Infantil Masculina", "Tênis Masculino Infantil",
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
    for _ in range(sum(rodizio._pesos().values())):
        rodizio.main()
        nicho = (tmp_path / "data" / "last_keyword.txt").read_text(encoding="utf-8")
        assert settings.load_settings()["palavras_de_busca"] == rodizio.NICHOS[nicho]
        vistos.append(nicho)
    assert set(vistos) == set(rodizio.ORDEM)
    assert all(a != b for a, b in zip(vistos, vistos[1:]))
    assert (tmp_path / "settings.json").read_text(encoding="utf-8") == original
