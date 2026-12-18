from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from app.core.config import settings
from app.llm.gemini_client import GeminiTimeoutError


def _register_and_onboard(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Test Creator", "password": "Password1234!"},
    )
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    client.put(
        "/api/v1/onboarding",
        headers=headers,
        json={
            "creator_name": "KiranAI",
            "niche": "AI Tools for Students",
            "sub_niches": ["Coding"],
            "target_audience": "Engineering students",
            "audience_age_range": "18-24",
            "preferred_language": "Telugu-English",
            "secondary_languages": ["English"],
            "content_tone": "Practical & energetic",
            "preferred_formats": ["Short Reels"],
            "main_platforms": ["Instagram", "YouTube", "LinkedIn"],
            "posting_frequency": "3x per week",
            "growth_goals": ["Grow audience"],
            "experience_level": "intermediate",
            "topics_to_avoid": ["Crypto"],
            "inspiration_accounts": [],
            "preferred_video_length": "45-60s",
            "bio_summary": "Practical AI",
            "social_handles": [],
        },
    )
    return headers


def test_agent_catalog_and_orchestration_selection_and_handoffs(client, monkeypatch):
    headers = _register_and_onboard(client, "orch1@example.com")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaFakeKeyForUnitTest123456")

    async def fake_generate_structured(*, system_prompt, user_prompt, response_model, **_kwargs):
        name = response_model.__name__
        if name == "CreatorIntelligenceOutput":
            assert "Telugu-English" in user_prompt
            data = response_model(
                creator_profile_summary="KiranAI in AI Tools for Students",
                audience_description="Engineering students",
                content_style="Practical Telugu-English",
                strategy_constraints=["Use Telugu-English", "Avoid Crypto"],
                confidence=0.92,
                supporting_evidence=["Onboarding profile"],
            )
        elif name == "ResearchTrendOutput":
            data = response_model(
                topic_opportunities=[
                    {
                        "title": "3 AI Prompts for Lab Viva Prep",
                        "angle": "Campus practical demo",
                        "suggested_format": "Reel",
                        "target_platform": "Instagram",
                        "relevance_explanation": "Directly solves student exam anxiety",
                        "source_type": "ai_generated_suggestions",
                    }
                ],
                content_gaps=["Few Telugu-English coding demos"],
            )
        elif name == "ContentStrategyOutput":
            data = response_model(
                content_pillars=["Student Productivity"],
                weekly_themes=["Exam Prep AI"],
                platform_priorities=["Instagram", "YouTube"],
                recommended_formats=["Reel"],
                posting_frequency="3x per week",
                calendar_suggestions=["Mon/Wed/Fri"],
                anti_repetition_notes=["Checked prior history"],
            )
        elif name == "ScriptWriterOutput":
            data = response_model(
                title="3 AI Prompts for Lab Viva Prep",
                opening_hook="Lab viva ki bayapadutunnava? Ee 3 AI prompts try chey!",
                storytelling_sequence=["Hook", "Demo", "CTA"],
                main_script="Full Telugu-English script...",
                practical_examples=["Upload lab manual PDF"],
                call_to_action="Comment VIVA",
                estimated_duration="50s",
                language_used="Telugu-English",
            )
        elif name == "PlatformAdaptationOutput":
            data = response_model(
                core_topic="3 AI Prompts for Lab Viva Prep",
                packages=[
                    {
                        "platform": "Instagram",
                        "format": "Reel",
                        "hook": "Lab viva ki bayapadutunnava?",
                        "caption_or_post": "Save this before finals.",
                        "length_guidance": "50s",
                        "cta": "Comment VIVA",
                        "hashtags": ["#TeluguTech"],
                    },
                    {
                        "platform": "LinkedIn",
                        "format": "Carousel Post",
                        "hook": "How engineering students can use AI responsibly for viva prep",
                        "caption_or_post": "Structured breakdown for learners.",
                        "length_guidance": "180 words",
                        "cta": "Share with juniors",
                        "hashtags": ["#EdTech"],
                    },
                ],
            )
        elif name == "BrandVoiceOutput":
            data = response_model(
                brand_score=91,
                tone_match="Great",
                vocabulary_fit="Accessible",
                language_accuracy="Telugu-English verified",
                audience_suitability="High",
                repetitiveness_check="Novel",
                issues_found=[],
                suggested_corrections=[],
                approved=True,
            )
        else:
            raise AssertionError(f"Unexpected response_model {name}")

        return SimpleNamespace(
            data=data,
            model_used="gemini-3.8-flash",
            latency_ms=120,
            prompt_tokens=100,
            completion_tokens=80,
            total_tokens=180,
        )

    with (
        patch("app.agents.base.gemini_service.generate_structured", side_effect=fake_generate_structured),
        patch(
            "app.workflows.orchestrator.hindsight_service.recall_memories",
            new=AsyncMock(
                return_value=SimpleNamespace(
                    bank_id="creatoros_user_1",
                    hindsight_connected=True,
                    hindsight_memories=[
                        SimpleNamespace(
                            memory_id="m1",
                            text="Creator prefers Telugu-English for college students",
                            memory_type="world",
                            memory_kind="stored_fact",
                            context="feedback",
                            entities=[],
                            tags=[],
                            source="hindsight",
                        )
                    ],
                    relational_fallback_facts=[],
                    memory_used_summary="Personalized using 1 Hindsight memories",
                )
            ),
        ),
        patch(
            "app.workflows.orchestrator.hindsight_service.reflect_memories",
            new=AsyncMock(
                return_value=SimpleNamespace(
                    bank_id="creatoros_user_1",
                    hindsight_synced=True,
                    synthesis_text="Consistent Telugu-English student focus",
                    based_on_facts=[],
                    error_message="",
                )
            ),
        ),
        patch(
            "app.workflows.orchestrator.hindsight_service.retain_memory",
            new=AsyncMock(
                return_value=SimpleNamespace(
                    bank_id="creatoros_user_1",
                    hindsight_synced=True,
                    status="succeeded",
                )
            ),
        ),
    ):
        # 1. Idea discovery selects 3 agents only
        idea_res = client.post(
            "/api/v1/agents/orchestrate",
            headers=headers,
            json={
                "workflow_type": "idea_discovery",
                "request_text": "Suggest student AI topics for this week",
                "target_platforms": ["Instagram", "LinkedIn"],
            },
        )
        assert idea_res.status_code == 200
        idea_run = idea_res.json()
        assert idea_run["status"] == "completed"
        assert idea_run["selected_agents"] == [
            "CreatorIntelligenceAgent",
            "ResearchTrendAgent",
            "ContentStrategyAgent",
        ]
        assert len(idea_run["messages"]) == 3

        # 2. Full pipeline runs all 6 agents and passes handoffs
        full_res = client.post(
            "/api/v1/agents/orchestrate",
            headers=headers,
            json={
                "workflow_type": "full_autonomous_pipeline",
                "request_text": "AI prompts for lab viva prep",
                "target_platforms": ["Instagram", "LinkedIn"],
            },
        )
        assert full_res.status_code == 200
        full_run = full_res.json()
        assert len(full_run["messages"]) == 6
        assert "ScriptWriterAgent" in full_run["final_output_json"]
        assert "PlatformAdaptationAgent" in full_run["final_output_json"]
        assert full_run["messages"][0]["evidence_refs"] == ["m1"]

    # User isolation on /agents/runs
    headers2 = _register_and_onboard(client, "orch2@example.com")
    runs_u2 = client.get("/api/v1/agents/runs", headers=headers2)
    assert runs_u2.status_code == 200
    assert len(runs_u2.json()) == 0
    assert client.get(f"/api/v1/agents/runs/{full_run['id']}", headers=headers2).status_code == 404


def test_orchestrator_records_workflow_failures_honestly(client, monkeypatch):
    headers = _register_and_onboard(client, "orch_fail@example.com")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaFakeKeyForUnitTest123456")

    with patch(
        "app.agents.base.gemini_service.generate_structured",
        side_effect=GeminiTimeoutError("Gemini API request timed out."),
    ):
        res = client.post(
            "/api/v1/agents/orchestrate",
            headers=headers,
            json={
                "workflow_type": "script_generation",
                "request_text": "Write a Reel script on Git workflows",
            },
        )
        assert res.status_code == 504
        detail = res.json()["detail"]
        assert "timed out" in detail["message"].lower()
        run_id = detail["agent_run_id"]

    # Inspect saved failed run in execution history
    saved = client.get(f"/api/v1/agents/runs/{run_id}", headers=headers)
    assert saved.status_code == 200
    body = saved.json()
    assert body["status"] == "failed"
    assert len(body["messages"]) == 1
    assert body["messages"][0]["status"] == "failed"
