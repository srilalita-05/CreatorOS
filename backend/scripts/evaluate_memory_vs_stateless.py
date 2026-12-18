"""
Reproducible Evaluation: Stateless Generation (A) vs. Memory-Enabled CreatorOS Workflow (B).

Runs only real configured integrations (Gemini + Hindsight) or honestly reports
unavailability when GEMINI_API_KEY / HINDSIGHT_API_URL are not active in the environment.
Never fabricates benchmark metrics.
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import BaseModel

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.llm.gemini_client import GeminiServiceError, gemini_service
from app.memory.hindsight_service import hindsight_service
from app.services.demo_service import seed_or_reset_demo_user
from app.workflows.orchestrator import orchestrator


EVAL_TASKS = [
    {
        "task_id": "eval_1",
        "prompt": "Create an Instagram Reel hook and outline about using AI for college exam revision",
        "expected_language_markers": ["telugu", "bro", "student", "exam", "college", "chudu", "endi", "viva"],
        "rejected_topics": ["crypto", "blockchain", "transformer attention matrix"],
    },
    {
        "task_id": "eval_2",
        "prompt": "Suggest a practical AI workflow video idea for weekend creators",
        "expected_language_markers": ["student", "college", "practical", "telugu", "workflow"],
        "rejected_topics": ["crypto", "clickbait drama"],
    },
    {
        "task_id": "eval_3",
        "prompt": "Write a short script explaining how to summarize 50-page lecture notes",
        "expected_language_markers": ["student", "pdf", "notes", "practical", "telugu"],
        "rejected_topics": ["crypto", "academic theorem proof"],
    },
]


class _StatelessOut(BaseModel):
    title: str
    hook: str
    body: str
    language_style: str


def _score_output(text_blob: str, task: Dict[str, Any]) -> Dict[str, Any]:
    low = text_blob.lower()
    hits = [m for m in task["expected_language_markers"] if m in low]
    rejected_hits = [r for r in task["rejected_topics"] if r in low]
    adherence = round(len(hits) / max(1, len(task["expected_language_markers"])), 2)
    return {
        "preference_marker_hits": hits,
        "preference_adherence_ratio": adherence,
        "repeated_rejected_topic_hits": rejected_hits,
    }


async def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        hs_health = await hindsight_service.check_health()
        report: Dict[str, Any] = {
            "gemini_configured": gemini_service.is_configured,
            "gemini_model": settings.GEMINI_MODEL,
            "hindsight_configured": hs_health.configured,
            "hindsight_connected": hs_health.connected,
            "results": [],
        }

        if not gemini_service.is_configured:
            report["status"] = "skipped_live_llm_no_gemini_api_key"
            report["note"] = (
                "GEMINI_API_KEY is not set in this environment. No synthetic benchmark numbers were generated. "
                "Set GEMINI_API_KEY and start Hindsight to execute the live Condition A vs Condition B comparison."
            )
            print(json.dumps(report, indent=2))
            return

        demo_user = await seed_or_reset_demo_user(db, reset_existing=True)

        for task in EVAL_TASKS:
            # Condition A: Stateless prompt only
            t0 = time.perf_counter()
            try:
                stateless = await gemini_service.generate_structured(
                    system_prompt="You are a general social media assistant with no user memory.",
                    user_prompt=task["prompt"],
                    response_model=_StatelessOut,
                    temperature=0.4,
                )
                a_latency = int((time.perf_counter() - t0) * 1000)
                a_blob = f"{stateless.data.title} {stateless.data.hook} {stateless.data.body} {stateless.data.language_style}"
                a_score = _score_output(a_blob, task)
            except GeminiServiceError as exc:
                a_latency = 0
                a_score = {"error": exc.message}

            # Condition B: Memory-enabled CreatorOS orchestrator
            run_b = await orchestrator.execute_workflow(
                db=db,
                user=demo_user,
                workflow_type="script_generation",
                request_text=task["prompt"],
                target_platforms=["Instagram"],
                allow_preview_fallback=False,
            )
            b_script = run_b.final_output_json.get("ScriptWriterAgent", {})
            b_blob = json.dumps(b_script)
            b_score = _score_output(b_blob, task)

            report["results"].append(
                {
                    "task_id": task["task_id"],
                    "condition_a_stateless": {"latency_ms": a_latency, **a_score},
                    "condition_b_memory_enabled": {
                        "latency_ms": run_b.total_duration_ms,
                        "status": run_b.status,
                        "memory_used_summary": run_b.memory_used_summary,
                        **b_score,
                    },
                }
            )

        report["status"] = "completed_live_evaluation"
        print(json.dumps(report, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())
