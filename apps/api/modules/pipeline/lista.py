"""Fila fixa de links escolhidos pelo dono, disparados alem do rodizio normal."""
import json
import logging
import os
from pathlib import Path

from modules.pipeline.pipeline import _alerta, _enviar_com_foto
from modules.copywriter.writer import write_message

log = logging.getLogger("modamasculina")
RAIZ = Path(__file__).resolve().parents[4]


def _itens():
    arq = RAIZ / "data" / "lista_links.json"
    try:
        return json.loads(arq.read_text(encoding="utf-8")).get("itens", [])
    except (FileNotFoundError, ValueError) as e:
        log.warning("lista_links.json indisponivel: %s", e)
        return []


def _ja_processado(db, item_id):
    """Enviado/incerto encerra o item; 3 erros tambem (desistiu, nao trava a fila)."""
    enviado = db.db.execute(
        "SELECT 1 FROM posts WHERE nicho='lista' AND item_id=? "
        "AND status IN ('enviado','incerto') LIMIT 1",
        (str(item_id),)).fetchone()
    return bool(enviado) or _tentativas(db, item_id) >= 3


def _tentativas(db, item_id):
    return db.db.execute(
        "SELECT count(*) FROM posts WHERE nicho='lista' AND item_id=? AND status='erro'",
        (str(item_id),)).fetchone()[0]


def _falha(db, item_id, now, send, erro):
    """Conta a tentativa; apos 3 o item e pulado para nao travar a fila."""
    tent = _tentativas(db, item_id)
    if tent >= 3:
        log.warning("Lista: %s pulado apos %d tentativas", item_id, tent)
        return True
    if tent == 2:
        # dispara na 3a falha, antes de o item virar "pulado": causa generica
        # agrega em uma linha em vez de encher alertas.txt.
        _alerta("lista: itens pulados apos 3 tentativas")
    if send:
        db.add(now, "erro", None, {"itemId": item_id}, error=erro[:300], nicho="lista")
    log.warning("Lista: %s: %s (tentativa %d)", item_id, erro, tent + 1)
    return False


def run_lista(cfg, shopee, llm, wa, db, now, send, group_id=""):
    """Envia no maximo UM item da fila por chamada, sem tocar no rodizio."""
    for item in _itens():
        iid = str(item["id"])
        if _ja_processado(db, iid):
            continue
        try:
            fresh = shopee.get_product(iid)
        except Exception as e:
            if _falha(db, iid, now, send, f"consulta falhou: {e}"):
                continue
            return {"status": "erro", "error": str(e)[:300]}
        if not fresh or not fresh.get("offerLink"):
            if _falha(db, iid, now, send, "produto indisponivel na Shopee"):
                continue
            return {"status": "erro", "error": "produto indisponivel"}

        link = fresh["offerLink"]
        if cfg.get("usar_link_curto") or os.environ.get("USAR_LINK_CURTO") == "1":
            alvo = fresh.get("productLink") or link
            try:
                link = shopee.short_link(alvo, ["lista", iid])
            except Exception as e:
                log.warning("Lista: link curto falhou (%s): %s", iid, e)
                _alerta(f"lista: link curto falhou ({iid}): {str(e)[:120]}")
        if not link.startswith("https://"):
            if _falha(db, iid, now, send, "link invalido"):
                continue
            return {"status": "erro", "error": "link invalido"}

        msg = write_message(fresh, link, llm,
                            recent_styles=db.recent_styles(3),
                            show_old_price=bool(cfg.get("mostrar_preco_de", False)),
                            price_note=bool(cfg.get("aviso_preco", True)))
        if not send:
            return {"status": "simulado", "product": fresh, "link": link, "msg": msg}
        try:
            foto = _enviar_com_foto(wa, group_id, fresh, msg["text"])
        except Exception as e:
            if _falha(db, iid, now, send, str(e)):
                continue
            return {"status": "erro", "error": str(e)[:300]}
        if foto == "incerto":
            db.add(now, "incerto", None, fresh, link, msg,
                   error="envio sem resposta: pode ter saido", nicho="lista")
            _alerta(f"lista: envio sem resposta ({iid})")
            return {"status": "incerto", "product": fresh, "link": link}
        if not foto:
            if _falha(db, iid, now, send, "sem foto"):
                continue
            return {"status": "erro", "error": "sem foto", "product": fresh}
        db.add(now, "enviado", None, fresh, link, msg, foto=foto, nicho="lista")
        return {"status": "enviado", "product": fresh, "link": link, "foto": foto}
    return {"status": "sem_lista"}
