-- Pattern: MULTI-AGENT as peer Cortex Agents over clinical notes.
-- Each agent has its own instructions, budget and grants. They share tools, not conversations.
-- Illustrative, not executed.

USE SCHEMA CLINICAL_DB.AGENTS;

-- 1. Shared toolkit. Other agents inherit its tools via agent_toolset.
CREATE OR REPLACE AGENT TOOLKIT_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
tools:
  - tool_spec: { type: cortex_search, name: notes_search }
tool_resources:
  notes_search: { name: CLINICAL_DB.DOCS.CLINICAL_NOTES_SEARCH, max_results: 10 }
$$;

-- 2. Summary agent: summarizes a patient's notes.
CREATE OR REPLACE AGENT SUMMARY_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration: { budget: { seconds: 120, tokens: 40000 } }
instructions:
  orchestration: "Summarize the named patient's recent clinical notes. Always use notes_search."
  response: 'Return JSON only: {"patient_id": str, "summary": str}'
tools:
  - tool_spec: { type: agent_toolset, name: shared_tools }
tool_resources:
  shared_tools: { agent_name: CLINICAL_DB.AGENTS.TOOLKIT_AGENT }
$$;

-- 3. Coding agent: same toolkit, different job.
CREATE OR REPLACE AGENT CODING_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration: { budget: { seconds: 120, tokens: 40000 } }
instructions:
  orchestration: "List the diagnoses and medications in the named patient's notes. Always use notes_search."
  response: 'Return JSON only: {"patient_id": str, "diagnoses": [str], "medications": [str]}'
tools:
  - tool_spec: { type: agent_toolset, name: shared_tools }
tool_resources:
  shared_tools: { agent_name: CLINICAL_DB.AGENTS.TOOLKIT_AGENT }
$$;

-- 4. Freeze versions and grant per agent (USAGE on TOOLKIT_AGENT too).
ALTER AGENT SUMMARY_AGENT COMMIT;
ALTER AGENT CODING_AGENT  COMMIT;
GRANT USAGE ON AGENT TOOLKIT_AGENT TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON AGENT SUMMARY_AGENT TO ROLE CLINICIAN_ROLE;
GRANT USAGE ON AGENT CODING_AGENT  TO ROLE CLINICIAN_ROLE;
