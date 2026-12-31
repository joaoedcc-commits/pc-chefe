"""Confere o rodizio de nichos: quantos candidatos e quantos produtos aprovados
nos filtros cada nicho traz agora. Nao envia nada no WhatsApp.

  python checar_nichos.py

Grava o relatorio em data/nichos.txt (o workflow faz commit dele).
"""
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from modules.config import load_env  # noqa: E402

load_env()
from modules.db.store import Store  # noqa: E402
from modules.pipeline.pipeline import _filters, collect_candidates, _fora_do_perfil  # noqa: E402
from modules.pipeline.perfil import serve_ao_nicho  # noqa: E402
from modules.scoring.scorer import is_eligible, rank  # noqa: E402
from modules.settings import load_settings  # noqa: E402
from modules.shopee.client import ShopeeClient  # noqa: E402
from modules.whatsapp.imagem import baixar  # noqa: E402
import rodizio  # noqa: E402


def main():
    cfg = load_settings()
    shopee = ShopeeClient()
    cap = float(cfg.get("desconto_maximo", 60))
    linhas, vazios = [], []
    db, agora = Store(ROOT / "data" / "modamasculina.db"), datetime.now()
    dias = int(cfg.get("nao_repetir_dias", 30))

    # python checar_nichos.py masc_cowboy -> confere so um nicho, sem gravar o relatorio
    so = sys.argv[1] if len(sys.argv) > 1 else ""
    ordem = [so] if so else rodizio.ATIVOS

    for nome in ordem:
        c = dict(cfg)
        c["palavras_de_busca"] = rodizio.NICHOS[nome]
        c["paginas_por_busca"] = 1  # checagem leve: 12 nichos x 8 palavras ja e muita chamada
        try:
            cands, falhas = collect_candidates(c, shopee)
        except Exception as e:
            linhas.append(f"{nome}: ERRO {e}")
            vazios.append(nome)
            continue
        if falhas and not cands:
            linhas.append(f"{nome}: ERRO busca falhou ({falhas[0]})")
            vazios.append(nome)
            continue
        cands = [p for p in cands if float(p.get("priceDiscountRate") or 0) <= cap]
        cands = [p for p in cands if not _fora_do_perfil(p) and serve_ao_nicho(p, nome)]
        aprovados = rank(cands, _filters(cfg, nome), cfg.get("pesos"), top=500 if so else 8)
        if not aprovados:
            vazios.append(nome)
        novos = [p for p in aprovados if not db.recently_sent(p.get("itemId"), agora, dias)
                 and not db.nome_repetido(p.get("productName"), agora, dias)]
        linhas.append(f"{nome}: candidatos={len(cands)} aprovados={len(aprovados)} ainda_nao_enviados={len(novos)} | busca: {', '.join(rodizio.NICHOS[nome][:3])}")
        for p in (novos if so else aprovados)[:60]:
            linhas.append(
                "    - {} | R$ {} | com {:.0f}% | nota {} | {} vendas".format(
                    str(p.get("productName"))[:90], p.get("price"),
                    float(p.get("commissionRate") or 0) * 100,
                    p.get("ratingStar"), p.get("sales"),
                )
            )
        if so:  # por que o resto do nicho ficou de fora
            for p in cands:
                ok, motivo = is_eligible(p, _filters(cfg, nome))
                if not ok:
                    linhas.append(f"    x {motivo}: {str(p.get('productName'))[:70]} | R$ {p.get('price')} | "
                                  f"nota {p.get('ratingStar')} | {p.get('sales')} vendas")
        if aprovados:
            try:
                b64, tipo = baixar(aprovados[0].get("imageUrl") or "")
                linhas.append(f"    foto: OK {tipo} {len(b64) * 3 // 4 // 1024} KB")
            except Exception as e:
                linhas.append(f"    foto: FALHOU ({str(e)[:70]})")

    resumo = [
        f"nichos: {len(ordem)} | com produto aprovado: {len(ordem) - len(vazios)}",
        ("sem produto: " + ", ".join(vazios)) if vazios else "todos os nichos com produto",
        "",
    ]
    texto = "\n".join(resumo + linhas)
    print(texto)
    if so:
        return
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "nichos.txt").write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
