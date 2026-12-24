"""Le nome, preco e foto de um link de afiliado do Mercado Livre (meli.la).

A API do Mercado Livre nao libera preco nem link para este app, entao o robo
le a pagina publica do produto que o dono escolheu. Nada e inventado: se a
pagina nao trouxer nome, preco e foto, o produto e recusado.
"""
import html
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")


class LeituraErro(Exception):
    pass


def codigo(link: str) -> str:
    """meli.la/1GSfpky -> 1GSfpky (vira o item_id 'ml_1GSfpky' no historico)."""
    return link.rstrip("/").rsplit("/", 1)[-1].split("?")[0]


def _abrir(link: str) -> str:
    req = urllib.request.Request(link, headers={
        "User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9",
        "Accept": "text/html,application/xhtml+xml"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise LeituraErro(f"Mercado Livre respondeu HTTP {e.code}")
    except Exception as e:
        raise LeituraErro(f"nao consegui abrir o link: {e}")


def _meta(pagina: str, prop: str):
    for tag in re.findall(r"<meta\b[^>]*>", pagina, re.I):
        if re.search(r'(?:property|name)\s*=\s*"%s"' % re.escape(prop), tag, re.I):
            m = re.search(r'content\s*=\s*"([^"]*)"', tag, re.I)
            if m:
                return html.unescape(m.group(1)).strip()
    return None


def parse_titulo(titulo: str):
    """'Mixer Elgin 200W - R$ 1.115,90' -> ('Mixer Elgin 200W', 1115.90)."""
    m = re.match(r"^(.*\S)\s+-\s+R\$\s*([\d.]+)(?:,(\d{1,2}))?\s*$", titulo or "")
    if not m:
        raise LeituraErro("titulo da pagina sem preco")
    nome = m.group(1).strip()
    preco = float(m.group(2).replace(".", "") + ("." + m.group(3) if m.group(3) else ""))
    return nome, preco


def ler_produto(link: str, abrir=_abrir) -> dict:
    if not link.startswith("https://"):
        raise LeituraErro("link invalido")
    pagina = abrir(link)
    nome, preco = parse_titulo(_meta(pagina, "og:title"))
    imagem = _meta(pagina, "og:image") or ""
    if len(nome) < 8:
        raise LeituraErro("nome do produto curto demais")
    if preco <= 0:
        raise LeituraErro("preco invalido")
    if not imagem.startswith("https://"):
        raise LeituraErro("pagina sem foto do produto")
    return {"itemId": "ml_" + codigo(link), "productName": nome, "price": preco,
            "imageUrl": imagem, "offerLink": link}
