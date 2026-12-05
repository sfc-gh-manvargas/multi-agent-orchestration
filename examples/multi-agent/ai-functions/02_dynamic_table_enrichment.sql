-- Pattern: always-on "agents" as columns of a dynamic table. No scheduler to manage.
-- Illustrative, not executed.

CREATE OR REPLACE DYNAMIC TABLE CLINICAL_DB.DOCS.NOTES_ENRICHED
  TARGET_LAG = '1 hour'
  WAREHOUSE = XS_WH
AS
SELECT doc_id,
       patient_id,
       AI_CLASSIFY(note_text, ['discharge_summary', 'radiology_report', 'progress_note']):labels[0]::STRING AS doc_type,  -- router
       AI_COMPLETE('claude-sonnet-4-5', 'Summarize this clinical note in one sentence: ' || note_text) AS summary          -- agent
FROM CLINICAL_DB.DOCS.CLINICAL_NOTES;
