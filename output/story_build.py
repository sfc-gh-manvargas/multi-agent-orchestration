"""Build multi-agents-story.html: one self-contained page that plays the demo scenes live.

Each pattern chapter has a toggle (CoCo / Cortex Agents / AI Functions). Every option has its own
scene spec, explanation and the full example files from ../examples, read at build time.
Scene spec format is the same as the clip renderer (story_assets/clip_specs.py):
  nodes (id, name, sub, x, y, w, at) · edges (from, to, at, label) · pulses (from, to, at, dur, rev)
  highlights (id, at) · pills (text, at, y). Edges must point right, or down with |dx| <= |dy|.
Fonts and the Snowflake mark are inlined, so the page needs no network (report sandbox safe).
Run: uv run python story_build.py
"""
import base64
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ASSETS = HERE / "story_assets"
EXAMPLES = HERE.parent / "examples"
sys.path.insert(0, str(ASSETS))
import clip_specs as cs  # noqa: E402

OUT = HERE / "multi-agents-story.html"

# ---- Scene specs added for the toggle options (the clip specs cover overview + one option each) ----
SCENES = {
    "ma-coco": {
        "eyebrow": "Pattern 1 · Multi-agent · CoCo", "title": "One prompt, <b>any surface</b>",
        "duration": 9.5, "nodeH": 100,
        "nodes": [
            ("p", "patient_fanout.md", "lead prompt + .cortex/agents/", 640, 225, 440, 0.7),
            ("i", "Interactive", "Desktop · CLI · Snowsight", 340, 525, 280, 1.6),
            ("x", "cortex exec", "headless · cron / CI", 640, 525, 280, 1.8),
            ("a", "cortex automation", "AGENT TASK · sandbox", 940, 525, 280, 2.0),
        ],
        "edges": [("p", "i", 1.3, "paste"), ("p", "x", 1.5, "--file"), ("p", "a", 1.7, "--prompt-file")],
        "pulses": [("p", "i", 3.0, 0.8, False), ("p", "x", 3.0, 0.8, False), ("p", "a", 3.0, 0.8, False)],
        "highlights": [("i", 3.8), ("x", 3.8), ("a", 3.8)],
        "pills": [("Same prompt and subagents · you choose who starts the run", 4.6, 625)],
    },
    "ma-ca": {
        "eyebrow": "Pattern 1 · Multi-agent · Cortex Agents", "title": "Peer <b>agent objects</b>",
        "duration": 10.5, "nodeH": 90,
        "nodes": [
            ("u", "Caller", "user or app · picks the agent", 170, 390, 260, 0.6),
            ("c", "SUMMARY_AGENT", "own instructions · budget · USAGE", 600, 260, 340, 1.0),
            ("p", "CODING_AGENT", "own instructions · budget · USAGE", 600, 520, 340, 1.1),
            ("t", "TOOLKIT_AGENT", "Analyst tool · inherited", 1060, 390, 280, 1.7),
        ],
        "edges": [("u", "c", 0.9, "summary Q"), ("u", "p", 1.0, "coding Q"),
                  ("c", "t", 1.5, "agent_toolset"), ("p", "t", 1.6, "agent_toolset")],
        # Each specialist's own orchestration model calls the inherited tool.
        "pulses": [("u", "c", 3.0, 0.7, False), ("c", "t", 3.7, 0.6, False), ("c", "t", 4.3, 0.6, True),
                   ("u", "p", 4.8, 0.7, False), ("p", "t", 5.5, 0.6, False), ("p", "t", 6.1, 0.6, True)],
        "highlights": [("c", 3.7), ("t", 4.3), ("p", 5.5)],
        "pills": [("Agents share tools, not conversations · the caller picks the agent", 6.6, 625)],
    },
    "ma-cw": {
        "eyebrow": "Pattern 1 · Multi-agent · CoWork", "title": "The user <b>picks</b> the agent",
        "duration": 10.5, "nodeH": 90,
        "nodes": [
            ("u", "Clinician", "ai.snowflake.com", 150, 390, 220, 0.6),
            ("m", "CoWork agent menu", "curated by the CoWork object", 470, 390, 300, 1.0),
            ("c", "SUMMARY_AGENT", "① summarize P001?", 900, 260, 320, 1.5),
            ("p", "CODING_AGENT", "② same thread: medications?", 900, 520, 320, 1.6),
        ],
        "edges": [("u", "m", 0.9, ""), ("m", "c", 1.3, "pick"), ("m", "p", 1.4, "switch")],
        # First question goes to the summary agent; the user then switches agent and context carries over.
        "pulses": [("u", "m", 2.8, 0.5, False), ("m", "c", 3.3, 0.7, False), ("m", "c", 4.2, 0.7, True),
                   ("u", "m", 5.0, 0.5, False), ("m", "p", 5.5, 0.7, False), ("m", "p", 6.4, 0.7, True)],
        "highlights": [("c", 4.0), ("p", 6.2)],
        "pills": [("The user is the router · switching agents keeps the thread's context", 7.0, 625)],
    },
    "sp-cw": {
        "eyebrow": "Pattern 2 · Spawn · CoWork", "title": "One agent in the menu, <b>two behind it</b>",
        "duration": 10, "nodeH": 80,
        "nodes": [
            ("u", "Clinician", "CoWork chat + user skill", 640, 240, 440, 0.7),
            ("s", "CLINICAL_MASTER_AGENT", "master agent · the only one users see", 640, 385, 380, 1.3),
            ("c", "SUMMARY_AGENT", "hidden · USAGE only", 465, 570, 310, 1.9),
            ("p", "CODING_AGENT", "hidden · USAGE only", 815, 570, 310, 2.1),
        ],
        "edges": [("u", "s", 1.1, "ask"), ("s", "c", 1.6, ""), ("s", "p", 1.8, "")],
        "pulses": [("u", "s", 2.8, 0.6, False), ("s", "c", 3.4, 0.7, False), ("s", "p", 3.4, 0.7, False),
                   ("s", "c", 4.6, 0.7, True), ("s", "p", 4.6, 0.7, True), ("u", "s", 5.4, 0.6, True)],
        "highlights": [("c", 4.1), ("p", 4.1), ("u", 6.0)],
        "pills": [("The master agent spawns sub-agents · queries run with the user's own role", 6.2, 650)],
    },
    "sp-router": {
        "eyebrow": "Pattern 2 · Spawn · Cortex Agents (PuPr)", "title": "A <b>router</b> picks the sub-agent",
        "duration": 10, "nodeH": 80,
        "nodes": [
            ("u", "Caller", "CoWork · REST · MCP · one entry point", 640, 240, 440, 0.7),
            ("s", "CLINICAL_PROFILE", "agent_router tool · subagents list", 640, 385, 380, 1.3),
            ("c", "SUMMARY_AGENT", "USAGE granted · runs as a real agent", 465, 570, 330, 1.9),
            ("p", "CODING_AGENT", "no USAGE · skipped (399569)", 815, 570, 330, 2.1),
        ],
        "edges": [("u", "s", 1.1, "ask"), ("s", "c", 1.6, "route"), ("s", "p", 1.8, "")],
        "pulses": [("u", "s", 2.8, 0.6, False), ("s", "c", 3.4, 0.7, False),
                   ("s", "c", 4.4, 0.7, True), ("u", "s", 5.2, 0.6, True)],
        "highlights": [("c", 4.1), ("u", 5.8)],
        "pills": [("Built-in routing · grants, not prompts, decide which sub-agent a user reaches", 6.0, 650)],
    },
    "pa-as": {
        "eyebrow": "Pattern 3 · Parallel · Analytical search (PuPr)", "title": "The agent <b>runs the AI functions</b>",
        "duration": 12, "nodeH": 84,
        "nodes": [
            ("q", "Question", "corpus-wide count", 140, 390, 210, 0.6),
            ("a", "Cortex Agent", "plan · auto-route", 385, 390, 220, 1.0),
            ("s", "SEARCH_PREVIEW", "prune · adaptive", 635, 390, 230, 1.4),
            ("f", "AI_FILTER", "+ AI_EXTRACT", 885, 390, 220, 1.8),
            ("r", "AI_AGG + SQL", "group · trend", 1125, 390, 210, 2.2),
        ],
        "edges": [("q", "a", 0.9, ""), ("a", "s", 1.2, ""), ("s", "f", 1.6, ""), ("f", "r", 2.0, "")],
        "pulses": [("q", "a", 2.8, 0.5, False), ("a", "s", 3.4, 0.5, False), ("s", "f", 4.0, 0.5, False),
                   ("f", "r", 4.6, 0.5, False)],
        "highlights": [("s", 3.9), ("f", 4.5), ("r", 5.1)],
        "pills": [("One flag · the agent builds the AI-function pipeline", 5.8, 560)],
    },
    "pa-cw": {
        "eyebrow": "Pattern 3 · Parallel · CoWork", "title": "Deep Research <b>fans out</b> for you",
        "duration": 12, "nodeH": 84,
        "nodes": [
            ("q", "Question", "3 patients · daily", 140, 390, 220, 0.6),
            ("d", "Deep Research", "+ menu · plans sub-tasks", 400, 390, 230, 1.0),
            ("h", "Summary", "sub-investigation", 680, 250, 220, 1.5),
            ("l", "Coding", "sub-investigation", 680, 390, 220, 1.6),
            ("x", "Actions", "sub-investigation", 680, 530, 220, 1.7),
            ("r", "Cited report", "one thread", 940, 390, 200, 2.2),
            ("a", "Automation", "daily 7am", 1160, 390, 180, 2.7),
        ],
        "edges": [("q", "d", 0.9, ""), ("d", "h", 1.3, ""), ("d", "l", 1.4, ""), ("d", "x", 1.5, ""),
                  ("h", "r", 2.0, ""), ("l", "r", 2.1, ""), ("x", "r", 2.2, ""), ("r", "a", 2.6, "")],
        "pulses": [("q", "d", 3.0, 0.5, False), ("d", "h", 3.6, 0.7, False), ("d", "l", 3.6, 0.7, False),
                   ("d", "x", 3.6, 0.7, False), ("h", "r", 4.7, 0.7, False), ("l", "r", 5.0, 0.7, False),
                   ("x", "r", 4.8, 0.7, False), ("r", "a", 6.0, 0.6, False)],
        "highlights": [("h", 4.3), ("l", 4.3), ("x", 4.3), ("r", 5.8), ("a", 6.7)],
        "pills": [("No code · Deep Research runs them in parallel, Automations repeat it", 7.0, 625)],
    },
    "ma-aif": {
        "eyebrow": "Pattern 1 · Multi-agent · AI Functions", "title": "Specialists as <b>columns</b>",
        "duration": 9.5, "nodeH": 100,
        "nodes": [
            ("src", "CLINICAL_NOTES", "table", 180, 400, 260, 0.6),
            ("r", "risk_label", "AI_CLASSIFY · router", 620, 290, 300, 1.2),
            ("s", "summary", "AI_COMPLETE · agent", 620, 510, 300, 1.4),
            ("dt", "NOTES_ENRICHED", "DYNAMIC TABLE", 1060, 400, 280, 2.0),
        ],
        "edges": [("src", "r", 0.9, ""), ("src", "s", 1.0, ""), ("r", "dt", 1.7, ""), ("s", "dt", 1.8, "")],
        "pulses": [("src", "r", 3.0, 0.7, False), ("src", "s", 3.0, 0.7, False),
                   ("r", "dt", 3.9, 0.7, False), ("s", "dt", 3.9, 0.7, False)],
        "highlights": [("r", 3.6), ("s", 3.6), ("dt", 4.6)],
        "pills": [("TARGET_LAG = '1 day' · Snowflake refreshes it, no scheduler", 5.0, 625)],
    },
    "sp-coco": {
        "eyebrow": "Pattern 2 · Spawn · CoCo", "title": "The lead agent <b>spawns</b>",
        "duration": 10, "nodeH": 100,
        "nodes": [
            ("l", "Lead agent", "patient_fanout.md", 640, 245, 380, 0.7),
            ("c", "note-summary", "SQL → *_summary.json", 340, 450, 380, 1.9),
            ("g", "note-coding", "SQL → *_coding.json", 940, 450, 380, 2.1),
        ],
        "edges": [("l", "c", 1.5, "Task tool"), ("l", "g", 1.7, "Task tool")],
        "pulses": [("l", "c", 1.5, 0.8, False), ("l", "g", 1.7, 0.8, False),
                   ("l", "c", 3.6, 0.8, True), ("l", "g", 3.8, 0.8, True)],
        "highlights": [("c", 2.7), ("g", 2.9), ("l", 4.7)],
        "pills": [("Each subagent gets one patient · returns 3 lines + a file path", 5.0, 600)],
    },
    "pa-coco": {
        "eyebrow": "Pattern 3 · Parallel · CoCo", "title": "Many subagents, <b>one turn</b>",
        "duration": 10.5, "nodeH": 90,
        "nodes": [
            ("l", "Lead agent", "one turn · N Task calls", 170, 390, 260, 0.6),
            ("k", "note-summary", "P001", 620, 240, 300, 1.2),
            ("i", "note-summary", "P002", 620, 390, 300, 1.3),
            ("x", "note-summary", "P003", 620, 540, 300, 1.4),
            ("b", "Brief", "fan-in · brief_&lt;date&gt;.md", 1080, 390, 260, 2.0),
        ],
        "edges": [("l", "k", 0.9, ""), ("l", "i", 1.0, ""), ("l", "x", 1.1, ""),
                  ("k", "b", 1.7, ""), ("i", "b", 1.8, ""), ("x", "b", 1.9, "")],
        "pulses": [("l", "k", 3.0, 0.7, False), ("l", "i", 3.0, 0.7, False), ("l", "x", 3.0, 0.7, False),
                   ("k", "b", 4.2, 0.7, False), ("i", "b", 4.2, 0.7, False), ("x", "b", 4.2, 0.7, False)],
        "highlights": [("k", 3.8), ("i", 3.8), ("x", 3.8), ("b", 5.0)],
        "pills": [("Task calls in one turn run at once · or asyncio.gather in the SDK", 5.4, 625)],
    },
    "pa-ca": {
        "eyebrow": "Pattern 3 · Parallel · Cortex Agents", "title": "A task graph of <b>agents</b>",
        "duration": 12, "nodeH": 90,
        "nodes": [
            ("root", "T_ROOT", "CRON · run id", 150, 390, 220, 0.6),
            ("c", "T_SUMMARY", "DATA_AGENT_RUN", 450, 260, 250, 1.1),
            ("p", "T_CODING", "DATA_AGENT_RUN", 450, 520, 250, 1.2),
            ("a", "T_AGGREGATE", "AFTER both · AI_AGG", 790, 390, 260, 1.8),
            
        ],
        "edges": [("root", "c", 0.9, ""), ("root", "p", 1.0, ""),
                  ("c", "a", 1.5, "AFTER"), ("p", "a", 1.6, "AFTER")],
        # Coding finishes later than summary: the aggregator waits for the slower branch.
        "pulses": [("root", "c", 2.8, 0.7, False), ("root", "p", 2.8, 0.7, False),
                   ("c", "a", 4.0, 0.7, False), ("p", "a", 4.8, 0.7, False)],
        "highlights": [("c", 3.5), ("p", 3.5), ("a", 5.5)],
        "pills": [("Fan-in waits for the slowest branch", 6.9, 640)],
    },
    "pa-aif": {
        "eyebrow": "Pattern 3 · Parallel · AI Functions", "title": "AI_CLASSIFY <b>fans out</b>",
        "duration": 12, "nodeH": 80,
        "nodes": [
            ("e", "NOTES_S", "STREAM", 135, 420, 240, 0.6),
            ("r", "R_ROUTER", "AI_CLASSIFY", 385, 420, 190, 1.0),
            ("s1", "S_DISCHARGE", "AI_COMPLETE", 730, 260, 240, 1.6),
            ("s2", "S_RADIOLOGY", "AI_COMPLETE", 730, 420, 240, 1.7),
            ("o", "ROUTED only", "other note types", 730, 580, 240, 1.8),
            ("c", "AGENT_OUT", "table", 975, 420, 170, 2.3),
            ("a", "A_REDUCE", "AI_AGG", 1180, 340, 170, 2.7),
        ],
        "edges": [("e", "r", 0.9, ""), ("r", "s1", 1.4, "discharge_summary"), ("r", "s2", 1.5, "radiology_report"),
                  ("r", "o", 1.6, "progress_note"), ("s2", "c", 2.1, ""),
                  ("s1", "a", 2.4, ""), ("c", "a", 2.5, "")],
        # Three notes enter; AI_CLASSIFY sends each one down exactly one labeled branch.
        "pulses": [("e", "r", 2.8, 0.5, False), ("e", "r", 3.1, 0.5, False), ("e", "r", 3.4, 0.5, False),
                   ("r", "s1", 3.5, 0.7, False), ("r", "s2", 3.8, 0.7, False), ("r", "o", 4.1, 0.7, False),
                   ("s2", "c", 4.9, 0.5, False), ("s1", "a", 4.9, 0.9, False), ("c", "a", 5.7, 0.6, False)],
        "highlights": [("r", 3.3), ("s1", 4.2), ("s2", 4.5), ("o", 4.8), ("c", 5.4), ("a", 6.3)],
        "pills": [("One label per note · the label picks its sibling task", 6.6, 645)],
    },
    "sp-aif": {
        "eyebrow": "Pattern 2 · Spawn · AI Functions", "title": "A prompt <b>plans</b> the prompts",
        "duration": 11, "nodeH": 90,
        "nodes": [
            ("pl", "Planner", "AI_COMPLETE · JSON tasks", 170, 390, 260, 0.6),
            ("f", "FLATTEN", "one row per sub-task", 480, 390, 240, 1.0),
            ("a", "Child 1", "AI_COMPLETE", 800, 240, 240, 1.4),
            ("b", "Child 2", "AI_COMPLETE", 800, 390, 240, 1.5),
            ("c", "Child N", "AI_COMPLETE", 800, 540, 240, 1.6),
            ("r", "Review", "AI_AGG per patient", 1110, 390, 240, 2.1),
        ],
        "edges": [("pl", "f", 0.9, "N decided at runtime"), ("f", "a", 1.3, ""), ("f", "b", 1.4, ""), ("f", "c", 1.5, ""),
                  ("a", "r", 1.9, ""), ("b", "r", 2.0, ""), ("c", "r", 2.1, "")],
        "pulses": [("pl", "f", 3.0, 0.6, False), ("f", "a", 3.6, 0.6, False), ("f", "b", 3.6, 0.6, False),
                   ("f", "c", 3.6, 0.6, False), ("a", "r", 4.6, 0.6, False), ("b", "r", 4.6, 0.6, False),
                   ("c", "r", 4.6, 0.6, False)],
        "highlights": [("f", 3.4), ("a", 4.2), ("b", 4.2), ("c", 4.2), ("r", 5.3)],
        "pills": [("The model decides how many children · SQL runs them", 5.8, 625)],
    },
    "pa-agent": {
        "eyebrow": "Pattern 3 · Parallel · Cortex Agents", "title": "Two tools, <b>one turn</b>",
        "duration": 10.5, "nodeH": 90,
        "nodes": [
            ("u", "Caller", "Snowsight · REST · CoWork", 170, 390, 260, 0.6),
            ("s", "PATIENT_BRIEF_AGENT", "master agent · response = fan-in", 540, 390, 320, 1.0),
            ("c", "SUMMARY_AGENT", "sub-agent · summary_subagent", 980, 260, 320, 1.5),
            ("p", "CODING_AGENT", "sub-agent · coding_subagent", 980, 520, 320, 1.6),
        ],
        "edges": [("u", "s", 0.9, ""), ("s", "c", 1.3, ""), ("s", "p", 1.4, "")],
        "pulses": [("u", "s", 3.0, 0.6, False), ("s", "c", 3.6, 0.7, False), ("s", "p", 3.6, 0.7, False),
                   ("s", "c", 4.8, 0.7, True), ("s", "p", 4.8, 0.7, True), ("u", "s", 5.7, 0.6, True)],
        "highlights": [("c", 4.3), ("p", 4.3), ("s", 5.5)],
        "pills": [("Both calls in one turn · response instructions merge them", 6.2, 625)],
    },
}

