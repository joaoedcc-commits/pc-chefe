"""Rodizio de nichos: antes de cada ciclo, escolhe o proximo nicho da fila e
grava as palavras de busca dele em data/ciclo.json (lido por settings.py).

O settings.json nunca e alterado pelo robo: ele e so do dono.
"""
import json
import sqlite3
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
    # Roupas masculinas estilosas: a unica fila de roupa (pedido do dono em
    # 25/12/2026). Polo italiana, trico e canelado, sem camisa social de botao.
    "masc_camisas": [
        "roupas masculinas estilosas", "camisa masculina estilosa", "conjunto masculino estiloso",
        "calça masculina estilosa", "bermuda masculina estilosa", "polo italiana masculina",
        "camisa polo tricô masculina", "camisa esporte fino masculina", "camiseta tricô masculina",
        "conjunto canelado masculino", "calça linho masculina", "conjunto linho masculino verão",
        "polo masculina texturizada", "camiseta canelada masculina", "camisa polo zíper masculina",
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
    # Camiseta estampada country: pausada em 27/12/2026, o dono nao quer mais.
    "masc_country": [
        "camiseta country masculina", "kit camiseta country masculina", "camiseta rodeio masculina",
        "camiseta texas masculina",
    ],
    # Tenis casual de camurca, sola alta (exemplos que o dono mandou em 25/12/2026).
    "masc_sapatos": [
        "tênis casual premium camurça", "tênis masculino e feminino casual premium camurça",
        "tênis camurça masculino", "tênis casual urbano camurça", "tênis masculino casual moderno elegante premium",
    ],
    # Bone NY bordado (exemplo que o dono mandou em 25/12/2026). Fica separado para
    # nao tomar a vez de carteira, oculos e relogio.
    "masc_bones": [
        "boné new york masculino", "kit boné ny aba curva", "boné ny bordado masculino",
    ],
    "masc_acessorios": [
        "relógio masculino", "carteira masculina", "cinto masculino", "boné masculino",
        "óculos de sol masculino", "smartwatch masculino", "bolsa transversal masculina",
    ],
    # Prata (pedido do dono em 25/12/2026).
    "masc_prata": [
        # corrente fina com pingente (pedido do dono em 28/12/2026)
        "corrente fina masculina pingente prata", "corrente masculina com pingente prata 925",
        "correntinha prata 925 masculina", "corrente veneziana prata masculina", "corrente masculina prata crucifixo",
        "corrente piastrini prata masculina", "pulseira masculina prata fina",
    ],
    "masc_ouro": [
        "corrente fina banhada a ouro masculina pingente", "corrente masculina ouro 18k pingente cruz",
        "cordão masculino fino banhado a ouro", "corrente piastrini banhada a ouro masculina",
        "correntinha dourada masculina", "pulseira masculina fina banhada a ouro",
    ],
    "masc_joias": [
        "corrente masculina", "pulseira masculina", "kit corrente e pulseira masculina",
        "colar masculino", "pulseira couro masculina", "brinco masculino",
    ],
}

# Rodadas de cada nicho por volta. Quem nao esta aqui fica pausado: continua em
# NICHOS so para o relatorio de vendas reconhecer os links ja enviados.
# Pedido do dono em 25/12/2026: joia 70% de prata e 30% de ouro, roupa so do
# nicho de roupas masculinas estilosas; cowboy, perfume e os outros acessorios
# (carteira, bone, oculos) continuam como estavam.
# Em 30/12/2026 ele pediu ainda mais roupa estilosa: metade das ofertas. O espaco
# saiu das joias finas, que tem poucos produtos e estavam deixando horario vazio.
BASE = {"masc_camisas": 20, "masc_sapatos": 1, "masc_bones": 1, "masc_prata": 5, "masc_ouro": 2, "masc_perfumes": 5,
        "masc_cowboy": 4, "masc_acessorios": 2}
# Nicho da vez sem produto: tenta estes, nesta ordem, para o horario nao ficar vazio.
RESERVA = ["masc_camisas", "masc_perfumes", "masc_cowboy"]
# O resultado de vendas nao mexe nestes: a divisao e a que o dono pediu.
FIXOS = {"masc_camisas", "masc_prata", "masc_ouro"}

ORDEM = list(NICHOS)
ATIVOS = [n for n in ORDEM if BASE.get(n)]
PESO_ARQUIVO = "nichos_peso.json"


def _pesos() -> dict:
    """Rodadas = BASE x multiplicador medido pelo checar_visitas.py (so aumenta, no maximo 1,5x)."""
    try:
        extra = json.loads((ROOT / "data" / PESO_ARQUIVO).read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        extra = {}
    pesos = {}
    for nicho in ATIVOS:
        try:
            mult = 1.0 if nicho in FIXOS else float(extra.get(nicho, 1))
        except (TypeError, ValueError):
            mult = 1.0
        pesos[nicho] = round(BASE[nicho] * min(1.5, max(1.0, mult)))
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
        else:
            # nicho com metade das rodadas: a troca nao cabe, entao o ultimo vai
            # para o vao entre dois vizinhos que nao sejam ele
            for k in range(1, len(saida) - 1):
                if saida[-1] not in (saida[k - 1], saida[k]):
                    saida.insert(k, saida.pop())
                    break
    return saida


def _horarios_usados() -> int:
    """Quantos horarios ja foram usados desde o inicio.

    A fila so anda quando um horario e usado. O plantao roda a cada ~6 minutos e
    publica a cada 20: se andasse a cada volta, pularia nichos e a divisao real
    nao seria a de BASE.
    """
    banco = ROOT / "data" / "modamasculina.db"
    if not banco.exists():
        return 0
    db = sqlite3.connect(banco)
    try:
        return db.execute("SELECT COUNT(DISTINCT substr(created_at,1,10) || slot) FROM posts "
                          "WHERE slot IS NOT NULL").fetchone()[0]
    finally:
        db.close()


def main():
    estado = ROOT / "data" / "last_keyword.txt"
    posicao = ROOT / "data" / "posicao_rodizio.txt"
    sequencia = _sequencia(_pesos())
    pos = _horarios_usados() % len(sequencia)
    proximo = sequencia[pos]

    estado.parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "ciclo.json").write_text(
        json.dumps({"palavras_de_busca": NICHOS[proximo]}, ensure_ascii=False), encoding="utf-8")
    estado.write_text(proximo, encoding="utf-8")
    posicao.write_text(str(pos), encoding="utf-8")
    print(f"nicho do ciclo: {proximo} ({pos + 1}/{len(sequencia)})")


if __name__ == "__main__":
    main()
