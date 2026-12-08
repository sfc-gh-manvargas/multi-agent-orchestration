# Multi-agent orchestration in Snowflake

Two self-contained explainer pages, rendered with GitHub Pages:

**Docs site: https://sfc-gh-manvargas.github.io/multi-agent-orchestration/**

| Page | What it covers |
| --- | --- |
| [Multi-agents story](https://sfc-gh-manvargas.github.io/multi-agent-orchestration/output/multi-agents-story.html) | One-page explainer: orchestrator, sub-agents, sequential vs parallel, on CoCo, Cortex Agents and AI Functions |
| [Harness surfaces story](https://sfc-gh-manvargas.github.io/multi-agent-orchestration/output/harness-surfaces-story.html) | Capability matrix for the five surfaces an agent can run on |

## Rebuild

```bash
cd output
uv run python story_build.py              # -> multi-agents-story.html
uv run python harness_surfaces_build.py   # -> harness-surfaces-story.html
```

## Layout

- `index.html`: landing page linking both stories
- `output/`: page templates, build scripts and the generated HTML
- `output/story_assets/`: fonts, Snowflake mark and scene specs
- `examples/`: illustrative SQL, prompts and scripts shown in the code panels (not executed)