# ---- Story ----
STORY = [
    {
        "id": "overview", "kicker": "Chapter 1 · The landscape", "heading": "Five ways to schedule agents in Snowflake",
        "intro": [
            "Snowflake has five ways to run multi-agent work on a schedule or trigger, with no one at the keyboard. "
            "They differ in where the agent runs, what triggers it and what it can reach. "
            "Interactive CoCo (Desktop, CLI, Snowsight) uses the same patterns with you in the loop; the CoCo options below show both.",
            "Pick by need: CoCo when the work touches bash, git or files; Cortex Agents when answers must be "
            "governed by semantic views and RBAC; AI Functions when the graph is fixed and the volume is high.",
        ],
        "rule": "Deterministic topology → task graph. Emergent, reasoning-driven topology → agent orchestrator.",
        "docs": [("CoCo automations (AGENT TASK)", "user-guide/cortex-code/cortex-code-automations"),
                 ("CoCo Desktop automations", "user-guide/cortex-code/cortex-code-desktop/automations"),
                 ("CoWork Automations", "user-guide/snowflake-cortex/snowflake-cowork/automations"),
                 ("Task graphs", "user-guide/tasks-graphs"),
                 ("DATA_AGENT_RUN", "sql-reference/functions/data_agent_run-snowflake-cortex")],
        "variants": [{"key": "all", "label": "", "spec": cs.CLIPS["multi-agent-overview"], "body": [], "files": []}],
    },
    {
        "id": "multi-agent", "kicker": "Chapter 2 · Multi-agent", "heading": "Several specialists, one outcome",
        "intro": ["Several agents, each with its own instructions, budget and permissions, work toward one result. "
                  "No agent creates another; they are peers that share tools or data."],
        "rule": "Tools are shared. Prompts, models and permissions are not.",
        "docs": [("CoCo CLI", "user-guide/cortex-code/cortex-code-cli"),
                 ("CoCo automations", "user-guide/cortex-code/cortex-code-automations"),
                 ("Cortex Agents", "user-guide/snowflake-cortex/cortex-agents"),
                 ("CREATE AGENT", "sql-reference/sql/create-agent"),
                 ("AI_CLASSIFY", "sql-reference/functions/ai_classify"),
                 ("AI_COMPLETE", "sql-reference/functions/ai_complete"),
                 ("Dynamic tables", "user-guide/dynamic-tables-about")],
        "variants": [
            {"key": "coco", "label": "CoCo", "spec": SCENES["ma-coco"],
             "body": ["Custom subagents live in .cortex/agents/. The same lead prompt runs interactively, headless with "
                      "cortex exec from cron or CI, or as a cortex automation in the Snowflake sandbox. Automations run as "
                      "your default role, cannot reach local MCPs, and fire at most hourly.",
                      "Each automation is stored as an AGENT TASK in USER$.PUBLIC. The second file shows the SQL that "
                      "cortex automation create --dry-run generates; create automations with the CLI, Snowsight or Desktop "
                      "rather than by hand."],
             "files": ["multi-agent/coco/setup.sh", "multi-agent/coco/agent_task.sql"]},
            {"key": "ca", "label": "Cortex Agents", "spec": SCENES["ma-ca"],
             "body": ["SUMMARY_AGENT and CODING_AGENT are peer Cortex Agents, each with its own instructions, budget "
                      "and grants. Both inherit the same Cortex Analyst tool from TOOLKIT_AGENT. A Cortex Agent is "
                      "principally a single-agent orchestration model: it plans, breaks the request into tool-specific "
                      "subtasks and picks which tools to run, in what order. The caller picks the agent. For a master agent "
                      "that routes to sub-agents, see Spawn → Cortex Agents. To give business users a chat UI, publish the agent to CoWork, where it runs with each user's role."],
             "notes": [
                 "<code>agent_toolset</code> copies TOOLKIT_AGENT's tools into each agent when that agent runs. TOOLKIT_AGENT itself is never chatted with; its instructions and model are ignored.",
                 "<code>instructions.orchestration</code> holds each agent's planning and tool-selection rules, and <code>response</code> fixes its output shape.",
                 "<code>budget</code> caps each agent's time and orchestration tokens independently.",
                 "<code>COMMIT</code> freezes an immutable version, so later edits don't change what callers get.",
                 "<code>GRANT USAGE ON AGENT</code> is per agent: a role sees only the agents it's granted. It also needs USAGE on TOOLKIT_AGENT, or the inherited tools are silently skipped.",
             ],
             "files": ["multi-agent/cortex-agents/01_specialist_agents.sql"]},
            {"key": "aif", "label": "SQL - AI Functions", "spec": SCENES["ma-aif"],
             "body": ["Each column of a dynamic table is a specialist: AI_CLASSIFY routes, AI_COMPLETE advises. "
                      "TARGET_LAG tells Snowflake how fresh to keep it, so there is no scheduler to manage."],
             "files": ["multi-agent/ai-functions/02_dynamic_table_enrichment.sql"]},
        ],
    },
    {
        "id": "spawn", "kicker": "Chapter 3 · Spawn", "heading": "An agent creates an agent",
        "intro": ["A parent agent hands a self-contained task to a child agent at runtime. The child runs in its own "
                  "context with its own prompt and permissions, and returns one result. The tradeoff: the child's "
                  "reasoning is not in the parent's trace, and latency adds up."],
        "rule": "Spawn describes how an agent gets created: by another agent, on demand.",
        "docs": [("Agent router", "user-guide/snowflake-cortex/cortex-agents-router"),
                 ("Cookbook: multi-agent orchestration", "developer-guide/cortex-ai-cookbook/multi-agent-orchestration"),
                 ("CoWork profiles", "user-guide/snowflake-cortex/snowflake-cowork/about-cowork-profiles"),
                 ("DATA_AGENT_RUN", "sql-reference/functions/data_agent_run-snowflake-cortex"),
                 ("FLATTEN", "sql-reference/functions/flatten")],
        "variants": [
            {"key": "coco", "label": "CoCo", "spec": SCENES["sp-coco"],
             "body": ["The lead agent calls the Task tool with a subagent name. Each subagent is a markdown file with "
                      "its own tools and instructions, and returns a short summary plus a file path. "
                      "Both subagents query CLINICAL_NOTES and write one JSON file each."],
             "files": ["spawn/coco/agents/note-summary.md", "spawn/coco/agents/note-coding.md"]},
            {"key": "ca", "label": "Cortex Agents", "spec": cs.CLIPS["spawn"],
             "body": ["A hierarchical agent system: CLINICAL_MASTER_AGENT is the master agent, and SUMMARY_AGENT and "
                      "CODING_AGENT are sub-agents it reaches through custom tools. The routing logic lives in the "
                      "master's orchestration instructions, and its response instructions merge the sub-agents' answers. "
                      "Sub-agents keep their own prompts and grants. To give business users a chat UI, publish only the master agent to CoWork, so users talk to one agent. Sub-agents run with the user's role only when the tool's procedure runs with caller's rights."],
             "notes": [
                 "No built-in tool type calls another agent directly, so each custom tool (<code>type: generic</code>) is backed by an <code>ASK_*</code> procedure that runs one sub-agent.",
                 "The CoWork guide wires each custom tool to a Python UDF that calls the agent REST API with a stored PAT, so sub-agents run as the token owner. This example uses a caller's-rights SQL procedure instead (not verified).",
                 "<code>EXECUTE AS CALLER</code> keeps the user's role, so the user needs USAGE on each sub-agent and sub-agents only see what the caller may see.",
                 "<code>budget</code> on the master agent bounds the whole tree. Sub-agent reasoning isn't in the master's trace, and latency adds up across sub-agents.",
                 "Snowflake describes this as the current approach; it may change as native multi-agent support arrives.",
             ],
             "files": ["spawn/cortex-agents/02_master_spawns_subagents.sql"]},
            {"key": "router", "label": "Cortex Agents (PuPr)", "spec": SCENES["sp-router"],
             "body": ["Public Preview. CLINICAL_PROFILE is a profile: an agent whose only tool is the built-in agent_router. "
                      "Its tool_resources list SUMMARY_AGENT and CODING_AGENT as subagents, and each runs as a real agent "
                      "with its own instructions, model, tools and budget. No ASK_* procedures or custom tools are needed. "
                      "Attach the profile to the CoWork object and users ask one agent; the profile routes each question."],
             "notes": [
                 "<code>type: agent_router</code> is the routing primitive. The router reads each sub-agent's <code>description</code> to choose, so say what it covers and what it doesn't.",
                 "<code>tool_resources.router.subagents</code> is keyed by the router tool's name. Every entry needs <code>name</code>, <code>display_name</code>, <code>description</code> and <code>source</code>; one incomplete entry drops the whole list.",
                 "<code>tool_not_accessible: accept</code> skips any sub-agent the caller lacks USAGE on, with warning 399569, and the instructions turn that into a refusal.",
                 "Sub-agents receive only the router's query, not the conversation, so the instructions rewrite follow-ups as self-contained questions.",
                 "A profile controls routing, not data access: queries run as the user who asked, so row access and masking policies still apply.",
                 "Evaluate routing with <code>tool_name: agent_router</code> and an expected <code>subagent_name</code> in <code>ground_truth_invocations</code>.",
             ],
             "files": ["spawn/cortex-agents/03_agent_router_profile.sql"]},
            {"key": "aif", "label": "SQL - AI Functions", "spec": SCENES["sp-aif"],
             "body": ["With AI Functions alone, a planner prompt returns a JSON list of sub-tasks, FLATTEN turns each into "
                      "a row, and each row runs its own AI_COMPLETE. The model decides how many children exist; SQL runs them."],
             "files": ["spawn/ai-functions/01_planner_spawns_prompts.sql"]},
        ],
    },
    {
        "id": "parallel", "kicker": "Chapter 4 · Parallel", "heading": "Fan out, then fan in",
        "intro": ["Independent work goes to several agents at the same time (fan-out), and one step waits for all of "
                  "them and merges the results (fan-in)."],
        "rule": "Parallel describes when agents run: at the same time, joined by a reducer.",
        "docs": [("Task graphs", "user-guide/tasks-graphs"),
                 ("Analytical search", "user-guide/snowflake-cortex/cortex-agents-analytical-search"),
                 ("Cortex Search with agents", "user-guide/snowflake-cortex/cortex-search/cortex-search-agents"),
                 ("Tasks", "user-guide/tasks-intro"),
                 ("AI_AGG", "sql-reference/functions/ai_agg"),
                 ("AI_CLASSIFY", "sql-reference/functions/ai_classify"),
                 ("DATA_AGENT_RUN", "sql-reference/functions/data_agent_run-snowflake-cortex")],
        "variants": [
            {"key": "coco", "label": "CoCo", "spec": SCENES["pa-coco"],
             "body": ["The lead prompt asks for every subagent in one turn, so they run together; it then reads their "
                      "JSON files and writes the brief. The Agent SDK version does the same with asyncio.gather."],
             "files": ["parallel/coco/prompts/patient_fanout.md", "parallel/coco/sdk_fanout.py"]},
            {"key": "ca", "label": "Cortex Agents", "spec": SCENES["pa-agent"],
             "body": ["PATIENT_BRIEF_AGENT is a master agent whose orchestration instructions call both sub-agent tools for "
                      "every patient before reading any result; its response instructions are the fan-in. To give business users a chat UI, publish the master agent to CoWork. In CoWork, Deep Research does a similar fan-out for you."],
             "notes": [
                 "<code>orchestration</code> instructions ask for all tool calls up front. Whether they execute concurrently isn't documented.",
                 "<code>response</code> is the reducer: one section per patient, citing which sub-agent produced each fact.",
                 "Fan-out across sub-agents extends the CoWork guide's routing pattern, where the master calls one sub-agent per question. For documented parallel runs on a schedule, use the task graph on the SQL - AI Functions tab.",
             ],
             "files": ["parallel/cortex-agents/04_master_fanout_agent.sql"]},
            {"key": "as", "label": "Analytical search (PuPr)", "spec": SCENES["pa-as"],
             "body": ["Public Preview. AI Functions become agentic through Cortex Agents: with analytical_search enabled, "
                      "the agent writes and runs the AI-function pipeline itself instead of you fixing the topology in SQL. "
                      "It prunes the corpus with Cortex Search, materializes the results, then applies AI_FILTER, "
                      "AI_EXTRACT, AI_AGG and SQL to answer counts, aggregates and trends over every matching document, "
                      "not a sample of 10. The same setting works from SQL, the REST API and CoWork."],
             "notes": [
                 "<code>orchestration.capabilities.analytical_search: true</code> turns it on. It is off by default, and it is a field in the specification, not a standalone ALTER AGENT property.",
                 "Auto-routing classifies intent at runtime: single-passage questions stay on standard retrieval, and corpus-wide analytical questions run the analytical search loop.",
                 "Layer 1 prunes with <code>SEARCH_PREVIEW</code> and adaptive depth, which extends while results stay relevant and stops when quality drops. Layer 2 runs <code>AI_FILTER</code>, <code>AI_EXTRACT</code>, <code>AI_AGG</code> and SQL on a warehouse.",
                 "No SQL tool is added: the implicit SQL appears as <code>system_execute_sql</code> in Run API responses. Before analyzing, the agent presents an execution plan for review.",
                 "Docs recommend a multi-index service with <code>max_results</code> 1,000, and rich <code>columns_and_descriptions</code> with sample values, the biggest lever on quality.",
                 "Cost: warehouse compute for the SQL plus the AI functions it calls, only when the loop runs. Use the SQL - AI Functions tab when the topology is fixed and volume is high.",
             ],
             "files": ["parallel/cortex-agents/05_analytical_search_agent.sql"]},
            {"key": "aif", "label": "SQL - AI Functions", "spec": SCENES["pa-aif"],
             "body": ["The topology is fixed in SQL. AI_CLASSIFY gives each clinical note one label, and each specialist task "
                      "selects only its label, so the specialists run as parallel siblings. The second file runs two "
                      "agents as sibling tasks and joins them with AI_AGG."],
             "notes": [
                 "<code>R_ROUTER</code> is the root. <code>WHEN SYSTEM$STREAM_HAS_DATA</code> skips the run, at no warehouse cost, when no new notes arrived.",
                 "<code>AI_CLASSIFY(note_text, [labels]):labels[0]</code> picks one label per note and stores it in <code>ROUTED.route</code>. That column is the fan-out.",
                 "<code>S_REGISTRATION</code> and <code>S_ESCALATION</code> are both <code>AFTER R_ROUTER</code>, so they run at the same time, each filtering <code>WHERE route = '&lt;its label&gt;'</code>.",
                 "<code>A_REDUCE</code> waits for both branches and runs <code>AI_AGG</code> per patient. <code>D_DECIDE</code> then calls <code>AI_COMPLETE</code> with <code>snowflake-decision</code> (Private Preview) to pick review or routine, with probabilities you can route on.",
                 "In the task-graph file, <code>AFTER T_SUMMARY, T_CODING</code> is the fan-in barrier.",
             ],
             "files": ["parallel/ai-functions/01_router_specialists_reducer.sql", "parallel/cortex-agents/03_parallel_task_graph.sql"]},
        ],
    },
]


