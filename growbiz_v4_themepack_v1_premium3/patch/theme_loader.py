import json, pathlib

THEMES_DIR = pathlib.Path(__file__).resolve().parent / "themes"
ALLOWED = {"luxe_minimal","bold_modern","clean_corporate"}

def load_theme(theme_id: str):
    if theme_id not in ALLOWED:
        raise ValueError(f"Theme not allowed: {theme_id}")
    p = THEMES_DIR / f"{theme_id}.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    # convenience: provide direct dot-access style via dict
    return data
