import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from groq import APITimeoutError, RateLimitError
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging_utils import SecretRedactingFilter
from app.llm.groq_client import (
    GroqMalformedOutputError,
    GroqRateLimitError,
    GroqService,
    GroqTimeoutError,
)
from app.memory.hindsight_service import HindsightMemoryService, sanitize_memory_text


class _SampleOut(BaseModel):
    topic: str
    score: int


def test_secret_redaction_and_memory_sanitization():
    filt = SecretRedactingFilter(secrets=["my-super-secret-jwt-key"])
    text = "Using Authorization: Bearer abcdef123456 and key gsk_live123456789 and my-super-secret-jwt-key"
    scrubbed = filt._scrub(text)
    assert "abcdef123456" not in scrubbed
    assert "gsk_live123456789" not in scrubbed
    assert "my-super-secret-jwt-key" not in scrubbed

    mem_clean = sanitize_memory_text("Creator prefers Telugu-English; never store password=12345 or gsk_secret999")
    assert "12345" not in mem_clean
    assert "gsk_secret999" not in mem_clean
    assert "Telugu-English" in mem_clean


@pytest.mark.asyncio
async def test_groq_structured_generation_and_validation(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "gsk_test_key_123456789")
    monkeypatch.setattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile")
    svc = GroqService()

    fake_completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{"topic": "AI Study Hacks", "score": 95}'))],
        usage=SimpleNamespace(prompt_tokens=40, completion_tokens=20, total_tokens=60),
        model="llama-3.3-70b-versatile",
    )
    fake_models = SimpleNamespace(data=[SimpleNamespace(id="llama-3.3-70b-versatile")])

    fake_client = MagicMock()
    fake_client.chat.completions.create = AsyncMock(return_value=fake_completion)
    fake_client.models.list = AsyncMock(return_value=fake_models)
    fake_client.close = AsyncMock()

    with patch.object(svc, "_build_client", return_value=fake_client):
        model_check = await svc.validate_configured_model()
        assert model_check["model_available"] is True

        res = await svc.generate_structured("system", "user", _SampleOut)
        assert res.data.topic == "AI Study Hacks"
        assert res.data.score == 95
        assert res.total_tokens == 60


@pytest.mark.asyncio
async def test_groq_handles_malformed_json_rate_limit_and_timeout(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "gsk_test_key_123456789")
    monkeypatch.setattr(settings, "GROQ_MAX_RETRIES", 1)
    svc = GroqService()

    # 1. Malformed output retries then raises GroqMalformedOutputError
    bad_completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="not valid json"))],
        usage=None,
        model="llama-3.3-70b-versatile",
    )
    fake_client = MagicMock()
    fake_client.chat.completions.create = AsyncMock(return_value=bad_completion)
    fake_client.close = AsyncMock()
    with patch.object(svc, "_build_client", return_value=fake_client):
        with pytest.raises(GroqMalformedOutputError):
            await svc.generate_structured("sys", "usr", _SampleOut)

    # 2. Rate limit raises GroqRateLimitError
    req = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
    resp = httpx.Response(429, request=req)
    fake_client_rl = MagicMock()
    fake_client_rl.chat.completions.create = AsyncMock(
        side_effect=RateLimitError("Rate limited", response=resp, body=None)
    )
    fake_client_rl.close = AsyncMock()
    with patch.object(svc, "_build_client", return_value=fake_client_rl):
        with pytest.raises(GroqRateLimitError):
            await svc.generate_structured("sys", "usr", _SampleOut)

    # 3. Timeout raises GroqTimeoutError
    fake_client_to = MagicMock()
    fake_client_to.chat.completions.create = AsyncMock(side_effect=APITimeoutError(request=req))
    fake_client_to.close = AsyncMock()
    with patch.object(svc, "_build_client", return_value=fake_client_to):
        with pytest.raises(GroqTimeoutError):
            await svc.generate_structured("sys", "usr", _SampleOut)


