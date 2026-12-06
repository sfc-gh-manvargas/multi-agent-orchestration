"""Scene specs and layout helpers shared by story_build.py and harness_surfaces_build.py.

Each spec lists nodes, edges, pulses (dots flowing along edges), highlights and payoff pills.
"""
from pathlib import Path

HERE = Path(__file__).parent
# Snowflake mark: the wordmark's single path, cropped by viewBox to the symbol and recolored blue.
import re
MARK = re.search(r'<path[^>]*/>', (HERE / "snowflake-white.svg").read_text(), re.S).group(0)
MARK = MARK.replace('class="cls-1"', 'fill="#29B5E8" fill-rule="evenodd"')

CLIPS = {
    "multi-agent-overview": {
        "eyebrow": "Multi-agent orchestration in Snowflake",
        "title": "Five ways to run <b>agents</b>",
        "duration": 12.5, "nodeH": 150,
        "nodes": [
            ("a", "CoCo automations", "AGENT TASK · /workspace", 160, 330, 220, 0.9),
            ("b", "CoCo headless", "cortex exec + cron / CI", 400, 330, 220, 1.1),
            ("c", "Cortex Agents", "DATA_AGENT_RUN in a TASK", 640, 330, 220, 1.3),
            ("d", "CoWork", "chat + automations", 880, 330, 220, 1.5),
            ("e", "AI Functions", "task graphs · dynamic tables", 1120, 330, 220, 1.7),
        ],
        "edges": [], "pulses": [],
        "highlights": [("a", 3.6), ("b", 3.6), ("c", 5.6), ("d", 5.6), ("e", 7.6)],
        "pills": [
            ("Needs bash, git, files  →  CoCo", 3.4, 485),
            ("Needs governed data answers  →  Cortex Agents", 5.4, 550),
            ("High-volume, fixed topology  →  AI Functions", 7.4, 615),
        ],
    },
    "multi-agent": {
        "eyebrow": "Pattern 1 · Multi-agent",
        "title": "Specialists share <b>one toolkit</b>",
        "duration": 9.5, "nodeH": 100,
        "nodes": [
            ("t", "TOOLKIT_AGENT", "Cortex Analyst · USE_CASES_SV", 640, 245, 380, 0.7),
            ("c", "COMPLIANCE_AGENT", "own instructions · budget · RBAC", 340, 450, 380, 1.6),
            ("p", "PIPELINE_AGENT", "own instructions · budget · RBAC", 940, 450, 380, 1.8),
        ],
        "edges": [("t", "c", 1.4, "agent_toolset"), ("t", "p", 1.6, "agent_toolset")],
        "pulses": [("t", "c", 2.7, 0.9, False), ("t", "p", 2.9, 0.9, False)],
        "highlights": [("c", 3.6), ("p", 3.8)],
        "pills": [("Tools are inherited · prompt, model and RBAC stay separate", 4.6, 600)],
    },
    "spawn": {
        "eyebrow": "Pattern 2 · Spawn",
        "title": "A supervisor <b>delegates</b>",
        "duration": 10, "nodeH": 100,
        "nodes": [
            ("s", "SUPERVISOR_AGENT", "generic tools → sub-agents", 640, 245, 380, 0.7),
            ("c", "COMPLIANCE_AGENT", "DATA_AGENT_RUN(...)", 340, 450, 380, 1.9),
            ("p", "PIPELINE_AGENT", "DATA_AGENT_RUN(...)", 940, 450, 380, 2.1),
        ],
        "edges": [("s", "c", 1.5, "ASK_COMPLIANCE_AGENT"), ("s", "p", 1.7, "ASK_PIPELINE_AGENT")],
        "pulses": [("s", "c", 1.5, 0.8, False), ("s", "p", 1.7, 0.8, False),
                   ("s", "c", 3.6, 0.8, True), ("s", "p", 3.8, 0.8, True)],
        "highlights": [("c", 2.7), ("p", 2.9), ("s", 4.7)],
        "pills": [("Supervisor merges both results into one answer", 5.0, 600)],
    },
    "parallel": {
        "eyebrow": "Pattern 3 · Parallel",
        "title": "Fan out, then <b>fan in</b>",
        "duration": 11, "nodeH": 100,
        "nodes": [
            ("e", "PARTNER_EMAILS", "stream", 150, 390, 230, 0.6),
            ("r", "R_ROUTER", "AI_CLASSIFY", 420, 390, 230, 1.0),
            ("s1", "S_REGISTRATION", "AI_COMPLETE", 720, 270, 250, 1.6),
            ("s2", "S_ESCALATION", "AI_COMPLETE", 720, 510, 250, 1.7),
            ("a", "A_REDUCE", "AI_AGG", 1080, 390, 230, 2.3),
        ],
        "edges": [("e", "r", 0.9, ""), ("r", "s1", 1.4, ""), ("r", "s2", 1.5, ""),
                  ("s1", "a", 2.1, ""), ("s2", "a", 2.2, "")],
        "pulses": [("e", "r", 3.0, 0.6, False), ("r", "s1", 3.6, 0.7, False), ("r", "s2", 3.6, 0.7, False),
                   ("s1", "a", 4.6, 0.7, False), ("s2", "a", 4.6, 0.7, False)],
        "highlights": [("r", 3.5), ("s1", 4.3), ("s2", 4.3), ("a", 5.3)],
        "pills": [("Sibling tasks run at once · the reducer waits for both (AFTER)", 5.6, 640)],
    },
}


def edge_path(a, b, h):
    """Cubic path from node a to node b, leaving the side that faces b."""
    (ax, ay, aw), (bx, by, bw) = a, b
    if abs(bx - ax) > abs(by - ay):
        sx, sy, ex, ey = ax + aw / 2, ay, bx - bw / 2, by
        mx = (sx + ex) / 2
        return f"M{sx},{sy} C{mx},{sy} {mx},{ey} {ex},{ey}", ((sx + ex) / 2, (sy + ey) / 2)
    sx, sy, ex, ey = ax, ay + h / 2, bx, by - h / 2
    my = (sy + ey) / 2
    return f"M{sx},{sy} C{sx},{my} {ex},{my} {ex},{ey}", ((sx + ex) / 2, my)
