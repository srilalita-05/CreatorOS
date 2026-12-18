import asyncio
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from hindsight_client import Hindsight
from hindsight_client_api.models import UpdateMemoryRequest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.agent_memory import MemoryEvent
from app.models.content import ContentFeedback
from app.models.creator import CreatorPreference, CreatorProfile

logger = logging.getLogger("creatoros.hindsight")

SENSITIVE_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]+"),
    re.compile(r"gsk_[A-Za-z0-9]+"),
    re.compile(r"hsk_[A-Za-z0-9]+"),
    re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE),
    re.compile(r"(password|secret_key|jwt_secret|api_key)\s*[:=]\s*\S+", re.IGNORECASE),
]


def sanitize_memory_text(text: str) -> str:
    """Prevent accidental storage of API keys, passwords, or tokens in Hindsight."""
    cleaned = text.strip()
    for pat in SENSITIVE_PATTERNS:
        cleaned = pat.sub("[REDACTED_CREDENTIAL]", cleaned)
    return cleaned


@dataclass
class HindsightHealthStatus:
    configured: bool
    connected: bool
    api_url: str
    message: str


@dataclass
class RecalledMemoryItem:
    memory_id: str
    text: str
    memory_type: str  # world | experience | observation | relational_fallback
    memory_kind: str  # stored_fact | feedback_lesson | ai_inference | local_profile_fallback
    context: str
    entities: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    source: str = "hindsight"


@dataclass
class RetainResult:
    bank_id: str
    hindsight_synced: bool
    status: str  # succeeded | unavailable | failed
    items_count: int = 0
    operation_id: str = ""
    error_message: str = ""
    event_id: Optional[int] = None


@dataclass
class RecallContextResult:
    bank_id: str
    hindsight_connected: bool
    hindsight_memories: List[RecalledMemoryItem] = field(default_factory=list)
    relational_fallback_facts: List[RecalledMemoryItem] = field(default_factory=list)
    memory_used_summary: str = ""
    error_message: str = ""


@dataclass
class ReflectMemoryResult:
    bank_id: str
    hindsight_synced: bool
    synthesis_text: str
    based_on_facts: List[Dict[str, Any]] = field(default_factory=list)
    error_message: str = ""


