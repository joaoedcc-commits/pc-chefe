"""Lê o settings.json (na pasta principal). Pode ser editado a qualquer hora."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load_settings(path: Path | None = None) -> dict:
    p = path or ROOT / "settings.json"
    try:
        cfg = json.loads(p.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise SystemExit(f"Arquivo {p} não encontrado.")
    except json.JSONDecodeError as e:
        raise SystemExit(f"O settings.json tem um erro de digitação (linha {e.lineno}): {e.msg}")
    if path is None:
        # palavras de busca do nicho da vez, gravadas pelo rodizio.py
        try:
            cfg.update(json.loads((ROOT / "data" / "ciclo.json").read_text(encoding="utf-8")))
        except (FileNotFoundError, ValueError):
            pass
    return cfg
