# CreatorOS AI — Multi-Agent Workflow Specification

## 1. Orchestration Philosophy

CreatorOS AI uses a **state-machine Creator Orchestrator** (`app/workflows/orchestrator.py`) rather than eight disconnected chatbots. Each workflow selects only the agents needed for the creator's goal, passes validated Pydantic JSON handoffs between steps, tracks workflow states (`pending`, `running`, `completed`, `failed`, `needs_review`), records step latencies, and ties every generation back to Hindsight `recall`/`reflect` and `retain`.

## 2. Dynamic Execution Graph

```text
Creator Request
  → Creator Orchestrator (classifies intent & creates AgentRun)
  → Hindsight Recall / Reflect (fetches creator preferences, rejected topics, feedback lessons)
  → Selected Specialized Agents (structured JSON handoffs):
      1. Creator Intelligence Agent  (profile synthesis & strategy constraints)
      2. Research & Trend Agent      (topic opportunities & content gaps — labeled AI-suggested if no live source)
      3. Content Strategy Agent      (pillars, cadence, anti-repetition guard via memory)
      4. Script Writer Agent         (hooks, storytelling script, CTA in creator's tone/language)
      5. Platform Adaptation Agent   (tailored YouTube, Instagram, LinkedIn, X, Facebook formats)
      6. Brand Voice Agent           (evaluates tone, language, repetitiveness; suggests fixes)
      7. Video Intelligence Agent    (analyzes real timestamped transcript segments -> clip opportunities)
      8. Performance Learning Agent  (synthesizes ratings, feedback, & analytics -> durable lessons)
  → Validation & Needs-Review Gate (flags missing inputs or brand-voice warnings)
  → Final Output + Memory Attribution ("Memory used" badge)
  → Hindsight Retain (stores durable preferences, decisions, or feedback lessons)
```

## 3. Agent Input / Output Contract

Every agent extends `BaseAgent` (`app/agents/base.py`) and returns a uniform `AgentHandoff` payload:

```json
{
  "agent_name": "ScriptWriterAgent",
  "task_id": "run_42_step_4",
  "status": "completed",
  "structured_output": { "...": "..." },
  "evidence_or_memory_refs": ["mem_01abc", "profile_lang_te_en"],
  "validation_warnings": [],
  "next_recommended_action": "Run PlatformAdaptationAgent and BrandVoiceAgent"
}
```

## 4. Specialized Agent Responsibilities

1. **Creator Intelligence Agent (`creator_intelligence.py`)**: Combines onboarding profile, `CreatorPreferences`, recent `ContentFeedback`, and Hindsight recalled facts into `audience_description`, `content_style`, `strategy_constraints`, `confidence`, and `supporting_evidence`.
2. **Research & Trend Agent (`research_trend.py`)**: Proposes 3–5 topic opportunities and content gaps aligned with creator goals and avoiding previously rejected topics. Explicitly marks output as `source_type="ai_generated_suggestions"` when no live web/trend API is connected.
3. **Content Strategy Agent (`content_strategy.py`)**: Generates content pillars, weekly themes, platform priorities, format mix, and calendar suggestions while checking Hindsight memory to prevent topic repetition.
4. **Script Writer Agent (`script_writer.py`)**: Writes opening hooks, structured body/storytelling beats, practical examples, and calls to action adhering strictly to preferred language (e.g., Telugu-English / Hinglish / English) and tone.
5. **Platform Adaptation Agent (`platform_adaptation.py`)**: Converts a single core idea into distinct platform-native formats for YouTube (outline/chapters), Instagram (Reel script + caption), LinkedIn (structured thought-leadership post), X (hooked thread), and Facebook (community discussion post) — never copy-pasting captions.
6. **Brand Voice Agent (`brand_voice.py`)**: Scores and audits generated text for tone fit, vocabulary, language match, audience fit, repetitiveness, and brand consistency; produces actionable corrections and `brand_score` (`0-100`).
7. **Video Intelligence Agent (`video_intelligence.py`)**: Consumes only verified timestamped transcript segments (`start`, `end`, `text`) from Groq Whisper or user-provided transcripts, extracts top clip opportunities with exact transcript-bounded timestamps, and writes clip hooks and platform captions. Never invents timestamps.
8. **Performance Learning Agent (`performance_learning.py`)**: Reviews creator ratings, qualitative feedback, and available analytics (explicitly distinguishing sample demo data from real records) to produce `what_works`, `needs_improvement`, `hypotheses` (never overclaiming causation), `experiments`, and a `durable_memory_lesson` for Hindsight `retain`.
