#!/usr/bin/env bash
# Illustrative: several ways to run the same multi-agent prompt over clinical notes.
set -euo pipefail
cd "$(dirname "$0")"
PROMPT=../../parallel/coco/prompts/patient_fanout.md

# 0) Install the custom subagents
mkdir -p .cortex/agents && cp ../../spawn/coco/agents/*.md .cortex/agents/

# A) Interactive: open CoCo and paste $PROMPT

# B) Headless (cron or CI)
cortex exec --file "$PROMPT" --max-turns 30 -o "reports/patient_brief_$(date +%F).md"

# C) Scheduled in the Snowflake sandbox (runs as your default role, at most hourly)
cortex automation create --name daily_patient_brief \
  --prompt-file "$PROMPT" --schedule "every day at 7am"
