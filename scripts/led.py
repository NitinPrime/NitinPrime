"""A small LED matrix that draws into animated SVG. One dot per cell, dot size is brightness."""
import io, os
import numpy as np
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 6
LEVELS = [(0.12, 0.34, 0.38), (0.36, 0.5, 0.62), (0.6, 0.64, 0.85), (0.84, 0.78, 1.0)]  # threshold, dot width, opacity
WARM, EMBER = "#fff1e0", "#ff8f4d"


class Text:
    """Lettering as outlines, because GitHub does not load fonts inside images."""
    cache = {}

    @classmethod
    def face(cls, wght, wdth):
        key = (wght, wdth)
        if key not in cls.cache:
            f = instantiateVariableFont(TTFont(os.path.join(HERE, "flex.woff2")), {"wght": wght, "wdth": wdth})
            f.flavor = None
            raw = io.BytesIO(); f.save(raw)
            cls.cache[key] = (f, f.getGlyphSet(), f.getGlyphOrder(), hb.Font(hb.Face(raw.getvalue())))
        return cls.cache[key]

    @classmethod
    def path(cls, text, x, y, size, fill, wght=400, wdth=100, track=0.0, anchor="start"):
        f, glyphs, order, font = cls.face(wght, wdth)
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(font, buf)
        k = size / f["head"].unitsPerEm
        width = sum(p.x_advance * k + track * size for p in buf.glyph_positions) - track * size
        if anchor == "end": x -= width
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace("-0.", "-.") if v else "0")
        cx = x
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, cx + pos.x_offset * k, y - pos.y_offset * k)))
            cx += pos.x_advance * k + track * size
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


class Frame:
    def __init__(self, cols, rows):
        self.c, self.r = cols, rows
        self.layers = {k: Image.new("L", (cols * SS, rows * SS)) for k in "we"}
        self.pens = {k: ImageDraw.Draw(v) for k, v in self.layers.items()}

    def _v(self, a): return int(max(0, min(1, a)) * 255)
    def rect(self, x, y, w, h, a=1, k="w"):
        if w * SS >= 1 and h * SS >= 1: self.pens[k].rectangle([x * SS, y * SS, (x + w) * SS - 1, (y + h) * SS - 1], fill=self._v(a))
    def disc(self, x, y, r, a=1, k="w"): self.pens[k].ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=self._v(a))
    def ring(self, x, y, r, t=1, a=1, k="w"):
        self.pens[k].ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=self._v(a), width=round(t * SS))
    def line(self, pts, t=1, a=1, k="w"):
        self.pens[k].line([(x * SS, y * SS) for x, y in pts], fill=self._v(a), width=max(1, round(t * SS)), joint="curve")
    def poly(self, pts, a=1, k="w"): self.pens[k].polygon([(x * SS, y * SS) for x, y in pts], fill=self._v(a))
    def dot(self, x, y, a=1, k="w"): self.rect(np.floor(x), np.floor(y), 1, 1, a, k)
    def corners(self, x, y, w, h, n=3, a=1, k="w"):
        x, y, w, h = round(x), round(y), round(w), round(h)
        for cx, dx in ((x, 1), (x + w - 1, -1)):
            for cy, dy in ((y, 1), (y + h - 1, -1)):
                self.rect(min(cx, cx + dx * (n - 1)), cy, n, 1, a, k); self.rect(cx, min(cy, cy + dy * (n - 1)), 1, n, a, k)

    def levels(self):
        """-> int array, 0 off, 1..4 warm, 5..8 ember"""
        out = np.zeros((self.r, self.c), int)
        for base, k in ((0, "w"), (4, "e")):
            v = np.asarray(self.layers[k].resize((self.c, self.r), Image.BOX), float) / 255
            for i, (th, _, _) in enumerate(LEVELS): out[v >= th] = base + i + 1
        return out


def dots(mask):
    d = []
    for y, row in enumerate(mask):
        x = 0
        while x < len(row):
            if row[x]:
                n = x
                while n + 1 < len(row) and row[n + 1]: n += 1
                d.append(f"M{x} {y}h{n - x if n > x else ''}.01"); x = n
            x += 1
    return "".join(d)


def paths(grid): return "".join(f'<path class="l{v}" d="{dots(grid == v)}"/>' for v in range(1, 9) if (grid == v).any())


def matrix(scene, cols, rows, seconds, fps, x, y, pitch, still=0.6):
    """Animated dots + the css they need. Cells that never change are written once."""
    n = round(seconds * fps)
    grids = []
    for i in range(n):
        f = Frame(cols, rows); scene(f, i / n); grids.append(f.levels())
    stack = np.stack(grids)
    fixed = (stack == stack[0]).all(0)
    body = paths(np.where(fixed, stack[0], 0))
    # consecutive identical frames share one group
    runs = []
    for i in range(n):
        g = np.where(fixed, 0, stack[i])
        if runs and (runs[-1][2] == g).all(): runs[-1][1] += 1
        else: runs.append([i, 1, g])
    key = int(still * n)
    # Each frame outlasts its slot by a millisecond, so rounding can never leave the panel dark.
    spans = sorted({r[1] for r in runs})
    for start, length, g in runs:
        on = " k" if start <= key < start + length else ""
        body += f'<g class="f s{length}{on}" style="animation-delay:{start / fps - seconds:.4f}s">{paths(g)}</g>'
    css = "".join(f"@keyframes s{s}{{0%{{opacity:1}}{100 * (s / n + 0.001 / seconds):.4f}%,to{{opacity:0}}}}" for s in spans)
    css += f".f{{opacity:0;animation:{seconds}s step-end infinite}}" + "".join(f".s{s}{{animation-name:s{s}}}" for s in spans) + ".k{opacity:1}"
    css += "path[class]{fill:none;stroke-linecap:round;stroke-dasharray:0 1}"
    for i, (_, w, o) in enumerate(LEVELS):
        css += f".l{i + 1},.l{i + 5}{{stroke-width:{w};stroke-opacity:{o}}}"
    css += ".l1,.l2,.l3,.l4{stroke:%s}.l5,.l6,.l7,.l8{stroke:%s}" % (WARM, EMBER)
    css += "@media(prefers-reduced-motion:reduce){.f{animation:none}}"
    grid = (f'<pattern id="g" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse" x="{x}" y="{y}">'
            f'<circle cx="{pitch / 2}" cy="{pitch / 2}" r="{pitch * .15:.2f}" fill="#24282e"/></pattern>')
    field = f'<rect x="{x}" y="{y}" width="{cols * pitch}" height="{rows * pitch}" fill="url(#g)"/>'
    return css, grid, field + f'<g transform="translate({x + pitch / 2} {y + pitch / 2})scale({pitch})">{body}</g>'
