-- Pattern: PARALLEL with a master agent. Its orchestration instructions call both
-- sub-agent tools before reading results; its response instructions are the fan-in.
-- Same custom tools as spawn/cortex-agents/02_master_spawns_subagents.sql.
-- Whether the calls run concurrently is not documented. Illustrative, not executed.

USE SCHEMA CLINICAL_DB.AGENTS;

CREATE OR REPLACE AGENT PATIENT_BRIEF_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration: { budget: { seconds: 300, tokens: 80000 } }
instructions:
  orchestration: >
    For every patient named, call summary_subagent AND coding_subagent.
    Issue all calls before reading any result.
  response: "Fan-in: one section per patient with summary, diagnoses and medications."
tools:
  - tool_spec:
      type: generic
      name: summary_subagent
      input_schema: { type: object, properties: { question: { type: string } }, required: [question] }
  - tool_spec:
      type: generic
      name: coding_subagent
      input_schema: { type: object, properties: { question: { type: string } }, required: [question] }
tool_resources:
  summary_subagent: { type: procedure, identifier: CLINICAL_DB.AGENTS.ASK_SUMMARY_AGENT,
                      execution_environment: { type: warehouse, warehouse: XS_WH } }
  coding_subagent:  { type: procedure, identifier: CLINICAL_DB.AGENTS.ASK_CODING_AGENT,
                      execution_environment: { type: warehouse, warehouse: XS_WH } }
$$;

ALTER AGENT PATIENT_BRIEF_AGENT COMMIT;
GRANT USAGE ON AGENT PATIENT_BRIEF_AGENT TO ROLE CLINICIAN_ROLE;
