"""One scene per project. Each acts out what the project does; ember marks what the system caught."""
import math
import numpy as np

C, R = 82, 30


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(u, a, b): return max(0.0, min(1.0, (u - a) / (b - a)))
def mix(a, b, t): return a + (b - a) * t


def chiefpulse(f, u):
    """An inbox's worth of noise settles into a short brief. The first line is the one that matters."""
    rng = np.random.default_rng(5)
    rows = [(6, 58, "e"), (13, 46, "w"), (20, 52, "w")]
    slots = [(16 + i, y + j, k) for y, w, k in rows for i in range(0, w, 1) for j in (0, 1)]
    bullets = [(9 + i, y + j, k) for y, _, k in rows for i in range(3) for j in range(-1, 2)]
    slots = [s for s in slots if (s[0] * 7) % 23 > 2] + bullets
    for i, (tx, ty, k) in enumerate(slots):
        sx, sy = rng.uniform(1, C - 1), rng.uniform(1, R - 1)
        px, py, sp = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.integers(1, 3)
        d = 0.16 * tx / C + rng.uniform(0, 0.06)
        t = ease(seg(u, 0.2 + d, 0.36 + d)) * (1 - ease(seg(u, 0.86, 0.99)))
        nx = sx + 3 * math.sin(6.283 * u * sp + px); ny = sy + 1.6 * math.cos(6.283 * u * sp + py)
        a = mix(0.42 if i % 3 else 0.7, 1, t)
        if i % 2 and t < 0.05: continue
        f.dot(mix(nx, tx, t), mix(ny, ty, t), a, k if t > 0.9 else "w")


def car(f, x, y, d=1, a=1.0):
    """Side view, about 19 by 8. d is the way it faces."""
    px = lambda v: x + (v if d > 0 else 19 - v)
    f.poly([(px(3.2), y + 3.6), (px(6), y), (px(12), y), (px(15.4), y + 3.6)], a)
    f.poly([(px(0), y + 3.4), (px(17.2), y + 3.4), (px(19), y + 4.6), (px(19), y + 7), (px(0), y + 7)], a)
    for a0, a1 in ((5.6, 8.6), (9.6, 12.6)): f.rect(min(px(a0), px(a1)), y + 1, 3, 2, 0)
    for wx in (4.4, 14.6): f.disc(px(wx), y + 7, 2.2, 0); f.disc(px(wx), y + 7, 1.6, a)


def accident(f, u):
    """Two cars, two tracked boxes, one collision."""
    hit = 0.42
    for x in range(-8, C, 12): f.rect(x + 4, 27, 6, 1, 0.45)
    t = seg(u, 0.0, hit)
    lx, rx = mix(-15, 21.5, t), mix(C - 4, 40.5, t)
    after = seg(u, hit, 0.56); out = seg(u, 0.93, 1.0)
    if after > 0:
        back = 1 - (1 - after) ** 3
        lx -= 4 * back; rx += 4 * back
    hop = 1.6 * math.sin(math.pi * after)
    a = 1 - out
    if a > 0.02:
        car(f, lx, 16 - hop, 1, a); car(f, rx, 16 - hop, -1, a)
    if after == 0:
        f.corners(lx - 3, 11, 25, 17, 4, 0.62); f.corners(rx - 3, 11, 25, 17, 4, 0.62)
    elif a > 0.02:
        for i in range(14):
            ang = math.pi + i * math.pi / 13; r = 3 + 15 * after
            if after < 1: f.dot(40.5 + math.cos(ang) * r * 1.3, 18 + math.sin(ang) * r, (1 - after) * 1.1, "e")
        g = 1 - (1 - seg(u, 0.46, 0.54)) ** 3
        if u > 0.46:
            pad = 5 * (1 - g); on = 1 if u > 0.66 or int((u - 0.46) * 60) % 4 < 3 else 0.25
            f.corners(13 - pad, 8 - pad * .6, 56 + 2 * pad, 21 + pad * .6, 7, on * a, "e")
            for y in (1, 2, 3): f.rect(40, y, 2, 1, on * a, "e")
            f.rect(40, 5, 2, 1, on * a, "e")


