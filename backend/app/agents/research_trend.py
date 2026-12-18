import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, ResearchTrendOutput, TopicOpportunity


class ResearchTrendAgent(BaseAgent):
    name = "ResearchTrendAgent"
    role_summary = "Identifies high-relevance topic opportunities and content gaps."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        intel = ctx.prior_handoffs.get("CreatorIntelligenceAgent")
        intel_json = json.dumps(intel.structured_output) if intel else "{}"
        past_topics = ctx.extra_inputs.get("existing_titles", [])

        system_prompt = (
            "You are the Research & Trend Agent in CreatorOS AI. "
            "Propose 3 high-impact topic opportunities and content gaps tailored to the creator's audience and niche. "
            "HONESTY RULE: Do NOT claim live web search or fabricated real-time statistics. "
            "Set source_type='ai_generated_suggestions' on every opportunity and include an honest source_disclaimer."
        )
        user_prompt = (
            f"Creator Intelligence Summary: {intel_json}\n"
            f"Target Platforms: {ctx.target_platforms}\n"
            f"Previously Created / Rejected Topics (DO NOT REPEAT): {past_topics}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}\n\n"
            f"Creator Request: {ctx.request_text}"
        )

        def _fallback() -> ResearchTrendOutput:
            niche = ctx.creator_profile.get("niche", "AI & Productivity")
            lang = ctx.language_override or ctx.creator_preferences.get("preferred_language", "English")
            plat = ctx.target_platforms[0] if ctx.target_platforms else "Instagram"
            return ResearchTrendOutput(
                topic_opportunities=[
                    TopicOpportunity(
                        title=f"Practical {ctx.request_text[:55]} Workflow ({lang})",
                        angle="Step-by-step live walkthrough instead of abstract theory",
                        suggested_format=ctx.content_format,
                        target_platform=plat,
                        relevance_explanation=f"Aligned with {niche} audience preferences and recalled feedback.",
                        source_type="ai_generated_suggestions",
                    ),
                    TopicOpportunity(
                        title=f"3 Mistakes Beginners Make in {niche}",
                        angle="Before-and-after comparison with concrete fixes",
                        suggested_format="Short Carousel / Reel",
                        target_platform=plat,
                        relevance_explanation="High save-rate format tailored for learner pain points.",
                        source_type="ai_generated_suggestions",
                    ),
                ],
                content_gaps=["Lack of practical step-by-step beginner examples in creator's preferred language."],
            )

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=ResearchTrendOutput,
            next_recommended_action="Send topic opportunities to ContentStrategyAgent and ScriptWriterAgent.",
            fallback_builder=_fallback,
            temperature=0.5,
        )
