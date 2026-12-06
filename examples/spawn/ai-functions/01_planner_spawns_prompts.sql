-- Pattern: SPAWN with AI Functions. A planner prompt decides how many child prompts run.
-- Illustrative, not executed.

CREATE OR REPLACE TABLE CLINICAL_DB.DOCS.PATIENT_REVIEW AS
WITH plan AS (
  -- Parent: returns a JSON array of sub-tasks for each note.
  SELECT patient_id,
         AI_COMPLETE(
           model => 'claude-sonnet-4-5',
           prompt => 'List the reviews this clinical note needs as a JSON array of '
                     || '{"task": str, "instructions": str}. Note: ' || note_text,
           response_format => {'type': 'json', 'schema': {'type': 'array', 'items': {'type': 'object',
             'properties': {'task': {'type': 'string'}, 'instructions': {'type': 'string'}}}}}
         ) AS tasks
    FROM CLINICAL_DB.DOCS.CLINICAL_NOTES
),
children AS (
  -- Children: one AI_COMPLETE per sub-task.
  SELECT p.patient_id, t.value:task::STRING AS task,
         AI_COMPLETE('claude-sonnet-4-5', t.value:instructions::STRING) AS result
    FROM plan p, LATERAL FLATTEN(input => p.tasks) t
)
-- Fan-in: one review per patient.
SELECT patient_id, AI_AGG(task || ': ' || result, 'Merge into a short patient review.') AS review
  FROM children
 GROUP BY patient_id;
