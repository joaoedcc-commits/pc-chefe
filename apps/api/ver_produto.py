"""Mostra produtos da Shopee para conferir estilo. Nao envia nada no WhatsApp.

  python ver_produto.py 48905656409 58219888073      -> pelo numero do anuncio
  python ver_produto.py "busca:camisa esporte fino"  -> primeiros da busca

A foto sai no log como miniatura em base64 (linha FOTO), para conferir de longe.
"""
import base64
import io
import sys

from modules.config import load_env

load_env()
from modules.pipeline.perfil import no_perfil  # noqa: E402
from modules.shopee.client import ShopeeClient  # noqa: E402
from modules.whatsapp.imagem import baixar  # noqa: E402


def miniatura(url: str) -> str:
    from PIL import Image
    b64, _ = baixar(url)
    img = Image.open(io.BytesIO(base64.b64decode(b64.split(",")[-1]))).convert("RGB")
    img.thumbnail((220, 220))
    saida = io.BytesIO()
    img.save(saida, "JPEG", quality=60)
    return base64.b64encode(saida.getvalue()).decode()


def main():
    shopee = ShopeeClient()
    for alvo in sys.argv[1:]:
        try:
            achados = (shopee.search_page(alvo[6:], limit=20)[0] if alvo.startswith("busca:")
                       else [shopee.get_product(alvo)])
        except Exception as e:
            print(f"ERRO {alvo}: {e}")
            continue
        print(f"== {alvo}")
        for p in achados:
            if not p:
                print("nao encontrado")
                continue
            print(f"PRODUTO {p['itemId']} | {p['productName']} | R$ {p['price']} | nota {p.get('ratingStar')} | "
                  f"{p.get('sales')} vendas | com {float(p.get('commissionRate') or 0) * 100:.0f}% | "
                  f"passa={no_perfil(p)}")
            try:
                print(f"FOTO {p['itemId']} {miniatura(p['imageUrl'])}")
            except Exception as e:
                print(f"sem foto: {str(e)[:80]}")


if __name__ == "__main__":
    main()