def scene_data(c):
    """Turn one scene spec into the stage markup + timing the in-page engine needs."""
    h = c["nodeH"]
    pos = {n[0]: (n[3], n[4], n[5]) for n in c["nodes"]}
    beats, markup, svg = {}, [], []
    for nid, name, sub, x, y, w, at in c["nodes"]:
        beats[f"node_{nid}"] = at
        markup.append(f'<div data-k="n_{nid}" class="abs panel node" style="left:{x - w / 2}px; top:{y - h / 2}px; '
                      f'width:{w}px; height:{h}px;"><div class="nm">{name}</div><div class="sb">{sub}</div></div>')
    for i, (f, t, at, lbl) in enumerate(c["edges"]):
        d, (lx, ly) = cs.edge_path(pos[f], pos[t], h)
        beats[f"edge_{i}"] = at
        svg.append(f'<path data-k="e_{i}" d="{d}" class="edge"/>')
        if lbl:
            markup.append(f'<div data-k="el_{i}" class="abs" style="left:{lx}px; top:{ly - 17}px; width:0;">'
                          f'<span class="chip ctr">{lbl}</span></div>')
    pulses = []
    for i, (f, t, at, dur, rev) in enumerate(c["pulses"]):
        ei = next(k for k, e in enumerate(c["edges"]) if e[0] == f and e[1] == t)
        beats[f"pulse_{i}"] = at
        svg.append(f'<circle data-k="p_{i}" r="9" class="dot"/>')
        pulses.append({"i": i, "edge": ei, "dur": dur, "rev": rev})
    for nid, at in c["highlights"]:
        beats[f"hl_{nid}"] = at
    for i, (txt, at, y) in enumerate(c["pills"]):
        beats[f"pill_{i}"] = at
        markup.append(f'<div data-k="pl_{i}" class="abs pill payoff" style="left:0; width:1280px; top:{y}px; '
                      f'justify-content:center;"><span>{txt}</span></div>')
    stage = (f'<svg data-k="mark" class="abs" style="left:60px; top:50px; width:44px; height:44px;" '
             f'viewBox="0 0 361.14 361.14">{cs.MARK}</svg>'
             f'<div data-k="eyebrow" class="abs eyebrow" style="left:118px; top:58px;">{c["eyebrow"]}</div>'
             f'<div data-k="title" class="abs display" style="left:60px; top:104px; font-size:58px;">{c["title"]}</div>'
             f'<svg class="abs wires" width="1280" height="720" style="left:0; top:0;">{"".join(svg)}</svg>'
             + "".join(markup))
    timing = {"duration": c["duration"], "beats": beats, "pulses": pulses, "nodes": [n[0] for n in c["nodes"]],
              "edges": len(c["edges"]), "labeled": [i for i, e in enumerate(c["edges"]) if e[3]],
              "hls": [n for n, _ in c["highlights"]], "pills": len(c["pills"])}
    return stage, timing


