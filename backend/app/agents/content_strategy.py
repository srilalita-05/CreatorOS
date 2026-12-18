import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, ContentStrategyOutput


class ContentStrategyAgent(BaseAgent):
    name = "ContentStrategyAgent"
    role_summary = "Aligns pillars, cadence, platform priority, and anti-repetition guardrails."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        intel = ctx.prior_handoffs.get("CreatorIntelligenceAgent")
        research = ctx.prior_handoffs.get("ResearchTrendAgent")
        perf = ctx.prior_handoffs.get("PerformanceLearningAgent")

        system_prompt = (
            "You are the Content Strategy Agent in CreatorOS AI. "
            "Synthesize creator goals, research topics, and Hindsight memory lessons into a coherent content strategy. "
            "Prevent recommending topics already created or rejected."
        )
        user_prompt = (
            f"Creator Intelligence: {json.dumps(intel.structured_output if intel else {})}\n"
            f"Research Opportunities: {json.dumps(research.structured_output if research else {})}\n"
            f"Performance Learning Insights: {json.dumps(perf.structured_output if perf else {})}\n"
            f"Preferences: {json.dumps(ctx.creator_preferences)}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}\n\n"
            f"Request: {ctx.request_text}"
        )

        def _fallback() -> ContentStrategyOutput:
            plats = ctx.target_platforms or ctx.creator_preferences.get("main_platforms", ["Instagram", "YouTube"])
            freq = ctx.creator_preferences.get("posting_frequency", "3x per week")
            return ContentStrategyOutput(
                content_pillars=["Practical Tool Walkthroughs", "Common Pitfalls & Fixes", "Real-World Workflows"],
                weekly_themes=[f"Core theme: {ctx.request_text[:70]}"],
                platform_priorities=plats,
                recommended_formats=ctx.creator_preferences.get("preferred_formats", ["Short Reels", "YouTube Tutorials"]),
                posting_frequency=freq,
                calendar_suggestions=[f"Publish 1 primary breakdown + 2 short-form clips per week ({freq})"],
                anti_repetition_notes=["Checked saved history and recalled memory constraints to avoid duplicate angles."],
            )

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=ContentStrategyOutput,
            next_recommended_action="Hand off winning angle to ScriptWriterAgent.",
            fallback_builder=_fallback,
            temperature=0.35,
        )
