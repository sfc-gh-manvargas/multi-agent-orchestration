"""Build multi-agents-story.html: a one-page explainer with small looping SVG scenes (no scripts, no network).

Each scene is a spec: nodes (id, name, sub, x, y, w, h, skip), edges (from, to, skip), pulses
(from, to, start, dur, reverse) and highlights (id, at). Scenes loop with SVG animation (SMIL) and
are hidden under prefers-reduced-motion. Fonts and the Snowflake mark are inlined.
harness_surfaces_build.py reuses ASSETS, font_face and cs.
Run: uv run python story_build.py
"""
import base64
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ASSETS = HERE / "story_assets"
sys.path.insert(0, str(ASSETS))
import clip_specs as cs  # noqa: E402  (provides the Snowflake mark)

OUT = HERE / "multi-agents-story.html"

W = 760  # scene width (viewBox units)
EPS = 0.0001


def N(id, name, sub, x, y, w, h=60, skip=False):
    return dict(id=id, name=name, sub=sub, x=x, y=y, w=w, h=h, skip=skip)


# All flows run left to right; a pulse with rev=True travels the same edge back (a result returning).
SCENES = {
    "coco": dict(h=240, T=7.5, nodes=[
        N("lead", "Lead agent", "patient_fanout.md", 10, 90, 190),
        N("sa", "note-summary", "one per patient", 300, 20, 200),
        N("sb", "note-coding", "one per patient", 300, 160, 200),
        N("out", "out/*.json", "one file per sub-agent", 590, 90, 160),
    ], edges=[("lead", "sa"), ("lead", "sb"), ("sa", "out"), ("sb", "out")],
        pulses=[("lead", "sa", 0.8, 0.9, False), ("lead", "sb", 0.8, 0.9, False),
                ("sa", "out", 2.8, 0.9, False), ("sb", "out", 2.8, 0.9, False)],
        highlights=[("sa", 1.7), ("sb", 1.7), ("out", 3.7), ("lead", 4.8)]),
    "master": dict(h=260, T=9, nodes=[
        N("c", "Caller", "user or app", 10, 100, 100),
        N("m", "CLINICAL_MASTER_AGENT", "routing in its instructions", 150, 100, 200),
        N("p1", "ASK_SUMMARY_AGENT", "custom tool · procedure", 400, 30, 170),
        N("p2", "ASK_CODING_AGENT", "custom tool · procedure", 400, 170, 170),
        N("s1", "SUMMARY_AGENT", "own prompt + grants", 620, 30, 130),
        N("s2", "CODING_AGENT", "own prompt + grants", 620, 170, 130),
    ], edges=[("c", "m"), ("m", "p1"), ("m", "p2"), ("p1", "s1"), ("p2", "s2")],
        pulses=[("c", "m", 0.6, 0.8, False),
                ("m", "p1", 1.8, 0.8, False), ("m", "p2", 2.2, 0.8, False),
                ("p1", "s1", 2.8, 0.7, False), ("p2", "s2", 3.2, 0.7, False),
                ("p1", "s1", 4.6, 0.7, True), ("p2", "s2", 5.0, 0.7, True),
                ("m", "p1", 5.5, 0.8, True), ("m", "p2", 5.8, 0.8, True),
                ("c", "m", 7.0, 0.8, True)],
        highlights=[("s1", 3.5), ("s2", 3.9), ("m", 6.7)]),
    "router": dict(h=260, T=8, nodes=[
        N("c", "Caller", "CoWork · REST", 10, 100, 110),
        N("p", "CLINICAL_PROFILE", "agent_router tool", 160, 100, 220),
        N("s1", "SUMMARY_AGENT", "USAGE granted", 470, 30, 200),
        N("s2", "CODING_AGENT", "no USAGE · skipped (399569)", 470, 170, 200, skip=True),
    ], edges=[("c", "p"), ("p", "s1"), ("p", "s2:skip")],
        pulses=[("c", "p", 0.6, 0.8, False), ("p", "s1", 1.8, 0.9, False),
                ("p", "s1", 3.6, 0.9, True), ("c", "p", 5.0, 0.8, True)],
        highlights=[("p", 1.5), ("s1", 2.7), ("p", 4.5)]),
    "sql": dict(h=240, T=7, nodes=[
        N("r", "R_ROUTER", "AI_CLASSIFY · reads a stream", 10, 90, 200),
        N("t1", "S_DISCHARGE", "AI_COMPLETE · AFTER R_ROUTER", 300, 20, 200),
        N("t2", "S_RADIOLOGY", "AI_COMPLETE · AFTER R_ROUTER", 300, 160, 200),
        N("a", "A_REDUCE", "AI_AGG · AFTER both", 590, 90, 160),
    ], edges=[("r", "t1"), ("r", "t2"), ("t1", "a"), ("t2", "a")],
        pulses=[("r", "t1", 0.8, 0.9, False), ("r", "t2", 0.8, 0.9, False),
                ("t1", "a", 2.9, 0.9, False), ("t2", "a", 2.9, 0.9, False)],
        highlights=[("t1", 1.7), ("t2", 1.7), ("a", 3.8)]),
}


