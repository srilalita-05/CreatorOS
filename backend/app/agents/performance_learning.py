import json

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import AgentHandoff, PerformanceLearningOutput


class PerformanceLearningAgent(BaseAgent):
    name = "PerformanceLearningAgent"
    role_summary = "Synthesizes creator feedback and analytics into durable strategic lessons."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        feedback_items = ctx.extra_inputs.get("feedback_items", [])
        analytics_items = ctx.extra_inputs.get("analytics_items", [])
        has_demo_only = any(a.get("is_sample_demo", False) for a in analytics_items) and not any(
            not a.get("is_sample_demo", True) for a in analytics_items
        )

        system_prompt = (
            "You are the Performance Learning Agent in CreatorOS AI. "
            "Analyze creator feedback ratings/comments and available performance metrics. "
            "HONESTY RULE: Never claim statistical causation from small sample sizes or demo data. "
            "Explicitly state in data_caveat whether analytics include sample demo records, and distill one clear, "
            "durable_memory_lesson suitable for Hindsight retention."
        )
        user_prompt = (
            f"Feedback History: {json.dumps(feedback_items)}\n"
            f"Analytics Records: {json.dumps(analytics_items)}\n"
            f"Recalled Memories:\n{ctx.memory_context_block()}\n\n"
            f"Goal / Question: {ctx.request_text}"
        )

        def _fallback() -> PerformanceLearningOutput:
            directives = [f.get("directive_text") or f.get("what_to_improve") for f in feedback_items if f]
            directives = [d for d in directives if d]
            return PerformanceLearningOutput(
                what_works=[
                    f.get("what_worked") for f in feedback_items if f.get("what_worked")
                ] or ["Practical step-by-step hooks tailored to creator's primary audience."],
                needs_improvement=directives or ["Reduce generic theory and strengthen opening 3-second clarity."],
                possible_explanations=[
                    "Audience saves and retention correlate with concrete examples in the creator's natural language."
                ],
                suggested_experiments=[
                    "A/B test a bilingual relatable hook vs a direct problem statement hook across 3 posts."
                ],
                future_strategy_changes=[
                    "Prioritize short, practical walkthroughs aligned with recent feedback directives."
                ],
                durable_memory_lesson=(
                    directives[0]
                    if directives
                    else "Creator performs best with concise, practical, audience-specific hooks."
                ),
                data_caveat=(
                    "Includes labeled sample demo analytics; insights are directional hypotheses rather than proven causal proof."
                    if has_demo_only
                    else "Based on available creator feedback and saved analytics records; small sample sizes limit causal claims."
                ),
            )

        return await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=PerformanceLearningOutput,
            next_recommended_action="Retain durable_memory_lesson into Hindsight bank and update ContentStrategyAgent.",
            fallback_builder=_fallback,
            temperature=0.3,
        )
