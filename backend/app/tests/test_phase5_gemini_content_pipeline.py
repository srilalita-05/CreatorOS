import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from google.genai import errors as genai_errors
import pytest
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging_utils import SecretRedactingFilter
from app.llm.gemini_client import (
    GeminiAuthError,
    GeminiMalformedOutputError,
    GeminiModelNotFoundError,
    GeminiRateLimitError,
    GeminiService,
    GeminiTimeoutError,
)
from app.memory.hindsight_service import sanitize_memory_text


class _DemoSchema(BaseModel):
    title: str
    hook: str


def test_gemini_secret_redaction_and_memory_sanitization():
    filt = SecretRedactingFilter(secrets=["AIzaMyRealGeminiSecretKey12345"])
    scrubbed = filt._scrub("Error calling Gemini with key AIzaMyRealGeminiSecretKey12345")
    assert "AIzaMyRealGeminiSecretKey12345" not in scrubbed

    mem_clean = sanitize_memory_text("Never store AIzaAnotherGeminiKey9999 in memory, keep Telugu-English")
    assert "AIzaAnotherGeminiKey9999" not in mem_clean
    assert "Telugu-English" in mem_clean


@pytest.mark.asyncio
async def test_gemini_service_model_validation_and_structured_output(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaUnitTestKey123456789")
    monkeypatch.setattr(settings, "GEMINI_MODEL", "gemini-3.8-flash")
    svc = GeminiService()

    async def fake_model_pager():
        yield SimpleNamespace(name="models/gemini-3.8-flash", supported_actions=["generateContent"])
        yield SimpleNamespace(name="models/gemini-embedding-001", supported_actions=["embedContent"])

    fake_response = SimpleNamespace(
        parsed=_DemoSchema(title="AI Study Guide", hook="Save 2 hours before viva!"),
        text='{"title": "AI Study Guide", "hook": "Save 2 hours before viva!"}',
        model_version="gemini-3.8-flash",
        usage_metadata=SimpleNamespace(
            prompt_token_count=45,
            candidates_token_count=25,
            total_token_count=70,
        ),
    )

    fake_client = MagicMock()
    fake_client.aio.models.list = AsyncMock(return_value=fake_model_pager())
    fake_client.aio.models.generate_content = AsyncMock(return_value=fake_response)
    fake_client.aio.aclose = AsyncMock()
    fake_client.close = MagicMock()

    with patch.object(svc, "_build_client", return_value=fake_client):
        check = await svc.validate_configured_model()
        assert check["configured"] is True
        assert check["model_available"] is True
        assert "gemini-3.8-flash" in check["available_models"]

        res = await svc.generate_structured("system", "user", _DemoSchema)
        assert res.data.title == "AI Study Guide"
        assert res.model_used == "gemini-3.8-flash"
        assert res.total_tokens == 70


@pytest.mark.asyncio
async def test_gemini_service_error_mapping(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaUnitTestKey123456789")
    monkeypatch.setattr(settings, "GEMINI_MODEL", "gemini-3.8-flash")
    monkeypatch.setattr(settings, "GEMINI_MAX_RETRIES", 1)
    svc = GeminiService()

    def _make_client(side_effect=None, return_value=None):
        c = MagicMock()
        c.aio.models.generate_content = AsyncMock(side_effect=side_effect, return_value=return_value)
        c.aio.aclose = AsyncMock()
        c.close = MagicMock()
        return c

    # 1. Invalid JSON / empty response -> GeminiMalformedOutputError (502)
    bad_resp = SimpleNamespace(parsed=None, text="not-json", usage_metadata=None, model_version="gemini-3.8-flash")
    with patch.object(svc, "_build_client", return_value=_make_client(return_value=bad_resp)):
        with pytest.raises(GeminiMalformedOutputError) as exc_info:
            await svc.generate_structured("s", "u", _DemoSchema)
        assert exc_info.value.status_code == 502

    # 2. Auth failure 401 -> GeminiAuthError (401)
    err_401 = genai_errors.ClientError(401, {"error": {"message": "API key not valid"}})
    with patch.object(svc, "_build_client", return_value=_make_client(side_effect=err_401)):
        with pytest.raises(GeminiAuthError) as exc_info:
            await svc.generate_structured("s", "u", _DemoSchema)
        assert exc_info.value.status_code == 401

    # 3. Model not found 404 -> GeminiModelNotFoundError (404)
    err_404 = genai_errors.ClientError(404, {"error": {"message": "Model not found"}})
    with patch.object(svc, "_build_client", return_value=_make_client(side_effect=err_404)):
        with pytest.raises(GeminiModelNotFoundError) as exc_info:
            await svc.generate_structured("s", "u", _DemoSchema)
        assert exc_info.value.status_code == 404

    # 4. Rate limit 429 -> GeminiRateLimitError (429)
    err_429 = genai_errors.ClientError(429, {"error": {"message": "Quota exceeded"}})
    with patch.object(svc, "_build_client", return_value=_make_client(side_effect=err_429)):
        with pytest.raises(GeminiRateLimitError) as exc_info:
            await svc.generate_structured("s", "u", _DemoSchema)
        assert exc_info.value.status_code == 429

    # 5. Timeout -> GeminiTimeoutError (504)
    with patch.object(svc, "_build_client", return_value=_make_client(side_effect=asyncio.TimeoutError())):
        with pytest.raises(GeminiTimeoutError) as exc_info:
            await svc.generate_structured("s", "u", _DemoSchema)
        assert exc_info.value.status_code == 504


def test_content_generate_preserves_http_status_and_memory_adaptation(client, monkeypatch):
    # Register + Login + Onboard
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "gem_creator@example.com", "full_name": "Kiran", "password": "Password1234!"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    client.put(
        "/api/v1/onboarding",
        headers=headers,
        json={
            "creator_name": "TechWithKiran",
            "niche": "AI Tools for Students",
            "sub_niches": ["Exam Prep"],
            "target_audience": "Indian engineering students",
            "audience_age_range": "18-24",
            "preferred_language": "Telugu-English",
            "secondary_languages": ["English"],
            "content_tone": "Practical, energetic, zero-jargon",
            "preferred_formats": ["Short Reels"],
            "main_platforms": ["Instagram", "LinkedIn"],
            "posting_frequency": "4x per week",
            "growth_goals": ["Grow student community"],
            "experience_level": "intermediate",
            "topics_to_avoid": ["Crypto speculation"],
            "inspiration_accounts": [],
            "preferred_video_length": "45-60s",
            "bio_summary": "Practical AI workflows",
            "social_handles": [],
        },
    )

    # 1. Missing GEMINI_API_KEY returns 503 with clear error (not 502)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    missing_res = client.post(
        "/api/v1/content/generate",
        headers=headers,
        json={"topic": "AI tools for lab viva", "platforms": ["Instagram"]},
    )
    assert missing_res.status_code == 503
    assert "GEMINI_API_KEY" in missing_res.json()["detail"]

    # 2. Upstream 404/429 error propagates 404/429 cleanly instead of collapsing to 502
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaUnitTestKey123456789")
    with patch(
        "app.agents.base.gemini_service.generate_structured",
        side_effect=GeminiModelNotFoundError("bad-model", "Not found"),
    ):
        err_404 = client.post(
            "/api/v1/content/generate",
            headers=headers,
            json={"topic": "AI tools for lab viva", "platforms": ["Instagram"]},
        )
        assert err_404.status_code == 404

    # 3. End-to-end: Hindsight Recall -> Gemini ScriptWriter -> Feedback Retain -> Next Session Recall
    recalled_store = ["Creator prefers Telugu-English explanations."]

    async def fake_recall(**_kwargs):
        return SimpleNamespace(
            bank_id="creatoros_user_1",
            hindsight_connected=True,
            hindsight_memories=[
                SimpleNamespace(
                    memory_id=f"m_{i}",
                    text=t,
                    memory_type="world",
                    memory_kind="stored_fact",
                    context="feedback",
                    entities=[],
                    tags=[],
                    source="hindsight",
                )
                for i, t in enumerate(recalled_store)
            ],
            relational_fallback_facts=[],
            memory_used_summary=f"Personalized using {len(recalled_store)} Hindsight memories: {recalled_store[-1]}",
            error_message="",
        )

    async def fake_retain(**kwargs):
        recalled_store.append(kwargs["content"])
        return SimpleNamespace(
            bank_id="creatoros_user_1",
            hindsight_synced=True,
            status="succeeded",
            items_count=1,
            operation_id="op_gem",
            error_message="",
            event_id=99,
        )

    async def fake_gemini_gen(*, system_prompt, user_prompt, response_model, **_kwargs):
        name = response_model.__name__
        if name == "CreatorIntelligenceOutput":
            data = response_model(
                creator_profile_summary="TechWithKiran in AI Tools for Students",
                audience_description="Engineering students",
                content_style="Telugu-English practical",
                strategy_constraints=["Use Telugu-English"],
                confidence=0.9,
                supporting_evidence=recalled_store,
            )
        elif name == "ScriptWriterOutput":
            has_example_directive = "practical college lab example" in user_prompt.lower()
            data = response_model(
                title="AI Viva Prep Script" + (" (Lab Demo Edition)" if has_example_directive else ""),
                opening_hook=(
                    "Bro, lab viva lo immediate practical demo chupinchala?"
                    if has_example_directive
                    else "Bro, viva prep kosam ee AI prompt try chey!"
                ),
                storytelling_sequence=["Hook", "Demo", "CTA"],
                main_script="Step-by-step script tailored to student feedback.",
                practical_examples=["Lab viva PDF to 10 flashcards"],
                call_to_action="Comment VIVA",
                estimated_duration="50s",
                language_used="Telugu-English",
            )
        elif name == "PlatformAdaptationOutput":
            data = response_model(
                core_topic="AI Viva Prep",
                packages=[
                    {
                        "platform": "Instagram",
                        "format": "Reel",
                        "hook": "Bro, viva prep quick hack!",
                        "caption_or_post": "Save this Reel.",
                        "length_guidance": "50s",
                        "cta": "Comment VIVA",
                        "hashtags": ["#TeluguTech"],
                    },
                    {
                        "platform": "LinkedIn",
                        "format": "Post",
                        "hook": "How students structure exam prep with AI",
                        "caption_or_post": "Practical 3-step student workflow.",
                        "length_guidance": "150 words",
                        "cta": "Share thoughts",
                        "hashtags": ["#EdTech"],
                    },
                ],
            )
        elif name == "BrandVoiceOutput":
            data = response_model(
                brand_score=93,
                tone_match="Aligned",
                vocabulary_fit="Simple",
                language_accuracy="Telugu-English",
                audience_suitability="High",
                repetitiveness_check="Fresh",
                issues_found=[],
                suggested_corrections=[],
                approved=True,
            )
        elif name == "ResearchTrendOutput":
            data = response_model(
                topic_opportunities=[
                    {
                        "title": "3 AI Prompts for Semester Revision",
                        "angle": "Practical campus demo",
                        "suggested_format": "Reel",
                        "target_platform": "Instagram",
                        "relevance_explanation": "Fits student exam season",
                        "source_type": "ai_generated_suggestions",
                    }
                ],
                content_gaps=["Short Telugu-English exam prep workflows"],
            )
        elif name == "ContentStrategyOutput":
            data = response_model(
                content_pillars=["Student AI"],
                weekly_themes=["Exam Prep"],
                platform_priorities=["Instagram"],
                recommended_formats=["Reel"],
                posting_frequency="4x per week",
                calendar_suggestions=["Tue/Thu"],
                anti_repetition_notes=["Checked"],
            )
        else:
            data = response_model(revised_text="Bro, updated Telugu-English hook!", rationale="Sharper hook")

        return SimpleNamespace(
            data=data,
            model_used="gemini-3.8-flash",
            latency_ms=110,
            prompt_tokens=80,
            completion_tokens=60,
            total_tokens=140,
        )

    with (
        patch("app.workflows.orchestrator.hindsight_service.recall_memories", side_effect=fake_recall),
        patch("app.workflows.orchestrator.hindsight_service.retain_memory", side_effect=fake_retain),
        patch("app.api.routes.content.hindsight_service.retain_memory", side_effect=fake_retain),
        patch("app.api.routes.content.hindsight_service.recall_memories", side_effect=fake_recall),
        patch("app.agents.base.gemini_service.generate_structured", side_effect=fake_gemini_gen),
        patch("app.api.routes.content.gemini_service.generate_structured", side_effect=fake_gemini_gen),
    ):
        gen1 = client.post(
            "/api/v1/content/generate",
            headers=headers,
            json={"topic": "AI tools for lab viva", "platforms": ["Instagram", "LinkedIn"]},
        )
        assert gen1.status_code == 200
        body1 = gen1.json()
        assert body1["items"][0]["generation_source"] == "gemini_llm"
        assert "Telugu-English" in body1["items"][0]["memory_used_summary"]
        item_id = body1["items"][0]["id"]

        # Ideas endpoint works with Gemini + Hindsight
        ideas_res = client.post(
            "/api/v1/content/ideas/generate",
            headers=headers,
            json={"topic_focus": "Exam prep AI", "platforms": ["Instagram"]},
        )
        assert ideas_res.status_code == 200
        assert len(ideas_res.json()["ideas"]) == 1

        # Regenerate section uses Gemini
        regen_res = client.post(
            f"/api/v1/content/{item_id}/regenerate-section",
            headers=headers,
            json={"section": "hook", "instruction": "Make hook punchier"},
        )
        assert regen_res.status_code == 200
        assert "updated Telugu-English hook" in regen_res.json()["hook"]

        # Submit creator feedback -> stored in Hindsight
        fb_res = client.post(
            f"/api/v1/content/{item_id}/feedback",
            headers=headers,
            json={
                "rating": 5,
                "verdict": "accepted",
                "directive_text": "Always include a practical college lab example in the hook",
            },
        )
        assert fb_res.status_code == 200
        assert fb_res.json()["retained_in_memory"] is True

        # Second generation recalls retained feedback and adapts output!
        gen2 = client.post(
            "/api/v1/content/generate",
            headers=headers,
            json={"topic": "AI tools for lab viva part 2", "platforms": ["Instagram"]},
        )
        assert gen2.status_code == 200
        assert "Lab Demo Edition" in gen2.json()["items"][0]["title"]

        # Dashboard reflects gemini integration & tokens
        dash = client.get("/api/v1/dashboard", headers=headers)
        assert dash.status_code == 200
        assert dash.json()["integrations"]["gemini_configured"] is True
        assert dash.json()["integrations"]["gemini_model"] == settings.GEMINI_MODEL
        assert dash.json()["usage_summary"]["tokens_used"] > 0
