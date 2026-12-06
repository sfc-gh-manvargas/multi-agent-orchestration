# Patient brief (lead-agent prompt; no human in the loop)

Patients: P001, P002, P003.

## Step 1: Fan out
In ONE turn, spawn `note-summary` and `note-coding` for each patient (6 subagents).
Give each subagent only its patient_id.

## Step 2: Fan in
When all return, read `out/*_summary.json` and `out/*_coding.json`.
Mark any missing file as "data unavailable".

## Step 3: Output
Write `out/patient_brief_<YYYY-MM-DD>.md`: one section per patient with summary, diagnoses and medications.

Limits: at most 30 turns.
