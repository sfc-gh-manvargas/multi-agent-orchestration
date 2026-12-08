-- Pattern: fixed multi-agent graph with AI Functions only.
-- Router = AI_CLASSIFY, agents = AI_COMPLETE (parallel sibling tasks), reducer = AI_AGG.
-- Illustrative, not executed.

CREATE OR REPLACE STREAM CLINICAL_DB.DOCS.NOTES_S ON TABLE CLINICAL_DB.DOCS.CLINICAL_NOTES;
CREATE TABLE IF NOT EXISTS CLINICAL_DB.OPS.ROUTED (doc_id STRING, patient_id STRING, note_text STRING, route STRING);
CREATE TABLE IF NOT EXISTS CLINICAL_DB.OPS.AGENT_OUT (doc_id STRING, patient_id STRING, route STRING, result STRING);

-- ROUTER: runs only when new notes arrive.
CREATE OR REPLACE TASK CLINICAL_DB.OPS.R_ROUTER
  WAREHOUSE = XS_WH SCHEDULE = '60 MINUTE'
  WHEN SYSTEM$STREAM_HAS_DATA('CLINICAL_DB.DOCS.NOTES_S')
AS
  INSERT INTO CLINICAL_DB.OPS.ROUTED
  SELECT doc_id, patient_id, note_text,
         AI_CLASSIFY(note_text, ['discharge_summary', 'radiology_report']):labels[0]::STRING
    FROM CLINICAL_DB.DOCS.NOTES_S;

-- AGENTS (siblings => run in parallel)
CREATE OR REPLACE TASK CLINICAL_DB.OPS.S_DISCHARGE WAREHOUSE = XS_WH AFTER CLINICAL_DB.OPS.R_ROUTER AS
  INSERT INTO CLINICAL_DB.OPS.AGENT_OUT
  SELECT doc_id, patient_id, route, AI_COMPLETE('claude-sonnet-4-5', 'List follow-up actions: ' || note_text)
    FROM CLINICAL_DB.OPS.ROUTED WHERE route = 'discharge_summary';

CREATE OR REPLACE TASK CLINICAL_DB.OPS.S_RADIOLOGY WAREHOUSE = XS_WH AFTER CLINICAL_DB.OPS.R_ROUTER AS
  INSERT INTO CLINICAL_DB.OPS.AGENT_OUT
  SELECT doc_id, patient_id, route, AI_COMPLETE('claude-sonnet-4-5', 'State the key finding: ' || note_text)
    FROM CLINICAL_DB.OPS.ROUTED WHERE route = 'radiology_report';

-- REDUCER (fan-in)
CREATE OR REPLACE TASK CLINICAL_DB.OPS.A_REDUCE
  WAREHOUSE = XS_WH AFTER CLINICAL_DB.OPS.S_DISCHARGE, CLINICAL_DB.OPS.S_RADIOLOGY
AS
  CREATE OR REPLACE TABLE CLINICAL_DB.OPS.PATIENT_DIGEST AS
  SELECT patient_id, AI_AGG(route || ': ' || result, 'Summarize for the care team.') AS digest
    FROM CLINICAL_DB.OPS.AGENT_OUT
   GROUP BY patient_id;

-- DECISION (after fan-in): snowflake-decision (check the docs for its current status) scores each merged digest
-- and returns a choice with probabilities, so you can route on confidence.
-- Argument shape below is UNVERIFIED; check "Snowflake Decision with AI_COMPLETE" in the docs.
CREATE OR REPLACE TASK CLINICAL_DB.OPS.D_DECIDE WAREHOUSE = XS_WH AFTER CLINICAL_DB.OPS.A_REDUCE AS
  CREATE OR REPLACE TABLE CLINICAL_DB.OPS.PATIENT_DECISION AS
  SELECT patient_id, digest,
         AI_COMPLETE(
           model  => 'snowflake-decision',
           prompt => 'Does this patient need clinician review today? Options: review, routine. ' || digest
         ) AS decision   -- low-confidence "routine" can still go to human review
    FROM CLINICAL_DB.OPS.PATIENT_DIGEST;

-- Resume children first, root last.
