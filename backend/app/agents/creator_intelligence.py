import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, CreatorIntelligenceOutput


class CreatorIntelligenceAgent(BaseAgent):
    name = "CreatorIntelligenceAgent"
    role_summary = "Synthesizes creator identity, audience needs, and memory constraints."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        lang = ctx.language_override or ctx.creator_preferences.get("preferred_language", "English")
        tone = ctx.tone_override or ctx.creator_preferences.get("content_tone", "Practical & engaging")
        niche = ctx.creator_profile.get("niche", "General Content Creation")
        audience = ctx.creator_profile.get("target_audience", "Digital learners")
        avoid = ctx.creator_preferences.get("topics_to_avoid", [])

        system_prompt = (
            "You are the Creator Intelligence Agent in CreatorOS AI. "
            "Synthesize the creator's identity, audience, style, and hard constraints using BOTH their profile "
            "and recalled Hindsight memories. Pay strict attention to past feedback directives."
        )
        user_prompt = (
            f"Creator Profile: {json.dumps(ctx.creator_profile)}\n"
            f"Creator Preferences: {json.dumps(ctx.creator_preferences)}\n"
            f"Overrides -> Language: {lang}, Tone: {tone}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}\n\n"
            f"Current Creator Request: {ctx.request_text}"
        )

        def _fallback() -> CreatorIntelligenceOutput:
            return CreatorIntelligenceOutput(
                creator_profile_summary=f"{ctx.creator_profile.get('creator_name', 'Creator')} in {niche}",
                audience_description=f"{audience} (age {ctx.creator_profile.get('audience_age_range', '18-30')})",
                content_style=f"{tone} in {lang}",
                strategy_constraints=[
                    f"Write strictly in {lang}",
                    f"Maintain tone: {tone}",
                    *(f"Avoid: {t}" for t in avoid),
                ],
                confidence=0.82,
                supporting_evidence=[m.text[:140] for m in ctx.recalled_memories[:3]],
            )

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=CreatorIntelligenceOutput,
            next_recommended_action="Pass profile constraints to ResearchTrendAgent or ScriptWriterAgent.",
            fallback_builder=_fallback,
            temperature=0.25,
        )
