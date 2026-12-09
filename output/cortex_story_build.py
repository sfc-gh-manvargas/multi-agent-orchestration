"""Build cortex-multi-agent-story.html from cortex-story-template.html.

Three pages: intro to multi-agents, Cortex Agents + CoWork, multi-agents in CoCo.
Reuses the scene specs, scene renderer, fonts and Snowflake mark from story_build.py.
Run: uv run python cortex_story_build.py
"""
import json

import story_build as sb

OUT = sb.HERE / "cortex-multi-agent-story.html"
SCENES = ("coco", "master", "router")


def main():
    meta = {
        "schemaVersion": 1,
        "generated": "2026-12-09",
        "intent": "Three-page explainer of multi-agents in Snowflake: the idea, Cortex Agents with CoWork, and CoCo.",
        "producerNotes": "Hand-written in cortex-story-template.html; scene specs are reused from story_build.py. "
                         "Code snippets are abbreviated and illustrative, not executed. Pages are CSS-only radio tabs.",
        "sections": [
            {"id": "fan-out-and-fan-in", "title": "Page 1 · The one picture"},
            {"id": "orchestration-choices", "title": "Page 1 · Some design criteria"},
            {"id": "architecture-choice", "title": "Page 1 · Choose the pattern"},
            {"id": "where-it-runs", "title": "Page 1 · Where multi-agents run"},
            {"id": "orchestration-glossary", "title": "Page 1 · Words you will hear"},
            {"id": "page2-persona", "title": "Page 2 · Persona: Data Analyst"},
            {"id": "platform-comparison", "title": "Page 2 · How the orchestrator reaches its sub-agents"},
            {"id": "spawn-parallel", "title": "Page 2 · Spawning, sub-agents and parallel runs", "dataSources": [
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-toolsets"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-mcp"},
            ]},
            {"id": "runtime", "title": "Page 2 · What happens at runtime?"},
            {"id": "cowork-multi-agents", "title": "Page 2 · CoWork and multi-agents", "dataSources": [
                {"type": "url", "url": "https://www.snowflake.com/en/blog/engineering/arcticswarm-hybrid-deep-research/"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork#deep-research"},
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-router"},
            ]},
            {"id": "scheduled-orchestration", "title": "Page 2 · Run it with nobody at the keyboard"},
            {"id": "references", "title": "Page 2 · Snowflake references"},
            {"id": "coco-spawn", "title": "Page 3 · Spawn sub-agents with CoCo built-in tools"},
            {"id": "coco-parallel", "title": "Page 3 · Running them in parallel"},
            {"id": "coco-vs-cortex-agents", "title": "Page 3 · CoCo or Cortex Agents?"},
            {"id": "coco-scheduling", "title": "Page 3 · Run it with nobody at the keyboard", "dataSources": [
                {"type": "url", "url": "https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-automations"},
            ]},
        ],
    }
    page = (sb.HERE / "cortex-story-template.html").read_text()
    for name in SCENES:
        page = page.replace(f"%%SCENE_{name}%%", sb.scene_svg(name, sb.SCENES[name]))
    page = (page.replace("%%FONTS%%", "\n".join([sb.font_face("Texta", 900, "Texta-Black.woff2"),
                                                  sb.font_face("Lato", 400, "Lato-Regular.woff2")]))
            .replace("%%META%%", json.dumps(meta, indent=2))
            .replace("%%MARK%%", sb.cs.MARK))
    OUT.write_text(page)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(SCENES)} scenes)")


if __name__ == "__main__":
    main()
