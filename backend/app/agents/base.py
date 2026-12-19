import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Type, TypeVar

from pydantic import BaseModel

from app.llm.gemini_client import (
    GeminiCompletionResult,
    GeminiServiceError,
    GeminiUnavailableError,
    gemini_service,
)
from app.memory.hindsight_service import RecalledMemoryItem
from app.schemas.agent import AgentHandoff

T = TypeVar("T", bound=BaseModel)


@dataclass
class AgentExecutionContext:
    user_id: int
    run_id: int
    step_order: int
    request_text: str
    workflow_type: str
    creator_profile: Dict[str, Any]
    creator_preferences: Dict[str, Any]
    recalled_memories: List[RecalledMemoryItem] = field(default_factory=list)
    reflection_summary: str = ""
    prior_handoffs: Dict[str, AgentHandoff] = field(default_factory=dict)
    target_platforms: List[str] = field(default_factory=lambda: ["Instagram", "YouTube", "LinkedIn", "X"])
    content_format: str = "Reel Script"
    language_override: Optional[str] = None
    tone_override: Optional[str] = None
    extra_inputs: Dict[str, Any] = field(default_factory=dict)
    allow_preview_fallback: bool = False

    def memory_context_block(self) -> str:
        lines = []
        for idx, m in enumerate(self.recalled_memories[:10], start=1):
            lines.append(f"{idx}. [{m.source} | {m.memory_kind}] {m.text}")
        if self.reflection_summary:
            lines.append(f"Hindsight Reflection Synthesis: {self.reflection_summary}")
        return "\n".join(lines) if lines else "No prior memories recalled yet."

    def evidence_refs(self) -> List[str]:
        return [m.memory_id for m in self.recalled_memories[:8] if m.memory_id]


class BaseAgent(ABC):
    name: str = "BaseAgent"
    role_summary: str = ""

    @abstractmethod
    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        raise NotImplementedError

    async def _run_with_fallback(
        self,
        ctx: AgentExecutionContext,
        call_coro: Callable[[], Any],
        next_recommended_action: str,
        fallback_builder: Optional[Callable[[], T]] = None,
    ) -> AgentHandoff:
        task_id = f"run_{ctx.run_id}_step_{ctx.step_order}"
        start = time.perf_counter()

        try:
            if not gemini_service.is_configured:
                raise GeminiUnavailableError()

            res: GeminiCompletionResult[T] = await call_coro()
            return AgentHandoff(
                agent_name=self.name,
                task_id=task_id,
                status="completed",
                structured_output=res.data.model_dump(),
                evidence_or_memory_refs=ctx.evidence_refs(),
                validation_warnings=[],
                next_recommended_action=next_recommended_action,
                model_used=res.model_used,
                tokens_used=res.total_tokens,
                duration_ms=res.latency_ms,
            )
        except GeminiServiceError as exc:
            if ctx.allow_preview_fallback and fallback_builder is not None:
                preview_data = fallback_builder()
                elapsed = int((time.perf_counter() - start) * 1000)
                return AgentHandoff(
                    agent_name=self.name,
                    task_id=task_id,
                    status="completed",
                    structured_output=preview_data.model_dump(),
                    evidence_or_memory_refs=ctx.evidence_refs(),
                    validation_warnings=[
                        f"Offline structural preview used because Gemini is unavailable: {exc.message}"
                    ],
                    next_recommended_action=next_recommended_action,
                    model_used="offline_structural_preview",
                    tokens_used=0,
                    duration_ms=elapsed,
                )
            elapsed = int((time.perf_counter() - start) * 1000)
            return AgentHandoff(
                agent_name=self.name,
                task_id=task_id,
                status="failed",
                structured_output={},
                evidence_or_memory_refs=ctx.evidence_refs(),
                validation_warnings=[exc.message],
                next_recommended_action="Configure valid GEMINI_API_KEY and GEMINI_MODEL, or retry.",
                model_used="",
                tokens_used=0,
                duration_ms=elapsed,
                error_message=exc.message,
                error_status_code=exc.status_code,
            )

    async def run_structured(
        self,
        ctx: AgentExecutionContext,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        next_recommended_action: str,
        fallback_builder: Optional[Callable[[], T]] = None,
        temperature: float = 0.4,
        max_tokens: int = 2048,
    ) -> AgentHandoff:
        return await self._run_with_fallback(
            ctx=ctx,
            call_coro=lambda: gemini_service.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                response_model=response_model,
                temperature=temperature,
                max_tokens=max_tokens,
            ),
            next_recommended_action=next_recommended_action,
            fallback_builder=fallback_builder,
        )

    async def run_structured_multimodal(
        self,
        ctx: AgentExecutionContext,
        system_prompt: str,
        content_parts: List[Any],
        response_model: Type[T],
        next_recommended_action: str,
        fallback_builder: Optional[Callable[[], T]] = None,
        temperature: float = 0.3,
        max_tokens: int = 3072,
    ) -> AgentHandoff:
        return await self._run_with_fallback(
            ctx=ctx,
            call_coro=lambda: gemini_service.generate_structured_multimodal(
                system_prompt=system_prompt,
                content_parts=content_parts,
                response_model=response_model,
                temperature=temperature,
                max_tokens=max_tokens,
            ),
            next_recommended_action=next_recommended_action,
            fallback_builder=fallback_builder,
        )
