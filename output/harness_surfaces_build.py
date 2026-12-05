"""Build harness-surfaces-story.html: the surface capability matrix, split out of multi-agents-story.html.

Shares fonts and the Snowflake mark with story_build.py (story_assets/).
Run: uv run python harness_surfaces_build.py
"""
import json
from pathlib import Path

from story_build import ASSETS, font_face, cs  # noqa: F401  (story_build puts story_assets on sys.path)

HERE = Path(__file__).parent
OUT = HERE / "harness-surfaces-story.html"


def main():
    meta = {
        "generated": "2026-12-04",
        "intent": "Capability matrix of the five surfaces an agent can run on (CoCo Desktop, Snowsight, CLI, Cortex Agents, CoWork)",
        "dataSources": [],
        "sections": [{"id": "matrix", "title": "Surfaces at a glance", "dataSources": [],
                      "producerNotes": "Static capability matrix hand-written in harness_surfaces_template.html. "
                                       "Review against current Snowflake docs before republishing; preview features move fast."}],
    }
    page = (HERE / "harness_surfaces_template.html").read_text()
    page = (page.replace("%%FONTS%%", "\n".join([font_face("Texta", 900, "Texta-Black.woff2"),
                                                  font_face("Lato", 400, "Lato-Regular.woff2")]))
            .replace("%%META%%", json.dumps(meta, indent=2))
            .replace("%%MARK%%", cs.MARK))
    OUT.write_text(page)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
