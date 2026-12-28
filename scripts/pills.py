"""Link buttons with a tiny LED icon.  python pills.py"""
import os
from led import Text, dots
import numpy as np
OUT = os.environ.get("OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
ICONS = {
    "portfolio": ["##.....##", "##.....##", "##.....##", "##.....##", "##.....##"],
    "resume": ["#########", ".........", "######...", ".........", "########."],
    "linkedin": ["##.......", ".........", "##.####..", "##.##.##.", "##.##.##."],
    "email": ["#########", "##.....##", "#.##.##.#", "#...#...#", "#########"],
}
for name, label in dict(portfolio="Portfolio", resume="Résumé", linkedin="LinkedIn", email="Email").items():
    first = name == "portfolio"
    text, w = Text.path(label, 51, 27.6, 16, "#0a0b0d" if first else "#f3f4f6", 560, 104)
    W, H = round(51 + w + 22), 44
    grid = np.array([[c == "#" for c in row] for row in ICONS[name]])
    ink = "#0a0b0d" if first else "#ff8f4d"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{label}</title>'
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="21.5" fill="{"#e58a4e" if first else "#08090b"}" stroke="{"#e58a4e" if first else "#2b2f36"}"/>'
           f'<path d="{dots(grid)}" transform="translate(20.3 16.4)scale(2.8)" fill="none" stroke="{ink}" stroke-width=".82" stroke-linecap="round" stroke-dasharray="0 1"/>{text}</svg>')
    open(os.path.join(OUT, f"link-{name}.svg"), "w", encoding="utf8", newline="\n").write(svg)
    print(name, W, H)