@pytest.mark.asyncio
async def test_hindsight_retain_recall_reflect_and_isolation(db_session, monkeypatch):
    monkeypatch.setattr(settings, "HINDSIGHT_API_URL", "http://localhost:8888")
    monkeypatch.setattr(settings, "HINDSIGHT_BANK_ID_PREFIX", "creatoros")
    svc = HindsightMemoryService()

    stored_by_bank = {}

    class FakeHindsight:
        def create_bank(self, bank_id, **_kwargs):
            stored_by_bank.setdefault(bank_id, [])
            return SimpleNamespace(bank_id=bank_id)

        def retain(self, bank_id, content, **_kwargs):
            stored_by_bank.setdefault(bank_id, []).append(content)
            return SimpleNamespace(success=True, bank_id=bank_id, items_count=1, operation_id="op_123")

        def recall(self, bank_id, query, **_kwargs):
            items = stored_by_bank.get(bank_id, [])
            results = [
                SimpleNamespace(
                    id=f"mem_{idx}",
                    text=txt,
                    type="world",
                    context="creator_feedback",
                    entities=[],
                    tags=[],
                )
                for idx, txt in enumerate(items)
            ]
            return SimpleNamespace(results=results)

        def reflect(self, bank_id, query, **_kwargs):
            items = stored_by_bank.get(bank_id, [])
            return SimpleNamespace(
                text=f"Creator consistently prefers: {'; '.join(items)}",
                based_on={"world": items},
            )

        def close(self):
            pass

    # Seed user 1 & user 2 in DB for FK satisfaction
    from app.models.user import User
    from app.core.security import hash_password

    u1 = User(email="u1@test.com", full_name="U1", hashed_password=hash_password("Pass1234!"))
    u2 = User(email="u2@test.com", full_name="U2", hashed_password=hash_password("Pass1234!"))
    db_session.add_all([u1, u2])
    db_session.commit()
    db_session.refresh(u1)
    db_session.refresh(u2)

    with patch.object(svc, "_build_client", side_effect=lambda: FakeHindsight()):
        r1 = await svc.retain_memory(
            db=db_session,
            user_id=u1.id,
            content="User 1 prefers Telugu-English college AI examples.",
            context="feedback",
        )
        assert r1.hindsight_synced is True
        assert r1.bank_id == f"creatoros_user_{u1.id}"

        # Recall for user 1 returns user 1's fact
        rec1 = await svc.recall_memories(db=db_session, user_id=u1.id, query="language preference")
        assert rec1.hindsight_connected is True
        assert len(rec1.hindsight_memories) == 1
        assert "Telugu-English" in rec1.hindsight_memories[0].text

        # Recall for user 2 MUST NOT return user 1's memories (bank isolation)
        rec2 = await svc.recall_memories(db=db_session, user_id=u2.id, query="language preference")
        assert rec2.hindsight_connected is True
        assert len(rec2.hindsight_memories) == 0

        # Reflect for user 1 synthesizes memories
        ref1 = await svc.reflect_memories(db=db_session, user_id=u1.id, query="What style does creator prefer?")
        assert ref1.hindsight_synced is True
        assert "Telugu-English" in ref1.synthesis_text


@pytest.mark.asyncio
async def test_hindsight_honest_failure_handling_never_fakes_sync(db_session, monkeypatch):
    monkeypatch.setattr(settings, "HINDSIGHT_API_URL", "http://localhost:8888")
    svc = HindsightMemoryService()

    from app.models.user import User
    from app.core.security import hash_password

    u = User(email="offline@test.com", full_name="Offline User", hashed_password=hash_password("Pass1234!"))
    db_session.add(u)
    db_session.commit()
    db_session.refresh(u)

    failing_client = MagicMock()
    failing_client.create_bank.side_effect = ConnectionError("Connection refused")
    failing_client.recall.side_effect = ConnectionError("Connection refused")
    failing_client.close = MagicMock()

    with patch.object(svc, "_build_client", return_value=failing_client):
        ret = await svc.retain_memory(db=db_session, user_id=u.id, content="Prefer short hooks")
        assert ret.hindsight_synced is False
        assert ret.status == "unavailable"

        rec = await svc.recall_memories(db=db_session, user_id=u.id, query="hooks")
        assert rec.hindsight_connected is False
        assert rec.hindsight_memories == []


