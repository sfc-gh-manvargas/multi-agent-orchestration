-- Pattern: an agent that plans and runs AI functions for you (analytical search, Public Preview).
-- With analytical_search enabled, the agent prunes the corpus with Cortex Search (SEARCH_PREVIEW,
-- adaptive depth), materializes the results, then applies AI_FILTER, AI_EXTRACT, AI_AGG and SQL.
-- You don't add a SQL tool: the agent's implicit SQL appears as system_execute_sql in run responses.
-- https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-analytical-search
-- Illustrative, not executed.

USE SCHEMA CLINICAL_DB.AGENTS;

-- 1. A Cortex Search service over the notes. ATTRIBUTES become filterable columns.
CREATE OR REPLACE CORTEX SEARCH SERVICE CLINICAL_NOTES_SEARCH
  TEXT INDEXES NOTE_TEXT, NOTE_ID
  VECTOR INDEXES NOTE_TEXT (model = 'snowflake-arctic-embed-l-v2.0')
  ATTRIBUTES DEPARTMENT, NOTE_DATE
  WAREHOUSE = XS_WH
  TARGET_LAG = '1 day'
  AS SELECT NOTE_ID, PATIENT_ID, DEPARTMENT, NOTE_DATE, NOTE_TEXT FROM CLINICAL_DB.RAW.CLINICAL_NOTES;

-- 2. The agent: one Cortex Search tool + orchestration.capabilities.analytical_search.
CREATE OR REPLACE AGENT NOTES_ANALYST_AGENT FROM SPECIFICATION $$
models: { orchestration: auto }
orchestration:
  capabilities:
    analytical_search: true      # off by default; auto-routing sends only corpus-wide questions here
  budget: { seconds: 300, tokens: 80000 }
tools:
  - tool_spec:
      type: cortex_search
      name: notes_search
      description: "Clinical notes for all patients. Use for questions about what notes say."
tool_resources:
  notes_search:
    search_service: CLINICAL_DB.AGENTS.CLINICAL_NOTES_SEARCH
    max_results: "1000"          # docs recommend 1,000; adaptive depth limits actual compute
    id_column: NOTE_ID
    columns_and_descriptions:    # the biggest lever on quality: what each column holds, sample values
      NOTE_TEXT:  { description: "Free-text clinical note written after a visit.", type: string, searchable: true,  filterable: false }
      DEPARTMENT: { description: "Department of the visit. Values include: Cardiology, Pulmonology, Primary Care.", type: string, searchable: false, filterable: true }
      NOTE_DATE:  { description: "Visit date, YYYY-MM-DD.", type: string, searchable: false, filterable: true }
$$;

-- 3. Ask an analytical question. The agent presents a plan, then runs the loop:
--    SEARCH_PREVIEW -> intermediate table -> AI_FILTER -> AI_EXTRACT -> AI_AGG + SQL.
SELECT TRY_PARSE_JSON(SNOWFLAKE.CORTEX.DATA_AGENT_RUN('CLINICAL_DB.AGENTS.NOTES_ANALYST_AGENT',
  $${"messages":[{"role":"user","content":[{"type":"text",
     "text":"How many Pulmonology patients were prescribed albuterol for asthma between January 1 and December 31, 2025, by month?"}]}]}$$));
