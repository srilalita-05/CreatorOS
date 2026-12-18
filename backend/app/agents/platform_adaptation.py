import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, PlatformAdaptationOutput, PlatformPackage


class PlatformAdaptationAgent(BaseAgent):
    name = "PlatformAdaptationAgent"
    role_summary = "Adapts one core concept into distinct platform-native formats."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        script_ho = ctx.prior_handoffs.get("ScriptWriterAgent")
        lang = ctx.language_override or ctx.creator_preferences.get("preferred_language", "English")
        platforms = ctx.target_platforms or ["YouTube", "Instagram", "LinkedIn", "X"]

        system_prompt = (
            "You are the Platform Adaptation Agent in CreatorOS AI. "
            "Transform the core idea/script into genuinely distinct platform-native packages for EACH requested platform: "
            f"{', '.join(platforms)}. "
            "CRITICAL: Never copy-paste the same text across platforms. Tailor structure, length, hook style, CTA, and hashtags "
            "specifically for each platform (e.g., YouTube chapters/outline, Instagram punchy Reel caption, LinkedIn narrative post, "
            "X concise thread, Facebook community question)."
        )
        user_prompt = (
            f"Core Topic / Request: {ctx.request_text}\n"
            f"Preferred Language: {lang}\n"
            f"Target Platforms: {platforms}\n"
            f"Draft Script Context: {json.dumps(script_ho.structured_output if script_ho else {})}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}"
        )

        def _fallback() -> PlatformAdaptationOutput:
            pkgs = []
            for p in platforms:
                pl = p.lower()
                if "youtube" in pl:
                    pkgs.append(
                        PlatformPackage(
                            platform=p,
                            format="8-10 min Deep-Dive Video Outline",
                            hook=f"Why most people get {ctx.request_text[:40]} wrong — and the practical fix",
                            caption_or_post="Chapters:\n0:00 Problem\n1:30 Practical Demo\n5:00 Common Mistakes\n7:30 Action Plan",
                            length_guidance="8-10 minutes",
                            cta="Subscribe for weekly practical breakdowns.",
                            hashtags=["#YouTubeCreator", "#AIWorkflows"],
                        )
                    )
                elif "linkedin" in pl:
                    pkgs.append(
                        PlatformPackage(
                            platform=p,
                            format="Structured Thought-Leadership Post",
                            hook=f"I tested a simpler workflow for {ctx.request_text[:45]}. Here is the exact playbook:",
                            caption_or_post="1. Define the concrete outcome.\n2. Replace jargon with a repeatable checklist.\n3. Measure saves and real outcomes.",
                            length_guidance="150-220 words",
                            cta="How is your team approaching this? Share below.",
                            hashtags=["#Productivity", "#CreatorEconomy"],
                        )
                    )
                elif pl == "x" or "twitter" in pl:
                    pkgs.append(
                        PlatformPackage(
                            platform=p,
                            format="5-Post Thread",
                            hook=f"Stop overcomplicating {ctx.request_text[:40]}. A 5-step practical thread:",
                            caption_or_post="1/ The problem\n2/ The 10-minute workflow\n3/ Real example\n4/ Pitfall to avoid\n5/ Recap",
                            length_guidance="5 posts < 260 chars each",
                            cta="Bookmark this thread & repost post 1.",
                            hashtags=[],
                        )
                    )
                else:
                    pkgs.append(
                        PlatformPackage(
                            platform=p,
                            format="Short-Form Reel / Social Post",
                            hook=f"[{lang}] Quick hack for {ctx.request_text[:45]}!",
                            caption_or_post=f"Save this step-by-step walkthrough tailored for {ctx.creator_profile.get('target_audience', 'your audience')}.",
                            length_guidance="45-60 seconds",
                            cta="Comment 'GUIDE' and save for later.",
                            hashtags=["#CreatorOS", "#LearnPractical"],
                        )
                    )
            return PlatformAdaptationOutput(core_topic=ctx.request_text, packages=pkgs)

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=PlatformAdaptationOutput,
            next_recommended_action="Run BrandVoiceAgent to validate tone and consistency across all outputs.",
            fallback_builder=_fallback,
            temperature=0.5,
            max_tokens=2600,
        )
