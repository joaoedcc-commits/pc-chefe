"""Barra perfume de marca com preco de imitacao (pedido do dono em 24/12/2026).

So olha marcas importadas e arabes conhecidas, ou quem diz "importado". Perfume
nacional barato (Natura, Eudora, Lescent, Amakha...) nao entra nessa conta.
Os pisos sao em reais por frasco, bem abaixo do preco normal de um original:
abaixo deles, dificilmente e verdadeiro. Para mudar um piso, troque o numero.
"""
import re

PISOS = (
    (150, ("dior", "sauvage", "chanel", "paco rabanne", "rabanne", "invictus", "one million", "1 million",
           "phantom", "carolina herrera", "212 vip", "212 men", "bad boy", "jean paul gaultier", "gaultier",
           "scandal", "le male", "ultra male", "armani", "acqua di gio", "stronger with you", "versace",
           "dylan blue", "hugo boss", "boss bottled", "azzaro", "ralph lauren", "polo blue", "creed", "aventus",
           "tom ford", "burberry", "givenchy", "yves saint laurent", "ysl", "montblanc", "mont blanc", "bvlgari",
           "dolce gabbana", "dolce e gabbana", "prada", "valentino", "hermes", "diesel", "kenzo", "jimmy choo",
           "louis vuitton", "gucci", "issey miyake")),
    (100, ("lacoste", "lattafa", "asad", "asaad", "khamrah", "fakhar", "armaf", "club de nuit", "al wataniah",
           "maison alhambra", "afnan")),
    (70, ("ferrari", "nautica", "antonio banderas", "banderas", "davidoff", "cool water", "calvin klein",
          "ck one", "jaguar")),
    (60, ("importado", "importados")),
)
COPIA = re.compile(r"\b(replicas?|brand collection)\b")
INSPIRADO = re.compile(r"\b(contratipos?|inspirad[oa]s?|inspiracao|similar|dupe)\b")
QUANTIDADE = re.compile(r"\bkit (?:com |c )?(\d{1,2})\b|\b(\d{1,2}) (?:perfumes|unidades|frascos)\b")


def parece_imitacao(nome: str, preco) -> bool:
    """nome ja normalizado (sem acento, minusculo). Use so para perfumes."""
    if COPIA.search(nome):
        return True
    achou = [piso for piso, marcas in PISOS if any(re.search(rf"\b{m}\b", nome) for m in marcas)]
    if not achou:
        return False
    if INSPIRADO.search(nome) and max(achou) > 60:
        return True  # usa o nome da marca para vender outro perfume
    try:
        valor = float(preco)
    except (TypeError, ValueError):
        return True
    m = QUANTIDADE.search(nome)
    frascos = max(1, int(m.group(1) or m.group(2))) if m else 1
    return valor / frascos < max(achou)
