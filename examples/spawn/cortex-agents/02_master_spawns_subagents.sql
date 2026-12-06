-- Pattern: hierarchical agent system. A master agent reaches sub-agents through custom tools.
-- Routing logic lives in the master's orchestration instructions.
-- Tradeoffs: sub-agent reasoning is not in the master's trace, and latency adds up.
-- Illustrative, not executed.

USE SCHEMA CLINICAL_DB.AGENTS;

-- One procedure per sub-agent: each runs one agent and returns its answer.
CREATE OR REPLACE PROCEDURE ASK_SUMMARY_AGENT(QUESTION STRING)
RETURNS VARIANT LANGUAGE SQL EXECUTE AS CALLER AS
$$
BEGIN
  RETURN TRY_PARSE_JSON(SNOWFLAKE.CORTEX.DATA_AGENT_RUN('CLINICAL_DB.AGENTS.SUMMARY_AGENT',
    OBJECT_CONSTRUCT('messages', ARRAY_CONSTRUCT(OBJECT_CONSTRUCT('role', 'user',
      'content', ARRAY_CONSTRUCT(OBJECT_CONSTRUCT('type', 'text', 'text', :QUESTION))))))::STRING));
END;
$$;
-- ASK_CODING_AGENT is the same, pointing at CLINICAL_DB.AGENTS.CODING_AGENT.

CREATE OR REPLACE AGENT CLINICAL_MASTER_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration: { budget: { seconds: 300, tokens: 80000 } }
instructions:
  orchestration: >
    Route, do not answer yourself. Summaries: call summary_subagent.
    Diagnoses or medications: call coding_subagent. Patient briefs: call both.
  response: "One section per patient: summary, diagnoses, medications. Cite the sub-agent."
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

ALTER AGENT CLINICAL_MASTER_AGENT COMMIT;
GRANT USAGE ON AGENT CLINICAL_MASTER_AGENT TO ROLE CLINICIAN_ROLE;
