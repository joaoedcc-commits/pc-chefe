"""Envio de produtos do Mercado Livre a partir da lista escolhida pelo dono.

O robo nao busca produtos no Mercado Livre (a API bloqueia preco e link para
este app). O dono gera os links de afiliado e eles ficam em
data/mercadolivre.json. A cada envio o robo le nome, preco e foto da pagina
do produto e monta a mesma mensagem da Shopee, sem inventar nada.
"""
import json
import logging
from pathlib import Path

from modules.copywriter.writer import write_message
from modules.mercadolivre.leitor import codigo, ler_produto
from modules.pipeline.pipeline import _alerta, _enviar_com_foto, _sem_resposta

log = logging.getLogger("modamasculina")
RAIZ = Path(__file__).resolve().parents[4]
ARQUIVO = RAIZ / "data" / "mercadolivre.json"
NICHO = "mercadolivre"


def carregar(path=None) -> dict:
    try:
        return json.loads((path or ARQUIVO).read_text(encoding="utf-8-sig"))
    except (FileNotFoundError, ValueError) as e:
        log.warning("mercadolivre.json indisponivel: %s", e)
        return {}


def vez_do_ml(db, ml: dict) -> bool:
    """'quantas' de cada 'a_cada' mensagens enviadas sao do Mercado Livre.

    3 a cada 7 -> posicoes 1, 3 e 5 da volta (Shopee, ML, Shopee, ML, Shopee, ML, Shopee).
    """
    if not ml.get("ativo"):
        return False
    a, q = int(ml.get("a_cada", 7)), int(ml.get("quantas", 3))
    if a <= 0 or q <= 0:
        return False
    posicoes = {int((i + 0.5) * a / min(q, a)) for i in range(min(q, a))}
    return db.total_enviados() % a in posicoes


def _tentativas(db, iid) -> int:
    return db.db.execute("SELECT count(*) FROM posts WHERE nicho=? AND item_id=? AND status='erro'",
                         (NICHO, iid)).fetchone()[0]


def run_ml(ml, llm, wa, db, now, send, group_id="", slot=None, dias=30, leitor=ler_produto) -> dict:
    """Envia no maximo UM produto da lista por chamada."""
    tol = float(ml.get("tolerancia_preco", 0.15))
    for item in ml.get("itens", []):
        link = str(item.get("link") or "")
        iid = "ml_" + codigo(link)
        if db.recently_sent(iid, now, dias) or _tentativas(db, iid) >= 3:
            continue
        try:
            p = leitor(link)
        except Exception as e:
            log.warning("ML: leitura falhou (%s): %s", iid, e)
            if send:
                db.add(now, "erro", None, {"itemId": iid}, link, error=str(e)[:300], nicho=NICHO)
                if _tentativas(db, iid) >= 3:
                    _alerta(f"mercado livre: item pulado apos 3 falhas ({iid})")
            continue
        ref = float(item.get("preco_lista") or 0)
        if ref > 0 and abs(p["price"] - ref) / ref > tol:
            log.info("ML pulado (preco mudou %.2f -> %.2f): %s", ref, p["price"], p["productName"])
            continue
        limite = float(ml.get("preco_maximo") or 0)
        if limite and p["price"] > limite:
            continue
        if db.nome_repetido(p["productName"], now, dias):
            continue
        msg = write_message(p, link, llm, recent_styles=db.recent_styles(3),
                            price_note=bool(ml.get("aviso_preco", True)), loja="Mercado Livre")
        res = {"status": "simulado", "product": p, "link": link, "msg": msg}
        if not send:
            return res
        try:
            foto = _enviar_com_foto(wa, group_id, p, msg["text"])
        except Exception as e:
            if _sem_resposta(e):
                foto = "incerto"
            else:
                db.add(now, "erro", None, p, link, msg, error=str(e)[:300], nicho=NICHO)
                continue
        if foto == "incerto":
            _alerta("envio sem resposta no WhatsApp (mercadolivre): pode nao estar saindo")
            db.add(now, "incerto", slot, p, link, msg,
                   error="sem resposta no envio da foto: pode ter saido; nao repito", nicho=NICHO)
            return {**res, "status": "incerto"}
        if not foto:
            db.add(now, "erro", None, p, link, msg, error="foto nao enviada", nicho=NICHO)
            continue
        db.add(now, "enviado", slot, p, link, msg, foto=foto, nicho=NICHO)
        return {**res, "status": "enviado", "foto": foto}
    return {"status": "sem_lista"}
