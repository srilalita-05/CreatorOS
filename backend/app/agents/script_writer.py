import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, ScriptWriterOutput


class ScriptWriterAgent(BaseAgent):
    name = "ScriptWriterAgent"
    role_summary = "Writes hooks, storytelling beats, scripts, and CTAs in the creator's exact voice."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        lang = ctx.language_override or ctx.creator_preferences.get("preferred_language", "English")
        tone = ctx.tone_override or ctx.creator_preferences.get("content_tone", "Practical & engaging")
        intel = ctx.prior_handoffs.get("CreatorIntelligenceAgent")
        research = ctx.prior_handoffs.get("ResearchTrendAgent")
        strategy = ctx.prior_handoffs.get("ContentStrategyAgent")

        system_prompt = (
            "You are the Script Writer Agent in CreatorOS AI. "
            f"Write an authentic, high-retention {ctx.content_format} script strictly in '{lang}' with tone '{tone}'. "
            "Follow all creator memory directives (e.g., if creator prefers bilingual code-switching like Telugu-English, "
            "practical examples for students, or avoiding overly technical jargon intros, reflect that clearly in the hook and script)."
        )
        user_prompt = (
            f"Creator Intelligence: {json.dumps(intel.structured_output if intel else {})}\n"
            f"Research Topics: {json.dumps(research.structured_output if research else {})}\n"
            f"Strategy: {json.dumps(strategy.structured_output if strategy else {})}\n"
            f"Recalled Creator Memories:\n{ctx.memory_context_block()}\n\n"
            f"Topic / Request: {ctx.request_text}\n"
            f"Preferred Video Length: {ctx.creator_preferences.get('preferred_video_length', '45-60 seconds')}"
        )

        def _fallback() -> ScriptWriterOutput:
            return ScriptWriterOutput(
                title=f"{ctx.request_text[:70]} ({lang})",
                opening_hook=f"[{lang} Hook] Stop scrolling if you want a faster, practical way to tackle {ctx.request_text[:45]}.",
                storytelling_sequence=[
                    "0-5s: Relatable real-world problem hook",
                    "5-30s: Practical 2-step demonstration with concrete example",
                    "30-45s: Quick takeaway + save/share CTA",
                ],
                main_script=(
                    f"[Intro - {tone}]\nHere is the practical breakdown on {ctx.request_text}.\n\n"
                    "[Step 1] Start with a concrete everyday example instead of abstract theory.\n"
                    "[Step 2] Apply one repeatable template your audience can copy today."
                ),
                practical_examples=["Live walkthrough showing input -> prompt/workflow -> tangible output"],
                call_to_action="Save this for later and comment 'TEMPLATE' if you want the checklist.",
                estimated_duration=ctx.creator_preferences.get("preferred_video_length", "45-60s"),
                language_used=lang,
            )

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=ScriptWriterOutput,
            next_recommended_action="Send script to PlatformAdaptationAgent and BrandVoiceAgent.",
            fallback_builder=_fallback,
            temperature=0.55,
            max_tokens=2400,
        )