def test_before_after_memory_demo_endpoint_with_real_flow(client, monkeypatch):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "demo_mem@example.com", "full_name": "Kiran", "password": "Password1234!"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Without GEMINI_API_KEY and allow_preview_fallback=False, returns honest 503
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    err_res = client.post(
        "/api/v1/memory/before-after-demo",
        json={"allow_preview_fallback": False},
        headers=headers,
    )
    assert err_res.status_code == 503

    # With mocked Gemini + Hindsight, demonstrates full Session 1 -> Retain -> Recall -> Session 2 adaptation
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaFakeKeyForUnitTest123456")
    monkeypatch.setattr(settings, "HINDSIGHT_API_URL", "http://localhost:8888")

    call_count = {"n": 0}

    async def fake_generate_structured(**_kwargs):
        call_count["n"] += 1
        if call_count["n"] == 1:
            return SimpleNamespace(
                data=SimpleNamespace(
                    model_dump=lambda: {
                        "title": "Generic Enterprise AI Trends",
                        "hook": "Transformer architectures are evolving rapidly.",
                        "outline": ["Intro to transformers", "Enterprise adoption"],
                        "language_style": "Formal English",
                        "target_fit_reason": "Generic default",
                    }
                ),
                model_used="gemini-3.8-flash",
            )
        return SimpleNamespace(
            data=SimpleNamespace(
                model_dump=lambda: {
                    "title": "3 Free AI Tools Every BTech Student Needs (Telugu-English)",
                    "hook": "Bro, assignments kosam hours waste chestunnava? Ee 3 tools chudu!",
                    "outline": ["Campus problem hook", "Practical live demo", "Student CTA"],
                    "language_style": "Telugu-English",
                    "target_fit_reason": "Adapted to recalled student & Telugu-English directive",
                }
            ),
            model_used="gemini-3.8-flash",
        )

    with (
        patch("app.api.routes.memory.gemini_service.generate_structured", side_effect=fake_generate_structured),
        patch(
            "app.api.routes.memory.hindsight_service.retain_memory",
            new=AsyncMock(
                return_value=SimpleNamespace(
                    bank_id="creatoros_user_1",
                    hindsight_synced=True,
                    status="succeeded",
                    items_count=1,
                    operation_id="op_1",
                    error_message="",
                    event_id=1,
                )
            ),
        ),
        patch(
            "app.api.routes.memory.hindsight_service.recall_memories",
            new=AsyncMock(
                return_value=SimpleNamespace(
                    bank_id="creatoros_user_1",
                    hindsight_connected=True,
                    hindsight_memories=[
                        SimpleNamespace(
                            text="Creator feedback: I prefer Telugu-English explanations. Give practical examples for college students."
                        )
                    ],
                    relational_fallback_facts=[],
                    memory_used_summary="Personalized using 1 Hindsight memories: Telugu-English for college students",
                    error_message="",
                )
            ),
        ),
    ):
        res = client.post(
            "/api/v1/memory/before-after-demo",
            json={
                "topic_prompt": "Instagram Reel idea about AI tools",
                "feedback_text": "I prefer Telugu-English explanations for college students.",
            },
            headers=headers,
        )
        assert res.status_code == 200
        body = res.json()
        assert body["hindsight_retain_synced"] is True
        assert body["hindsight_recall_synced"] is True
        assert body["session_1_baseline"]["language_style"] == "Formal English"
        assert body["session_2_adapted"]["language_style"] == "Telugu-English"
        assert "Telugu-English" in body["memory_used_summary"]
