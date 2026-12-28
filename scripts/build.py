"""Builds the project tiles.  pip install fonttools brotli uharfbuzz numpy pillow ; python build.py [name ...]"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from led import Text, matrix
from scenes import SCENES, C, R

OUT = os.environ.get("OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
W, H, PITCH = 412, 242, 5

# name: title, figure on the right, one or two lines of description
COPY = {
    "chiefpulse": ("ChiefPulse", "Founding engineer", ["An AI chief of staff for founders. It reads the", "inbox and calendar, then writes the brief."]),
    "accident": ("Accident detection", "~85% accuracy", ["A CNN that spots crashes in live video. Built in", "7 days at the National University of Singapore."]),
    "spoiler": ("GTA 6 Spoiler Blocker", "1,000 users", ["A Chrome extension that hides leaks on YouTube,", "Reddit and Google. Everything stays on device."]),
    "nyayalens": ("NyayaLens", "Cites its sources", ["Describe a legal problem in plain language. Get", "Indian law, argued from both sides."]),
    "agentlens": ("AgentLens", "Python SDK", ["Observability for AI agents: traces, cost, latency,", "evals, and regressions between versions."]),
    "machines": ("Equipment Approval", "10 hours saved a month", ["Runs the inventory at PSG’s industrial research", "centre: 37+ machines, live, across departments."]),
    "retina": ("Finding the optic disc", "Published, CVR 2026", ["An evolutionary search that finds the optic disc", "in damaged retinas. Co-authored paper."]),
    "drone": ("Indoor drone", "ROS and Gazebo", ["Tell it where to go in plain English. It looks up", "the room, plans, then flies. In simulation."]),
}


def tile(name):
    scene, seconds, fps, still = SCENES[name]
    title, figure, lines = COPY[name]
    css, grid, art = matrix(scene, C, R, seconds, fps, 1, 1, PITCH, still)
    text, tw = Text.path(title, 20, 184, 19, "#f3f4f6", 620, 110, -0.01)
    fig, fw = Text.path(figure, W - 20, 184, 13.5, "#eda06b", 540, 100, 0, "end")
    assert tw + fw < W - 56, name
    body = ""
    for i, line in enumerate(lines):
        p, lw = Text.path(line, 20, 207 + i * 18.5, 14, "#a9aeb7", 400, 100)
        assert lw < W - 38, (name, line, lw)
        body += p
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{title}</title>'
           f'<style>{css}</style><defs>{grid}<clipPath id="c"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17"/></clipPath></defs>'
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="#08090b" stroke="#2b2f36"/>'
           f'<g clip-path="url(#c)">{art}</g>{text}{fig}{body}</svg>')
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf8", newline="\n") as f: f.write(svg)
    return name, len(svg)


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as pool:
        for name, size in pool.map(tile, sys.argv[1:] or list(SCENES)): print(f"{name:12} {size / 1000:.0f} kB")