def spoiler(f, u):
    """A feed scrolls by. The post with the leak in it gets blocked before you can read it."""
    H, cards = 15, 6
    off = u * H * cards
    noise = np.random.default_rng(3).random((H, C))
    for i in range(cards + 3):
        y = i * H - off + 1.5; k = i % cards
        if y > R or y < -H: continue
        leak = k in (2, 4)
        x0 = 9
        block = ease(seg(12.5 - y, 0, 5)) if leak else 0
        c = "e" if leak else "w"
        if block < 1:
            a = 1 - block
            f.rect(x0, y, 17, 11, 0.36 * a if not leak else 0.95 * a, c)
            if not leak:
                f.poly([(x0 + 6.5, y + 3), (x0 + 11.5, y + 5.5), (x0 + 6.5, y + 8)], 1)
            else:
                f.poly([(x0 + 6.5, y + 3), (x0 + 11.5, y + 5.5), (x0 + 6.5, y + 8)], 0, c)
            w = [38, 31, 42, 35, 40, 33][k]
            f.rect(x0 + 21, y + 1, w, 2, 0.95 * a, c); f.rect(x0 + 21, y + 5, w * .62, 1, 0.5 * a, c); f.rect(x0 + 21, y + 8, w * .4, 1, 0.5 * a, c)
        if block > 0:
            for yy in range(11):
                for xx in range(64):
                    if (xx + yy) % 2 == 0 and noise[yy, xx] < 0.9 * block: f.rect(x0 + xx, round(y) + yy, 1, 1, 0.3 + 0.12 * noise[yy, xx])


def scales(f, u):
    """Each side puts its argument on the pan. Sources arrive, and it settles level."""
    cx, top = 41, 5
    left = [0.08, 0.34]; right = [0.2, 0.46]
    def settle(at): return ease(seg(u, at + 0.06, at + 0.15))
    tilt = -sum(settle(a) for a in left) + sum(settle(a) for a in right)
    clear = 1 - ease(seg(u, 0.92, 0.985))
    ang = tilt * 0.13 + 0.025 * math.sin(6.283 * u * 4) * (1 - seg(u, 0.6, 0.72))
    arm = 25
    ends = [(cx - arm * math.cos(ang), top + 2 - arm * math.sin(ang)), (cx + arm * math.cos(ang), top + 2 + arm * math.sin(ang))]
    f.line([ends[0], ends[1]], 1.3)
    f.rect(cx - 0.75, top, 1.5, 21); f.rect(cx - 7, 26, 14, 1.4); f.rect(cx - 4, 25, 8, 1)
    for (ex, ey), drops in zip(ends, (left, right)):
        py = ey + 12
        f.line([(ex, ey), (ex - 8, py)], 0.8, 0.6); f.line([(ex, ey), (ex + 8, py)], 0.8, 0.6)
        f.poly([(ex - 10, py), (ex + 10, py), (ex + 6.5, py + 3), (ex - 6.5, py + 3)], 1)
        for j, at in enumerate(drops):
            t = seg(u, at, at + 0.07)
            if t > 0 and clear > 0.02:
                y = mix(-4, py - 3 - 3 * j, t * t)
                f.rect(ex - 5 + j, y, 10 - 2 * j, 2, 0.85 * clear)
    lit = ease(seg(u, 0.62, 0.7)) * clear
    f.disc(cx, top + 2, 3.2, 0); f.disc(cx, top + 2, 2.4, 1 - lit)
    if lit > 0.05: f.disc(cx, top + 2, 2.8, lit, "e")


def traces(f, u):
    """A run unfolds span by span. One of them is where the time went."""
    spans = [(6, 70, 0), (9, 14, 1), (12, 8, 2), (24, 34, 1), (27, 27, 2), (59, 15, 1), (62, 8, 2)]
    head = 13 + 67 * seg(u, 0.0, 0.66)
    out = 1 - ease(seg(u, 0.92, 0.985))
    for i, (x, w, d) in enumerate(spans):
        y = 2 + i * 4
        shown = min(w, head - x)
        slow = i == 4
        if shown > 0:
            over = slow and shown > 13
            blink = 1 if u < 0.68 or u > 0.84 or int((u - 0.68) * 50) % 2 == 0 else 0.45
            f.rect(x, y, shown, 2, out * (blink if over else (1 if d == 0 else 0.8 if d == 1 else 0.5)), "e" if over else "w")
        f.rect(2, y, 1, 2, 0.4)
    if u < 0.66: f.rect(round(head), 0, 1, R, 0.42)


def machines(f, u):
    """37 machines. Someone asks for one, someone approves it."""
    asks = {4: 0.04, 17: 0.16, 29: 0.3, 9: 0.42, 33: 0.55, 21: 0.66}
    rng = np.random.default_rng(12); busy = set(rng.choice([i for i in range(37) if i not in asks], 9, replace=False))
    i = 0
    for row, count in enumerate((13, 12, 12)):
        for col in range(count):
            x, y = 3 + col * 6 + (3 if count == 12 else 0), 3 + row * 9
            state = "busy" if i in busy else "free"
            if i in asks:
                t = u - asks[i]
                if 0 <= t < 0.13: state = "ask"
                elif 0.13 <= t < 0.3: state = "busy"
            if state == "ask":
                if int(t * 45) % 2 == 0 or t > 0.09: f.rect(x, y, 5, 6, 1, "e")
                else: f.rect(x, y, 5, 6, 0.4, "e")
            elif state == "busy":
                f.rect(x, y, 5, 6, 0.4); f.rect(x + 1, y + 1, 3, 4, 0)
            else:
                f.rect(x, y, 5, 6, 0.95); f.rect(x + 1, y + 1, 3, 2, 0)
            i += 1


