from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.models.agent_memory import AgentRun
from app.models.user import User
from app.schemas.agent import AgentRunResponse, OrchestratorRunRequest
from app.workflows.orchestrator import AGENT_REGISTRY, WORKFLOW_PIPELINES, orchestrator, serialize_agent_run

router = APIRouter(prefix="/agents", tags=["Multi-Agent System"])

_ai_limit = rate_limit_dependency("ai_agents", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)


@router.get("/catalog")
def list_agent_catalog(_current_user: User = Depends(get_current_user)):
    return {
        "agents": [
            {"name": agent.name, "role": agent.role_summary}
            for agent in AGENT_REGISTRY.values()
        ],
        "workflows": WORKFLOW_PIPELINES,
    }


@router.post("/orchestrate", response_model=AgentRunResponse, dependencies=[Depends(_ai_limit)])
async def run_orchestration(
    payload: OrchestratorRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = await orchestrator.execute_workflow(
        db=db,
        user=current_user,
        workflow_type=payload.workflow_type,
        request_text=payload.request_text,
        target_platforms=payload.target_platforms,
        content_format=payload.content_format,
        language_override=payload.language_override,
        tone_override=payload.tone_override,
        allow_preview_fallback=payload.allow_preview_fallback,
    )
    if result.status == "failed":
        raise HTTPException(
            status_code=result.error_status_code or (503 if "GEMINI_API_KEY" in result.error_message else 502),
            detail={
                "message": result.error_message,
                "agent_run_id": result.id,
                "status": result.status,
            },
        )
    return result


@router.get("/runs", response_model=List[AgentRunResponse])
def list_agent_runs(
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    runs = db.scalars(
        select(AgentRun)
        .options(selectinload(AgentRun.messages))
        .where(AgentRun.user_id == current_user.id)
        .order_by(AgentRun.created_at.desc())
        .limit(limit)
    ).all()
    return [serialize_agent_run(r) for r in runs]


@router.get("/runs/{run_id}", response_model=AgentRunResponse)
def get_agent_run(
    run_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    run = db.scalar(
        select(AgentRun)
        .options(selectinload(AgentRun.messages))
        .where(AgentRun.id == run_id, AgentRun.user_id == current_user.id)
    )
    if not run:
        raise HTTPException(status_code=404, detail="Agent run not found.")
    return serialize_agent_run(run)
