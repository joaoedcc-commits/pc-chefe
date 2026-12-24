import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import datetime
from modules.db.store import Store
from modules.mercadolivre.leitor import LeituraErro, ler_produto, parse_titulo, codigo
from modules.pipeline.mercadolivre import run_ml, vez_do_ml

NOW = datetime(2026, 12, 23, 16, 0)
LINK = "https://meli.la/1GSfpky"
PAGINA = ('<html><head><meta property="og:title" content="Chaleira El&eacute;trica Inox 1,8L 1500W - R$ 1.041,90"/>'
          '<meta property="og:image" content="https://http2.mlstatic.com/x.webp"/></head></html>')


class FakeWA:
    def __init__(self): self.sent = []
    def send_image(self, g, url, cap): self.sent.append(("img", g, url, cap))


def llm(system, user):
    return "Olha esse achadinho que apareceu! 😍"


def leitor_ok(link):
    nome = "Chaleira Elétrica Inox 1,8L" if link == LINK else "Liquidificador Turbo Power 550W"
    return {"itemId": "ml_" + codigo(link), "productName": nome, "price": 41.90,
            "imageUrl": "https://img/x.webp", "offerLink": link}


def test_parse_titulo_com_e_sem_centavos():
    assert parse_titulo("Mixer Elgin Turbo Chef 3 em 1 200W - R$ 115") == ("Mixer Elgin Turbo Chef 3 em 1 200W", 115.0)
    assert parse_titulo("Fogão Elgin 2 Bocas - R$ 1.041,90") == ("Fogão Elgin 2 Bocas", 1041.90)
    assert parse_titulo("Mixer Britania 3 Em 1 500W 127v 1 - 1,2L - R$ 176,72")[1] == 176.72
    try:
        parse_titulo("Produto sem preco")
        assert False
    except LeituraErro:
        pass


def test_ler_produto_da_pagina_e_recusa_pagina_sem_foto():
    p = ler_produto(LINK, abrir=lambda l: PAGINA)
    assert p["itemId"] == "ml_1GSfpky" and p["price"] == 1041.90 and p["imageUrl"].startswith("https://")
    assert "Elétrica" in p["productName"]
    try:
        ler_produto(LINK, abrir=lambda l: PAGINA.replace("og:image", "x:image"))
        assert False
    except LeituraErro:
        pass


def test_envia_um_registra_e_nao_repete():
    db, wa = Store(":memory:"), FakeWA()
    ml = {"itens": [{"link": LINK, "preco_lista": 41.90}, {"link": "https://meli.la/2Vkw7W2", "preco_lista": 41.90}]}
    r = run_ml(ml, llm, wa, db, NOW, True, "g@g.us", "12:00", leitor=leitor_ok)
    assert r["status"] == "enviado" and wa.sent[0][0] == "img" and db.total_enviados() == 1
    txt = wa.sent[0][3]
    assert txt.startswith("*Chaleira Elétrica Inox 1,8L*") and LINK in txt and "R$ 41,90" in txt
    assert "Mercado Livre" in txt and "Shopee" not in txt
    r2 = run_ml(ml, llm, wa, db, NOW, True, "g@g.us", "13:00", leitor=leitor_ok)
    assert r2["status"] == "enviado" and "2Vkw7W2" in wa.sent[1][3]  # o primeiro nao se repete
    # os dois ja foram enviados: lista acabou
    assert run_ml(ml, llm, wa, db, NOW, True, "g", "14:00", leitor=leitor_ok)["status"] == "sem_lista"


def test_modo_teste_nao_envia_nem_grava():
    db, wa = Store(":memory:"), FakeWA()
    r = run_ml({"itens": [{"link": LINK}]}, llm, wa, db, NOW, False, leitor=leitor_ok)
    assert r["status"] == "simulado" and not wa.sent and db.total_enviados() == 0


def test_pula_preco_que_mudou_muito_e_falha_de_leitura():
    db, wa = Store(":memory:"), FakeWA()
    ml = {"tolerancia_preco": 0.15, "itens": [{"link": LINK, "preco_lista": 80.0}]}
    assert run_ml(ml, llm, wa, db, NOW, True, "g", "12:00", leitor=leitor_ok)["status"] == "sem_lista"
    assert not wa.sent

    def quebra(link):
        raise LeituraErro("HTTP 403")
    for _ in range(4):
        run_ml({"itens": [{"link": LINK}]}, llm, wa, db, NOW, True, "g", "12:00", leitor=quebra)
    n = db.db.execute("SELECT count(*) FROM posts WHERE status='erro' AND nicho='mercadolivre'").fetchone()[0]
    assert n == 3  # desiste apos 3 falhas, sem travar a fila


def test_tres_de_cada_sete():
    db = Store(":memory:")
    ml = {"ativo": True, "a_cada": 7, "quantas": 3}
    vezes = []
    for i in range(14):
        vezes.append(vez_do_ml(db, ml))
        db.add(NOW, "enviado", None, {"itemId": str(i), "productName": f"p{i}"})
    assert vezes[:7] == [False, True, False, True, False, True, False] and sum(vezes) == 6
    assert not vez_do_ml(db, {**ml, "ativo": False})
