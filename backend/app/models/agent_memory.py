from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    workflow_type: Mapped[str] = mapped_column(String(80), nullable=False)
    request_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="pending", nullable=False
    )  # pending | running | completed | failed | needs_review
    selected_agents: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    input_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    output_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    memory_operations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    memory_used_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    total_duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    final_output_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    messages: Mapped[list["AgentMessage"]] = relationship(
        back_populates="agent_run", cascade="all, delete-orphan", order_by="AgentMessage.step_order"
    )


class AgentMessage(Base):
    __tablename__ = "agent_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    agent_run_id: Mapped[int] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    agent_name: Mapped[str] = mapped_column(String(80), nullable=False)
    task_id: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="completed", nullable=False
    )  # pending | running | completed | failed | needs_review
    input_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    output_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    structured_output: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    evidence_refs: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    validation_warnings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    next_recommended_action: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    model_used: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    agent_run: Mapped["AgentRun"] = relationship(back_populates="messages")


class MemoryEvent(Base):
    __tablename__ = "memory_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    bank_id: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    operation: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # bank_init | retain | recall | reflect | curate | delete
    status: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # succeeded | unavailable | failed
    hindsight_synced: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    memory_kind: Mapped[str] = mapped_column(
        String(40), default="stored_fact", nullable=False
    )  # stored_fact | feedback_lesson | ai_inference | recall_query | reflect_synthesis
    external_memory_id: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    query_or_context: Mapped[str] = mapped_column(Text, default="", nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
