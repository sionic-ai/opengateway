#!/usr/bin/env python3
"""Generate the README stat cards in assets/stats/ (light and dark SVGs).

Model and maker counts come from the public catalog at
https://apis.opengateway.ai/v1/models, so re-running this keeps them current.
"""
import json
import pathlib
import urllib.request

CATALOG_URL = "https://apis.opengateway.ai/v1/models"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "stats"

BLUE = "#5aa8f5"
CYAN = "#22d3ee"
THEMES = {
    "light": {"bg": "#ffffff", "border": "#e3e8ee", "value": "#1a1f24", "label": "#5b6672"},
    "dark": {"bg": "#0d1117", "border": "#30363d", "value": "#ffffff", "label": "#9aa5b1"},
}


def round_down(n: int, step: int) -> int:
    return n - n % step if n >= step else n


def catalog_stats() -> dict:
    req = urllib.request.Request(CATALOG_URL, headers={"User-Agent": "opengateway-readme"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        models = json.load(resp)["data"]
    ids = [m["id"] for m in models]
    return {
        "models": len(ids),
        "makers": len({i.split("/", 1)[0] for i in ids}),
        "ultrafast": sum("ultrafast" in i for i in ids),
    }


def card(value: str, label: str, theme: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="208" height="96" viewBox="0 0 208 96" role="img" aria-label="{value} {label}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{BLUE}"/>
      <stop offset="1" stop-color="{CYAN}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="207" height="95" rx="12" fill="{theme['bg']}" stroke="{theme['border']}"/>
  <rect x="16" y="16" width="28" height="4" rx="2" fill="url(#g)"/>
  <text x="16" y="56" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="28" font-weight="700" fill="{theme['value']}">{value}</text>
  <text x="16" y="80" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" fill="{theme['label']}">{label}</text>
</svg>
"""


def main() -> None:
    s = catalog_stats()
    cards = {
        "models": (f"{round_down(s['models'], 10)}+", "Models in the catalog"),
        "makers": (str(s["makers"]), "Model makers"),
        "ultrafast": (str(s["ultrafast"]), "UltraFast models"),
        "speed": ("800+", "tok/s on UltraFast"),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (value, label) in cards.items():
        for theme_name, theme in THEMES.items():
            (OUT / f"stat-{name}-{theme_name}.svg").write_text(card(value, label, theme))
    print(json.dumps(s))


if __name__ == "__main__":
    main()