def _anchors(a, b):
    x1, y1 = a["x"] + a["w"], a["y"] + a["h"] / 2
    x2, y2 = b["x"] - 2, b["y"] + b["h"] / 2  # stop just short so the arrowhead is visible
    xm = (x1 + x2) / 2
    return f"M{x1} {y1} C{xm} {y1} {xm} {y2} {x2} {y2}"


def _times(*ts, T):
    return ";".join(f"{t:.4f}" for t in ts)


def scene_svg(name, spec):
    T = spec["T"]
    nodes = {n["id"]: n for n in spec["nodes"]}
    mid = f"arr-{name}"
    out = [f'<svg id="{name}-orchestration-flow" class="scene" viewBox="0 0 {W} {spec["h"]}" role="img" aria-label="{html.escape(name)} sub-agent flow">',
           f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
           f'<path d="M0 0 L10 5 L0 10 z"/></marker></defs>']
    paths = {}
    for e in spec["edges"]:
        a, b = e[0], e[1].split(":")[0]
        skip = e[1].endswith(":skip")
        d = _anchors(nodes[a], nodes[b])
        paths[(a, b)] = d
        out.append(f'<path class="edge{" skip" if skip else ""}" d="{d}" marker-end="url(#{mid})"/>')
    hl = {}
    for hid, at in spec["highlights"]:
        hl.setdefault(hid, []).append(at)
    for n in spec["nodes"]:
        cx = n["x"] + n["w"] / 2
        anim = ""
        if n["id"] in hl:
            starts = sorted(hl[n["id"]])
            kt, vals = [0.0], [2]
            for s in starts:
                a, b = s / T, (s + 0.8) / T
                kt += [a, a + EPS, b, b + EPS]
                vals += [2, 5, 5, 2]
            kt.append(1.0)
            vals.append(2)
            anim = (f'<animate attributeName="stroke-width" values="{";".join(map(str, vals))}" '
                    f'keyTimes="{_times(*kt, T=T)}" dur="{T}s" repeatCount="indefinite"/>')
        out.append(f'<rect class="{"skip" if n["skip"] else ""}" x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="10">{anim}</rect>')
        out.append(f'<text class="nm" x="{cx}" y="{n["y"] + n["h"] / 2 - 3}">{html.escape(n["name"])}</text>')
        out.append(f'<text class="sb" x="{cx}" y="{n["y"] + n["h"] / 2 + 14}">{html.escape(n["sub"])}</text>')
    for a, b, start, dur, rev in spec["pulses"]:
        s, e = start / T, (start + dur) / T
        kp = "1;1;0;0" if rev else "0;0;1;1"
        out.append(
            '<circle class="dot" r="6" opacity="0">'
            f'<animateMotion path="{paths[(a, b)]}" dur="{T}s" repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="{kp}" keyTimes="{_times(0, s, e, 1, T=T)}"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="{_times(0, s, s + EPS, e, e + EPS, 1, T=T)}" dur="{T}s" repeatCount="indefinite"/></circle>')
    out.append("</svg>")
    return "".join(out)


def font_face(family, weight, file):
    b64 = base64.b64encode((ASSETS / file).read_bytes()).decode()
    return f"@font-face {{ font-family: '{family}'; font-weight: {weight}; src: url(data:font/woff2;base64,{b64}) format('woff2'); }}"


def main():
    meta = {
        "schemaVersion": 1,
        "generated": "2026-12-09",
        "intent": "One-page explainer of AI orchestration in Snowflake, from fixed SQL workflows to agent routing and multi-agent investigation.",
        "producerNotes": "Hand-written in story_template.html; scene specs live in SCENES (story_build.py). "
                         "Code snippets are abbreviated from examples/ and are illustrative, not executed.",
        "sections": [
            {"id": "fan-out-and-fan-in", "title": "The one picture"},
            {"id": "orchestration-choices", "title": "Two choices"},
            {"id": "cowork-multi-agents", "title": "CoWork and multi-agents", "dataSources": [
                {"type": "url", "url": "https://www.snowflake.com/en/blog/engineering/arcticswarm-hybrid-deep-research/"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork#deep-research"},
                {"type": "url", "url": "https://docs.snowflake.com/en/release-notes/2026/other/2026-07-07-snowflake-cowork-deep-research-ga"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-router"},
            ]},
            {"id": "platform-comparison", "title": "Pick a platform"},
            {"id": "scheduled-orchestration", "title": "Run it with nobody at the keyboard"},
            {"id": "orchestration-glossary", "title": "Words you will hear"},
        ],
    }
    page = (HERE / "story_template.html").read_text()
    for name, spec in SCENES.items():
        page = page.replace(f"%%SCENE_{name}%%", scene_svg(name, spec))
    page = (page.replace("%%FONTS%%", "\n".join([font_face("Texta", 900, "Texta-Black.woff2"),
                                                  font_face("Lato", 400, "Lato-Regular.woff2")]))
            .replace("%%META%%", json.dumps(meta, indent=2))
            .replace("%%MARK%%", cs.MARK))
    OUT.write_text(page)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(SCENES)} scenes)")


if __name__ == "__main__":
    main()
