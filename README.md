# SCT_GenAI_4 — Structured GenAI Workflow & Schema-Validated Execution Planner

Task 04 submission for the **SkillCraft Technology Generative AI Internship**.

## Overview
Built a structured workflow planning pipeline using the **Google Gemini API (`google-genai`)** and **Pydantic** to convert a high-level goal into a validated, step-by-step execution plan in JSON format.

## Key Features
- **Dynamic Model Discovery & Fallback:** Fetches available Gemini models supporting `generateContent` and falls back cleanly if needed.
- **Structured JSON Output & Validation:** Enforces strict schema validation via Pydantic (`WorkflowPlan` and `TaskStep`) and writes structured results to `task04_output.json`.
- **Clean Secret Handling:** Reads `GEMINI_API_KEY` from environment variables without hardcoding sensitive credentials in the repository.

## Deliverables
- `task04_agent.py` — Main Python pipeline script.
- `task04_output.json` — Sample validated JSON execution plan output.
- `README.md` — Project documentation.
