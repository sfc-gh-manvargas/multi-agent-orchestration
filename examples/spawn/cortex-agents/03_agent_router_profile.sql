-- Pattern: native routing with the agent_router tool (Public Preview).
-- A profile is an agent whose only tool is agent_router. Its tool_resources list the
-- sub-agents; each runs as a real agent with its own instructions, model, tools and budget.
-- Structure follows the Snowflake cookbook "Multi-agent orchestration with a CoWork profile":
-- https://docs.snowflake.com/en/developer-guide/cortex-ai-cookbook/multi-agent-orchestration
-- Illustrative, not executed.

USE SCHEMA CLINICAL_DB.AGENTS;

CREATE OR REPLACE AGENT CLINICAL_PROFILE FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration:
  budget: { seconds: 300, tokens: 80000 }
  tool_not_accessible: accept   # skip sub-agents the caller lacks USAGE on (warning 399569)
instructions:
  orchestration: >
    Route each part of the question to the sub-agent that covers it; route both parts of a
    cross-domain question. Sub-agents do not see the conversation, so rewrite follow-ups as
    self-contained questions. If no accessible sub-agent covers a part, refuse that part.
tools:
  - tool_spec:
      type: agent_router
      name: router
tool_resources:
  router:                        # keyed by the router tool's name (missing key -> error 399518)
    subagents:                   # every entry needs name, display_name, description and source
      - name: CLINICAL_DB.AGENTS.SUMMARY_AGENT
        display_name: Summary
        description: >-
          Plain-language summaries of a patient's clinical notes. Not for diagnosis or
          medication codes.
        source:
          type: DATA_AGENT
          fqn: CLINICAL_DB.AGENTS.SUMMARY_AGENT
          sample_questions: []
      - name: CLINICAL_DB.AGENTS.CODING_AGENT
        display_name: Coding
        description: >-
          Diagnoses and medications extracted from clinical notes. Not for narrative summaries.
        source:
          type: DATA_AGENT
          fqn: CLINICAL_DB.AGENTS.CODING_AGENT
          sample_questions: []
$$;

-- The boundary is grants, not prompts. Reaching the profile needs USAGE on it, its schema
-- and its database; each sub-agent needs its own USAGE (plus SELECT on its data).
GRANT USAGE ON DATABASE CLINICAL_DB TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON SCHEMA CLINICAL_DB.AGENTS TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON AGENT CLINICAL_PROFILE TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON AGENT SUMMARY_AGENT TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON AGENT CODING_AGENT  TO ROLE CODER_ROLE;   -- clinicians are routed to Summary only

-- Optional: make the profile selectable in CoWork (account-level change; coordinate with your admin).
-- ALTER SNOWFLAKE INTELLIGENCE SNOWFLAKE_INTELLIGENCE_OBJECT_DEFAULT ADD AGENT CLINICAL_DB.AGENTS.CLINICAL_PROFILE;