class HindsightMemoryService:
    """Isolated per-creator Hindsight memory adapter with honest availability reporting."""

    @staticmethod
    def get_bank_id(user_id: int) -> str:
        prefix = (settings.HINDSIGHT_BANK_ID_PREFIX or "creatoros").strip()
        return f"{prefix}_user_{user_id}"

    @property
    def is_configured(self) -> bool:
        return bool(settings.HINDSIGHT_API_URL and settings.HINDSIGHT_API_URL.strip())

    def _build_client(self) -> Hindsight:
        return Hindsight(
            base_url=settings.HINDSIGHT_API_URL.strip().rstrip("/"),
            api_key=settings.HINDSIGHT_API_KEY.strip() or None,
            timeout=settings.HINDSIGHT_TIMEOUT_SECONDS,
            max_attempts=1,
        )

    def _log_event(
        self,
        db: Session,
        user_id: int,
        bank_id: str,
        operation: str,
        status: str,
        hindsight_synced: bool,
        memory_kind: str,
        summary: str,
        query_or_context: str = "",
        external_memory_id: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> MemoryEvent:
        ev = MemoryEvent(
            user_id=user_id,
            bank_id=bank_id,
            operation=operation,
            status=status,
            hindsight_synced=hindsight_synced,
            memory_kind=memory_kind,
            external_memory_id=external_memory_id,
            query_or_context=query_or_context[:500],
            summary=summary[:1500],
            metadata_json=metadata or {},
        )
        db.add(ev)
        db.commit()
        db.refresh(ev)
        return ev

    async def check_health(self) -> HindsightHealthStatus:
        if not self.is_configured:
            return HindsightHealthStatus(
                configured=False,
                connected=False,
                api_url="",
                message="HINDSIGHT_API_URL is not configured.",
            )

        client = self._build_client()
        try:
            await client.monitoring.health_endpoint_health_get(_request_timeout=3.0)
            return HindsightHealthStatus(
                configured=True,
                connected=True,
                api_url=settings.HINDSIGHT_API_URL,
                message="Hindsight memory server is reachable and healthy.",
            )
        except Exception as exc:
            return HindsightHealthStatus(
                configured=True,
                connected=False,
                api_url=settings.HINDSIGHT_API_URL,
                message=f"Hindsight server unreachable at {settings.HINDSIGHT_API_URL}: {type(exc).__name__}",
            )
        finally:
            await client.aclose()

    async def ensure_bank(self, user_id: int, creator_name: str = "Creator") -> bool:
        if not self.is_configured:
            return False
        bank_id = self.get_bank_id(user_id)

        def _create() -> None:
            client = self._build_client()
            try:
                client.create_bank(
                    bank_id=bank_id,
                    name=f"CreatorOS Memory — {creator_name}",
                    retain_mission=(
                        "Retain durable creator identity, writing tone, preferred language, audience needs, "
                        "preferred hooks/CTAs, accepted and rejected topic choices, and feedback lessons. "
                        "Ignore transient greetings or credentials."
                    ),
                    reflect_mission=(
                        "Synthesize evolving creator strategy, recurring reasons for content acceptance or rejection, "
                        "and actionable voice guidance grounded in retained creator experiences."
                    ),
                )
            finally:
                client.close()

        try:
            await asyncio.to_thread(_create)
            return True
        except Exception as exc:
            logger.warning("Hindsight create_bank failed for bank=%s: %s", bank_id, type(exc).__name__)
            return False

    async def retain_memory(
        self,
        db: Session,
        user_id: int,
        content: str,
        context: str = "creator_interaction",
        tags: Optional[List[str]] = None,
        memory_kind: str = "stored_fact",
        metadata: Optional[Dict[str, str]] = None,
        creator_name: str = "Creator",
    ) -> RetainResult:
        bank_id = self.get_bank_id(user_id)
        safe_content = sanitize_memory_text(content)
        clean_tags = list(dict.fromkeys([*(tags or []), f"user:{user_id}"]))
        safe_metadata = {str(k): sanitize_memory_text(str(v)) for k, v in (metadata or {}).items()}

        if not self.is_configured:
            ev = self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="retain",
                status="unavailable",
                hindsight_synced=False,
                memory_kind=memory_kind,
                summary=safe_content,
                query_or_context=context,
                metadata={"reason": "HINDSIGHT_API_URL not configured", "tags": clean_tags},
            )
            return RetainResult(
                bank_id=bank_id,
                hindsight_synced=False,
                status="unavailable",
                error_message="HINDSIGHT_API_URL is not configured. Logged locally as unsynced.",
                event_id=ev.id,
            )

        def _do_retain():
            client = self._build_client()
            try:
                client.create_bank(bank_id=bank_id, name=f"CreatorOS — {creator_name}")
                return client.retain(
                    bank_id=bank_id,
                    content=safe_content,
                    context=context,
                    tags=clean_tags,
                    metadata=safe_metadata,
                )
            finally:
                client.close()

        try:
            resp = await asyncio.to_thread(_do_retain)
            op_id = str(getattr(resp, "operation_id", "") or "")
            items_count = int(getattr(resp, "items_count", 1) or 1)
            ev = self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="retain",
                status="succeeded",
                hindsight_synced=True,
                memory_kind=memory_kind,
                summary=safe_content,
                query_or_context=context,
                external_memory_id=op_id,
                metadata={"items_count": items_count, "tags": clean_tags},
            )
            return RetainResult(
                bank_id=bank_id,
                hindsight_synced=True,
                status="succeeded",
                items_count=items_count,
                operation_id=op_id,
                event_id=ev.id,
            )
        except Exception as exc:
            err_msg = f"Hindsight retain failed ({type(exc).__name__}): {str(exc)[:180]}"
            logger.warning("Retain failed for bank=%s: %s", bank_id, err_msg)
            ev = self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="retain",
                status="unavailable",
                hindsight_synced=False,
                memory_kind=memory_kind,
                summary=safe_content,
                query_or_context=context,
                metadata={"error": err_msg, "tags": clean_tags},
            )
            return RetainResult(
                bank_id=bank_id,
                hindsight_synced=False,
                status="unavailable",
                error_message=err_msg,
                event_id=ev.id,
            )

    def _build_relational_fallback(self, db: Session, user_id: int) -> List[RecalledMemoryItem]:
        items: List[RecalledMemoryItem] = []
        profile = db.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user_id))
        prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user_id))
        if profile and prefs:
            items.append(
                RecalledMemoryItem(
                    memory_id=f"local_profile_{user_id}",
                    text=(
                        f"Creator '{profile.creator_name}' focuses on {profile.niche} for {profile.target_audience} "
                        f"in {prefs.preferred_language} with tone '{prefs.content_tone}'."
                    ),
                    memory_type="relational_fallback",
                    memory_kind="local_profile_fallback",
                    context="creator_preferences_db",
                    source="local_db_preferences_fallback",
                )
            )
            if prefs.topics_to_avoid:
                items.append(
                    RecalledMemoryItem(
                        memory_id=f"local_avoid_{user_id}",
                        text=f"Topics to avoid: {', '.join(prefs.topics_to_avoid)}.",
                        memory_type="relational_fallback",
                        memory_kind="local_profile_fallback",
                        context="creator_preferences_db",
                        source="local_db_preferences_fallback",
                    )
                )

        recent_feedback = db.scalars(
            select(ContentFeedback)
            .where(ContentFeedback.user_id == user_id)
            .order_by(ContentFeedback.created_at.desc())
            .limit(4)
        ).all()
        for fb in recent_feedback:
            lesson = fb.learned_lesson or fb.directive_text or fb.what_to_improve
            if lesson:
                items.append(
                    RecalledMemoryItem(
                        memory_id=f"local_fb_{fb.id}",
                        text=f"Feedback lesson ({fb.verdict}, rating {fb.rating}/5): {lesson}",
                        memory_type="relational_fallback",
                        memory_kind="feedback_lesson",
                        context="content_feedback_db",
                        source="local_db_preferences_fallback",
                    )
                )
        return items

    async def recall_memories(
        self,
        db: Session,
        user_id: int,
        query: str,
        budget: str = "mid",
        tags: Optional[List[str]] = None,
        limit: int = 8,
    ) -> RecallContextResult:
        bank_id = self.get_bank_id(user_id)
        fallback_items = self._build_relational_fallback(db, user_id)

        if not self.is_configured:
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="recall",
                status="unavailable",
                hindsight_synced=False,
                memory_kind="recall_query",
                summary=f"Hindsight unconfigured for recall: {query[:200]}",
                query_or_context=query,
            )
            return RecallContextResult(
                bank_id=bank_id,
                hindsight_connected=False,
                hindsight_memories=[],
                relational_fallback_facts=fallback_items,
                memory_used_summary=(
                    f"Hindsight server unconfigured; grounded from {len(fallback_items)} saved CreatorOS profile/feedback records."
                    if fallback_items
                    else "Hindsight server unconfigured and no saved creator preferences found yet."
                ),
                error_message="HINDSIGHT_API_URL is not configured.",
            )

        await self.ensure_bank(user_id)

        def _do_recall():
            client = self._build_client()
            try:
                return client.recall(
                    bank_id=bank_id,
                    query=query,
                    budget=budget,
                    tags=tags,
                )
            finally:
                client.close()

        try:
            resp = await asyncio.to_thread(_do_recall)
            raw_results = getattr(resp, "results", None) or []
            recalled: List[RecalledMemoryItem] = []
            for item in raw_results[:limit]:
                mem_type = str(getattr(item, "type", "world") or "world")
                kind = "ai_inference" if mem_type == "observation" else "stored_fact"
                recalled.append(
                    RecalledMemoryItem(
                        memory_id=str(getattr(item, "id", "")),
                        text=str(getattr(item, "text", "")),
                        memory_type=mem_type,
                        memory_kind=kind,
                        context=str(getattr(item, "context", "") or ""),
                        entities=[str(e) for e in (getattr(item, "entities", None) or [])],
                        tags=[str(t) for t in (getattr(item, "tags", None) or [])],
                        source="hindsight",
                    )
                )

            snippets = [m.text[:90] for m in recalled[:3]]
            summary = (
                f"Personalized using {len(recalled)} Hindsight memories: " + " | ".join(snippets)
                if recalled
                else "Hindsight bank queried (0 matching memories yet); grounded from saved onboarding profile."
            )
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="recall",
                status="succeeded",
                hindsight_synced=True,
                memory_kind="recall_query",
                summary=summary,
                query_or_context=query,
                metadata={"recalled_count": len(recalled)},
            )
            return RecallContextResult(
                bank_id=bank_id,
                hindsight_connected=True,
                hindsight_memories=recalled,
                relational_fallback_facts=fallback_items if not recalled else [],
                memory_used_summary=summary,
            )
        except Exception as exc:
            err_msg = f"Hindsight recall failed ({type(exc).__name__}): {str(exc)[:180]}"
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="recall",
                status="unavailable",
                hindsight_synced=False,
                memory_kind="recall_query",
                summary=err_msg,
                query_or_context=query,
            )
            return RecallContextResult(
                bank_id=bank_id,
                hindsight_connected=False,
                hindsight_memories=[],
                relational_fallback_facts=fallback_items,
                memory_used_summary=(
                    f"Hindsight unreachable; grounded from {len(fallback_items)} saved local preference/feedback records."
                    if fallback_items
                    else "Hindsight unreachable and no local preferences saved yet."
                ),
                error_message=err_msg,
            )

    async def reflect_memories(
        self,
        db: Session,
        user_id: int,
        query: str,
        budget: str = "mid",
        context: Optional[str] = None,
    ) -> ReflectMemoryResult:
        bank_id = self.get_bank_id(user_id)
        if not self.is_configured:
            return ReflectMemoryResult(
                bank_id=bank_id,
                hindsight_synced=False,
                synthesis_text="",
                error_message="HINDSIGHT_API_URL is not configured for Hindsight reflect.",
            )

        await self.ensure_bank(user_id)

        def _do_reflect():
            client = self._build_client()
            try:
                return client.reflect(
                    bank_id=bank_id,
                    query=query,
                    budget=budget,
                    context=context,
                    include_facts=True,
                )
            finally:
                client.close()

        try:
            resp = await asyncio.to_thread(_do_reflect)
            text = str(getattr(resp, "text", "") or "").strip()
            based_on = getattr(resp, "based_on", None) or {}
            facts_list: List[Dict[str, Any]] = []
            if isinstance(based_on, dict):
                for key, val in based_on.items():
                    if isinstance(val, list):
                        for entry in val[:6]:
                            facts_list.append({"category": key, "detail": str(entry)})
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="reflect",
                status="succeeded",
                hindsight_synced=True,
                memory_kind="ai_inference",
                summary=text[:800] or "Reflection completed.",
                query_or_context=query,
            )
            return ReflectMemoryResult(
                bank_id=bank_id,
                hindsight_synced=True,
                synthesis_text=text,
                based_on_facts=facts_list,
            )
        except Exception as exc:
            err_msg = f"Hindsight reflect failed ({type(exc).__name__}): {str(exc)[:180]}"
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="reflect",
                status="unavailable",
                hindsight_synced=False,
                memory_kind="ai_inference",
                summary=err_msg,
                query_or_context=query,
            )
            return ReflectMemoryResult(
                bank_id=bank_id,
                hindsight_synced=False,
                synthesis_text="",
                error_message=err_msg,
            )

    async def list_bank_memories(
        self, db: Session, user_id: int, limit: int = 50
    ) -> Dict[str, Any]:
        bank_id = self.get_bank_id(user_id)
        hindsight_items: List[Dict[str, Any]] = []
        connected = False
        error_message = ""

        if self.is_configured:
            await self.ensure_bank(user_id)

            def _list():
                client = self._build_client()
                try:
                    return client.list_memories(bank_id=bank_id, limit=limit, state="valid")
                finally:
                    client.close()

            try:
                resp = await asyncio.to_thread(_list)
                connected = True
                for item in getattr(resp, "items", None) or []:
                    mem_type = str(getattr(item, "type", "world") or "world")
                    hindsight_items.append(
                        {
                            "id": str(getattr(item, "id", "")),
                            "text": str(getattr(item, "text", "")),
                            "type": mem_type,
                            "classification": (
                                "ai_inference" if mem_type == "observation" else "stored_fact"
                            ),
                            "context": str(getattr(item, "context", "") or ""),
                            "tags": [str(t) for t in (getattr(item, "tags", None) or [])],
                            "state": str(getattr(item, "state", "valid") or "valid"),
                            "mentioned_at": str(getattr(item, "mentioned_at", "") or ""),
                        }
                    )
            except Exception as exc:
                error_message = f"Could not fetch live Hindsight memories ({type(exc).__name__})."

        events = db.scalars(
            select(MemoryEvent)
            .where(MemoryEvent.user_id == user_id)
            .order_by(MemoryEvent.created_at.desc())
            .limit(limit)
        ).all()

        return {
            "bank_id": bank_id,
            "hindsight_configured": self.is_configured,
            "hindsight_connected": connected,
            "error_message": error_message,
            "hindsight_memories": hindsight_items,
            "audit_events": [
                {
                    "id": e.id,
                    "operation": e.operation,
                    "status": e.status,
                    "hindsight_synced": e.hindsight_synced,
                    "memory_kind": e.memory_kind,
                    "summary": e.summary,
                    "query_or_context": e.query_or_context,
                    "created_at": e.created_at.isoformat(),
                }
                for e in events
            ],
        }

    async def curate_memory(
        self,
        db: Session,
        user_id: int,
        memory_id: str,
        new_text: Optional[str] = None,
        invalidate: bool = False,
        reason: str = "Updated by creator",
    ) -> Dict[str, Any]:
        bank_id = self.get_bank_id(user_id)
        if not self.is_configured:
            return {
                "success": False,
                "message": "HINDSIGHT_API_URL is not configured.",
            }

        safe_text = sanitize_memory_text(new_text) if new_text else None

        client = self._build_client()
        try:
            req = UpdateMemoryRequest(
                text=safe_text,
                state="invalidated" if invalidate else "valid",
                reason=reason,
            )
            updated = await client.memory.update_memory(
                bank_id=bank_id,
                memory_id=memory_id,
                update_memory_request=req,
            )
            self._log_event(
                db=db,
                user_id=user_id,
                bank_id=bank_id,
                operation="curate",
                status="succeeded",
                hindsight_synced=True,
                memory_kind="stored_fact",
                external_memory_id=memory_id,
                summary=f"{'Invalidated' if invalidate else 'Updated'} memory {memory_id}: {safe_text or reason}",
            )
            return {
                "success": True,
                "memory_id": str(getattr(updated, "id", memory_id)),
                "state": str(getattr(updated, "state", "invalidated" if invalidate else "valid")),
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to update Hindsight memory: {type(exc).__name__}",
            }
        finally:
            await client.aclose()

    async def clear_user_memories(self, db: Session, user_id: int) -> Dict[str, Any]:
        bank_id = self.get_bank_id(user_id)
        cleared_remote = False
        message = "Hindsight server unreachable; local memory audit log cleared."

        if self.is_configured:
            client = self._build_client()
            try:
                await client.memory.clear_bank_memories(bank_id=bank_id)
                cleared_remote = True
                message = f"Cleared Hindsight memory bank '{bank_id}'."
            except Exception as exc:
                message = f"Could not clear remote Hindsight bank ({type(exc).__name__})."
            finally:
                await client.aclose()

        self._log_event(
            db=db,
            user_id=user_id,
            bank_id=bank_id,
            operation="delete",
            status="succeeded" if cleared_remote else "unavailable",
            hindsight_synced=cleared_remote,
            memory_kind="stored_fact",
            summary=message,
        )
        return {
            "bank_id": bank_id,
            "hindsight_cleared": cleared_remote,
            "message": message,
        }


hindsight_service = HindsightMemoryService()
