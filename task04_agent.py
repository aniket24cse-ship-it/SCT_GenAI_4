import json
import os
from typing import List
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Replace with your actual Gemini API key when running locally or in Colab
os.environ["GEMINI_API_KEY"] = "YOUR_GEMINI_API_KEY"


class TaskStep(BaseModel):
    step_number: int = Field(..., ge=1)
    title: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1)
    expected_output: str = Field(..., min_length=1)


class WorkflowPlan(BaseModel):
    goal: str
    steps: List[TaskStep]
    final_summary: str


def get_candidate_models(client: genai.Client) -> List[str]:
    models: List[str] = []
    for m in client.models.list():
        name = getattr(m, "name", "") or ""
        clean_name = name.replace("models/", "")
        actions = (
            getattr(m, "supported_actions", None)
            or getattr(m, "supported_generation_methods", None)
            or []
        )
        if "gemini" in clean_name.lower() and ("generateContent" in actions or not actions):
            if clean_name not in models:
                models.append(clean_name)

    for fb in ["gemini-2.5-flash", "gemini-2.5-flash-lite"]:
        if fb not in models:
            models.append(fb)
    return models


def generate_workflow_plan(goal: str) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "YOUR_GEMINI_API_KEY":
        raise ValueError("Valid GEMINI_API_KEY is missing.")

    client = genai.Client(api_key=api_key)
    prompt = (
        f"Break down the following goal into a clear, actionable, step-by-step execution plan "
        f"and provide a concise final summary:\n\nGoal: {goal}"
    )

    candidate_models = get_candidate_models(client)
    response = None
    used_model = None
    last_err = None

    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_json_schema=WorkflowPlan.model_json_schema(),
                    temperature=0.2,
                ),
            )
            used_model = model_name
            break
        except Exception as err:
            last_err = err

    if response is None:
        raise RuntimeError(f"All candidate models failed. Last error: {last_err}")

    validated = WorkflowPlan.model_validate_json(response.text)
    result = validated.model_dump(mode="json")
    result["model_used"] = used_model
    return result


if __name__ == "__main__":
    sample_goal = (
        "Build and evaluate a structured GenAI task pipeline with schema validation "
        "and clean deliverables."
    )
    plan = generate_workflow_plan(sample_goal)
    print(json.dumps(plan, indent=2))

    with open("task04_output.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
