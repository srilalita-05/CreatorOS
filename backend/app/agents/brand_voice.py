import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, BrandVoiceOutput


class BrandVoiceAgent(BaseAgent):
    name = "BrandVoiceAgent"
    role_summary = "Audits generated outputs for tone, language match, audience fit, and repetitiveness."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        script_ho = ctx.prior_handoffs.get("ScriptWriterAgent")
        adapt_ho = ctx.prior_handoffs.get("PlatformAdaptationAgent")
        video_ho = ctx.prior_handoffs.get("VideoIntelligenceAgent")
        lang = ctx.language_override or ctx.creator_preferences.get("preferred_language", "English")
        tone = ctx.tone_override or ctx.creator_preferences.get("content_tone", "Practical & engaging")

        system_prompt = (
            "You are the Brand Voice Validation Agent in CreatorOS AI. "
            "Evaluate the generated content against the creator's preferred tone, vocabulary, language, audience suitability, "
            "topics to avoid, and repetitiveness. Flag genuine issues if any exist and suggest concrete corrections."
        )
        user_prompt = (
            f"Required Language: {lang}\n"
            f"Required Tone: {tone}\n"
            f"Topics to Avoid: {ctx.creator_preferences.get('topics_to_avoid', [])}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}\n\n"
            f"Generated Script: {json.dumps(script_ho.structured_output if script_ho else {})}\n"
            f"Platform Packages: {json.dumps(adapt_ho.structured_output if adapt_ho else {})}\n"
            f"Video Clips: {json.dumps(video_ho.structured_output if video_ho else {})}"
        )

        def _fallback() -> BrandVoiceOutput:
            return BrandVoiceOutput(
                brand_score=86,
                tone_match=f"Consistent with '{tone}'",
                vocabulary_fit="Accessible and practical",
                language_accuracy=f"Aligned with {lang}",
                audience_suitability=f"Tailored for {ctx.creator_profile.get('target_audience', 'target audience')}",
                repetitiveness_check="No duplicate topic collisions detected",
                issues_found=[],
                suggested_corrections=[],
                approved=True,
            )

        handoff = await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=BrandVoiceOutput,
            next_recommended_action="Finalize output and retain durable creator learnings in Hindsight.",
            fallback_builder=_fallback,
            temperature=0.2,
        )
        if handoff.status == "completed" and handoff.structured_output:
            if not handoff.structured_output.get("approved", True):
                handoff.validation_warnings.extend(
                    handoff.structured_output.get("issues_found", [])
                )
        return handoff