def font_face(family, weight, file):
    b64 = base64.b64encode((ASSETS / file).read_bytes()).decode()
    return f"@font-face {{ font-family: '{family}'; font-weight: {weight}; src: url(data:font/woff2;base64,{b64}) format('woff2'); }}"


def code_html(files):
    blocks = []
    for i, f in enumerate(files):
        text = (EXAMPLES / f).read_text()
        blocks.append(f'<details class="code"{" open" if i == 0 else ""}>'
                      f'<summary><code>examples/{f}</code></summary>'
                      f'<pre>{html.escape(text)}</pre></details>')
    return "".join(blocks)


def toggle_html(ch, current, cls="toggle"):
    return (f'<div class="{cls}" role="group" aria-label="Implementation">' + "".join(
        f'<button type="button" data-ch="{ch["id"]}" data-v="{v["key"]}" aria-pressed="{"true" if v["key"] == current else "false"}">'
        f'{v["label"]}</button>' for v in ch["variants"]) + "</div>")


def chapter_html(ch, timings):
    multi = len(ch["variants"]) > 1
    toggle = toggle_html(ch, ch["variants"][0]["key"]) if multi else ""
    panes = []
    for i, v in enumerate(ch["variants"]):
        sid = f'{ch["id"]}-{v["key"]}'
        stage, timings[sid] = scene_data(v["spec"])
        notes = ""
        if v.get("notes"):
            notes = '<h3>Line by line</h3><ol class="notes">' + "".join(f"<li>{n}</li>" for n in v["notes"]) + "</ol>"
        # Second toggle at the code, so switching doesn't need a scroll back to the scene.
        code_head = ""
        if multi and v["files"]:
            code_head = (f'<div class="code-head"><h3>See the code</h3>'
                         f'{toggle_html(ch, v["key"], "toggle code-toggle")}</div>')
        panes.append(
            f'<div class="variant" data-ch="{ch["id"]}" data-v="{v["key"]}"{" hidden" if i else ""}>'
            f'<div class="frame" data-scene="{sid}"><div class="stage">{stage}</div>'
            f'<button class="replay" type="button" data-replay="{sid}">Replay</button></div>'
            + "".join(f"<p>{html.escape(p)}</p>" for p in v["body"]) + notes + code_head + code_html(v["files"]) + "</div>")
    intro = "".join(f"<p>{html.escape(p)}</p>" for p in ch["intro"])
    docs = ""
    if ch.get("docs"):
        docs = ('<p class="docs">Snowflake docs: ' + " · ".join(
            f'<a href="https://docs.snowflake.com/en/{path}">{html.escape(label)}</a>' for label, path in ch["docs"]) + "</p>")
    return (f'<section id="{ch["id"]}" class="chapter"><div class="kicker">{ch["kicker"]}</div>'
            f'<h2>{html.escape(ch["heading"])}</h2>{intro}{toggle}{"".join(panes)}'
            f'<p class="rule">{html.escape(ch["rule"])}</p>{docs}</section>')