def retina(f, u):
    """The search population closes in on the optic disc and ignores the bright distractors."""
    dx, dy = 25.5, 14.5
    f.ring(41, 15, 38, 0.9, 0.42)
    for a0, bend, w in ((-1.0, 0.045, 1.1), (1.0, -0.045, 1.1), (-0.45, 0.02, .8), (0.5, -0.022, .8), (-2.1, -0.05, .8), (2.1, 0.05, .8)):
        x, y, a, pts = dx, dy, a0, []
        for _ in range(26):
            pts.append((x, y)); x += 2 * math.cos(a); y += 1.5 * math.sin(a); a += bend * 2
        f.line(pts, w, 0.5)
    rng = np.random.default_rng(8)
    for _ in range(11): f.dot(rng.uniform(40, 72), rng.uniform(5, 25), 0.62)
    f.disc(dx, dy, 4.4, 0); f.disc(dx, dy, 3.9, 0.72)
    gens = 14; g = min(gens, int(seg(u, 0.05, 0.6) * gens)); out = u > 0.95
    for i in range(24):
        r2 = np.random.default_rng(100 + i); x, y = r2.uniform(6, 77), r2.uniform(2, 28)
        for k in range(g):
            pull = r2.uniform(0.05, 0.42); x += (dx - x) * pull + r2.normal(0, 2.4 * (1 - k / gens) ** 1.5); y += (dy - y) * pull + r2.normal(0, 1.8 * (1 - k / gens) ** 1.5)
        if g < gens and not out: f.rect(math.floor(x), math.floor(y), 1, 1, 1)
        if g < gens and not out and i % 3 == 0: f.rect(math.floor(x) + 1, math.floor(y), 1, 1, 1)
    if g >= gens and not out:
        t = ease(seg(u, 0.6, 0.68)); r = mix(12, 6.8, t)
        f.ring(dx, dy, r, 1.3, 1, "e")
        if t == 1:
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): f.rect(math.floor(dx + sx * 9) - (sx < 0), math.floor(dy + sy * 9), 2 if sx else 1, 2 if sy else 1, 1, "e")


def drone(f, u):
    """'Fly to the red cabinet.' Up, over the shelf, and hold."""
    f.rect(0, 28, C, 1, 0.45)
    f.rect(30, 14, 11, 14, 0.5); f.rect(31, 15, 9, 3.6, 0); f.rect(31, 20, 9, 3.4, 0); f.rect(31, 24.6, 9, 3.4, 0)
    for x, y, w in ((32, 16, 2), (36, 16, 3), (33, 21, 4), (37, 26, 2)): f.rect(x, y, w, 2.6, 0.38)
    found = 1 if u > 0.62 else 0.55
    f.rect(63, 11, 13, 17, found, "e"); f.rect(69, 12, 1, 15, 0, "e"); f.rect(67, 18, 1, 3, 0, "e"); f.rect(71, 18, 1, 3, 0, "e")
    keys = [(0, 15, 24.6), (0.08, 15, 24.6), (0.24, 17, 9), (0.46, 38, 6), (0.62, 50, 13), (0.8, 50, 13), (0.9, 30, 5.5), (0.97, 15, 14), (1.0, 15, 24.6)]
    for (a, x0, y0), (b, x1, y1) in zip(keys, keys[1:]):
        if a <= u < b or b == 1.0 and u >= a:
            t = ease((u - a) / (b - a)); x, y = mix(x0, x1, t), mix(y0, y1, t); break
    if 0.24 < u < 0.9: y += 0.7 * math.sin(6.283 * u * 9)
    fly = 0.08 < u
    f.rect(x - 3.5, y, 7, 2.4); f.rect(x - 9, y + .4, 18, 1, 0.8)
    f.rect(x - 2.5, y + 2.4, 1, 1, .6); f.rect(x + 1.5, y + 2.4, 1, 1, .6)
    for s in (-1, 1):
        cx = x + s * 8; f.rect(cx - .5, y - 1, 1, 1.6)
        phase = int(u * 200) % 2
        w = (5, 3)[phase] if fly else 5
        f.rect(cx - w, y - 2, 2 * w, 1, 0.95 if not phase else 0.6)


SCENES = dict(chiefpulse=(chiefpulse, 6, 12, .6), accident=(accident, 5, 14, .7), spoiler=(spoiler, 9, 12, .22), nyayalens=(scales, 7, 12, .75),
              agentlens=(traces, 6, 12, .7), machines=(machines, 7, 10, .1), retina=(retina, 6, 10, .75), drone=(drone, 8, 12, .7))
