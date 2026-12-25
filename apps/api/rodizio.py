"""Rodizio de nichos: antes de cada ciclo, escolhe o proximo nicho da fila e
grava as palavras de busca dele em data/ciclo.json (lido por settings.py).

O settings.json nunca e alterado pelo robo: ele e so do dono.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# O nome do nicho vai no link (subId). Todos comecam com "masc" para nao se
# misturar com os nichos do Bolso Feliz no relatorio da mesma conta da Shopee.
NICHOS = {
    "masc_perfumes": [
        "perfume masculino", "perfume masculino importado", "perfume árabe masculino",
        "colônia masculina", "deo parfum masculino", "kit perfume masculino",
        "perfume masculino 100ml", "perfume masculino amadeirado",
    ],
    "masc_camisetas": [
        "camiseta masculina", "kit camiseta masculina", "camiseta oversized masculina",
        "camiseta dry fit masculina", "regata masculina", "camiseta algodão masculina",
    ],
    # Esporte fino (pedido do dono em 25/12/2026): polo italiana texturizada,
    # trico e canelado, no lugar da camisa social de botao.
    "masc_camisas": [
        "polo italiana masculina", "camisa polo tricô masculina", "polo texturizada masculina",
        "camisa esporte fino masculina", "camiseta tricô masculina", "camisa gola padre masculina",
        "conjunto canelado masculino",
        # termo que o dono usa na busca da Shopee, e a versao so de camisas
        "roupas masculinas estilosas", "camisa masculina estilosa",
    ],
    "masc_calcas": [
        "calça jeans masculina", "calça masculina", "calça cargo masculina",
        "calça moletom masculina", "calça social masculina", "calça jogger masculina",
    ],
    "masc_bermudas": [
        "bermuda masculina", "short masculino", "bermuda jeans masculina",
        "bermuda moletom masculina", "short tactel masculino", "sunga masculina",
    ],
    "masc_casacos": [
        "jaqueta masculina", "moletom masculino", "blusa de frio masculina",
        "corta vento masculino", "suéter masculino",
    ],
    "masc_conjuntos": [
        "conjunto masculino", "conjunto camisa e bermuda masculino", "conjunto moletom masculino", "conjunto bermuda e camiseta masculino",
        "agasalho masculino", "pijama masculino",
    ],
    "masc_intima": [
        "cueca boxer masculina", "kit cueca masculina", "meia masculina", "kit meias masculinas",
    ],
    "masc_calcados": [
        "tênis masculino", "sapatênis masculino", "chinelo masculino",
        "sapato social masculino", "bota masculina",
    ],
    # Moda cowboy (pedido do dono em 24/12/2026).
    "masc_cowboy": [
        "bota texana masculina", "calça jeans country masculina", "fivela country",
        "chapéu country masculino", "chapéu cowboy masculino", "boné country masculino", "cinto country masculino",
        "camisa country masculina", "botina country masculina",
    ],
    "masc_acessorios": [
        "relógio masculino", "carteira masculina", "cinto masculino", "boné masculino",
        "óculos de sol masculino", "smartwatch masculino", "bolsa transversal masculina",
    ],
    # Prata (pedido do dono em 25/12/2026).
    "masc_prata": [
        "corrente prata 925 masculina", "pulseira prata 925 masculina", "anel prata 925 masculino",
        "kit corrente e pulseira prata masculina", "cordão prata masculino", "pingente prata masculino",
        "corrente banhada a prata masculina",
    ],
    "masc_joias": [
        "corrente masculina", "pulseira masculina", "kit corrente e pulseira masculina",
        "colar masculino", "anel masculino", "pulseira couro masculina", "brinco masculino",
    ],
}

# Rodadas de cada nicho por volta; quem nao esta aqui entra com 1.
BASE = {"masc_perfumes": 4, "masc_camisetas": 3, "masc_cowboy": 3, "masc_calcas": 2, "masc_bermudas": 2,
        # pedido do dono em 24/12/2026: acessorios saem mais vezes
        "masc_acessorios": 2, "masc_joias": 2,
        # pedido do dono em 25/12/2026: mais prata e mais roupas estilosas
        "masc_prata": 4, "masc_camisas": 5}

ORDEM = list(NICHOS)
PESO_ARQUIVO = "nichos_peso.json"


def _pesos() -> dict:
    """Rodadas = BASE x multiplicador medido pelo checar_visitas.py (so aumenta, maximo 8)."""
    try:
        extra = json.loads((ROOT / "data" / PESO_ARQUIVO).read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        extra = {}
    pesos = {}
    for nicho in ORDEM:
        try:
            mult = float(extra.get(nicho, 1))
        except (TypeError, ValueError):
            mult = 1.0
        pesos[nicho] = min(8, round(BASE.get(nicho, 1) * max(1.0, mult)))
    return pesos


def _sequencia(pesos: dict) -> list:
    """Distribui as rodadas espalhadas, sem dois nichos iguais seguidos.

    Round-robin ponderado suave: cada nicho acumula seu peso a cada passo e o
    maior saldo sai, pagando o total. Nichos pesados ficam bem espalhados, sem
    sobrar um bloco repetido no fim da volta.
    """
    total = sum(int(v) for v in pesos.values())
    saldo = {n: 0 for n in pesos}
    saida = []
    for _ in range(total):
        for n, v in pesos.items():
            saldo[n] += int(v)
        escolha = max((n for n in pesos if int(pesos[n]) > 0 and n != (saida[-1] if saida else None)),
                      key=lambda n: saldo[n])
        saldo[escolha] -= total
        saida.append(escolha)
    # Fim da volta emenda com o inicio da proxima: troca o ultimo por um
    # item do meio que nao repita vizinho, se os dois pontas forem iguais.
    if len(saida) > 3 and saida[0] == saida[-1]:
        for k in range(len(saida) // 2, len(saida) - 2):
            a, b = saida[k - 1], saida[k + 1]
            if saida[-1] not in (a, b) and saida[k] not in (saida[-2], saida[0]):
                saida[k], saida[-1] = saida[-1], saida[k]
                break
    return saida


def main():
    estado = ROOT / "data" / "last_keyword.txt"
    posicao = ROOT / "data" / "posicao_rodizio.txt"
    sequencia = _sequencia(_pesos())
    try:
        pos = int(posicao.read_text(encoding="utf-8").strip())
    except (FileNotFoundError, ValueError):
        pos = -1
    pos = (pos + 1) % len(sequencia)
    proximo = sequencia[pos]

    estado.parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "ciclo.json").write_text(
        json.dumps({"palavras_de_busca": NICHOS[proximo]}, ensure_ascii=False), encoding="utf-8")
    estado.write_text(proximo, encoding="utf-8")
    posicao.write_text(str(pos), encoding="utf-8")
    print(f"nicho do ciclo: {proximo} ({pos + 1}/{len(sequencia)})")


if __name__ == "__main__":
    main()
