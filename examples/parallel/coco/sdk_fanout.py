"""Parallel agents with the Cortex Code Agent SDK (Preview). Illustrative, not executed.

Import path and option names are UNVERIFIED; check the SDK docs.
"""
import asyncio
import json

from cortex_code_sdk import query  # module name UNVERIFIED

PATIENTS = ["P001", "P002", "P003"]


async def summarize(patient_id: str) -> str:
    return await query(
        prompt=f"Summarize clinical notes for patient {patient_id}.",
        options={"systemPrompt": "Query CLINICAL_DB.DOCS.CLINICAL_NOTES; do not guess.", "maxTurns": 10},
    )


async def main() -> None:
    results = await asyncio.gather(*(summarize(p) for p in PATIENTS))  # fan-out
    brief = await query(prompt="Write one patient brief from: " + json.dumps(results))  # fan-in
    print(brief)


if __name__ == "__main__":
    asyncio.run(main())