def main():
    timings = {}
    sections = "".join(chapter_html(ch, timings) for ch in STORY)
    meta = {
        "generated": "2026-10-26",
        "intent": "Narrative explainer of multi-agent, spawn and parallel patterns in Snowflake, with live animations "
                  "and a per-pattern toggle between CoCo, Cortex Agents and AI Functions implementations",
        "dataSources": [],
        "sections": [{"id": ch["id"], "title": ch["heading"],
                      "dataSources": [{"type": "file", "path": f"examples/{f}"} for v in ch["variants"] for f in v["files"]],
                      "producerNotes": "Scene specs live in SCENES (story_build.py) and story_assets/clip_specs.py; "
                                       "code panels are read from examples/ at build time. Rebuild with story_build.py."}
                     for ch in STORY],
    }
    page = (HERE / "story_template.html").read_text()
    page = (page.replace("%%FONTS%%", "\n".join([font_face("Texta", 900, "Texta-Black.woff2"),
                                                  font_face("Lato", 400, "Lato-Regular.woff2")]))
            .replace("%%META%%", json.dumps(meta, indent=2))
            .replace("%%SECTIONS%%", sections)
            .replace("%%TIMINGS%%", json.dumps(timings))
            .replace("%%MARK%%", cs.MARK))
    OUT.write_text(page)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(timings)} scenes)")


if __name__ == "__main__":
    main()
