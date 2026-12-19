export interface User {
  id: number
  email: string
  full_name: string
  is_active: boolean
  is_demo: boolean
  onboarding_completed: boolean
  plan_slug: string
  created_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface SocialAccountInput {
  platform: string
  handle: string
}

export interface SocialAccountResponse {
  id: number
  platform: string
  handle: string
  connection_status: string
  is_primary: boolean
}

export interface OnboardingPayload {
  creator_name: string
  niche: string
  sub_niches: string[]
  target_audience: string
  audience_age_range: string
  preferred_language: string
  secondary_languages: string[]
  content_tone: string
  preferred_formats: string[]
  main_platforms: string[]
  posting_frequency: string
  growth_goals: string[]
  experience_level: string
  topics_to_avoid: string[]
  inspiration_accounts: string[]
  preferred_video_length: string
  bio_summary: string
  social_handles: SocialAccountInput[]
}

export interface OnboardingResponse extends OnboardingPayload {
  onboarding_completed: boolean
  social_accounts: SocialAccountResponse[]
  memory_sync_status?: string | null
  updated_at?: string | null
}

export interface DashboardProfileSummary {
  creator_name: string
  niche: string
  preferred_language: string
  content_tone: string
  main_platforms: string[]
  growth_goals: string[]
  posting_frequency: string
  onboarding_completed: boolean
}

export interface ContentIdeaItem {
  id: number
  title: string
  angle: string
  platform: string
  suggested_format: string
  relevance_explanation: string
  source_label: string
  memory_used_summary: string
  status: string
  is_demo: boolean
  created_at: string
}

export interface ScheduleItem {
  id: number
  content_item_id: number | null
  title: string
  platform: string
  scheduled_for: string
  lifecycle_status: 'planned' | 'scheduled_internal' | 'submitted_external' | 'published_verified'
  notes: string
  external_post_id: string
  is_demo: boolean
  created_at?: string
  updated_at?: string
}

export interface AgentMessageItem {
  id: number
  step_order: number
  agent_name: string
  task_id: string
  status: string
  input_summary: string
  output_summary: string
  structured_output: Record<string, unknown>
  evidence_refs: string[]
  validation_warnings: string[]
  next_recommended_action: string
  model_used: string
  tokens_used: number
  duration_ms: number
  error_message: string
  created_at: string
}

export interface AgentRunItem {
  id: number
  workflow_type: string
  request_text: string
  status: string
  selected_agents: string[]
  input_summary: string
  output_summary: string
  memory_operations: Array<Record<string, unknown>>
  memory_used_summary: string
  total_duration_ms: number
  error_message: string
  final_output_json: Record<string, unknown>
  created_at: string
  completed_at?: string | null
  messages?: AgentMessageItem[]
}

export interface ContentItem {
  id: number
  idea_id: number | null
  agent_run_id: number | null
  title: string
  topic: string
  platform: string
  content_type: string
  language: string
  tone: string
  hook: string
  body: string
  cta: string
  hashtags: string[]
  status: 'draft' | 'approved' | 'archived' | 'published_verified'
  contributing_agents: string[]
  memory_used_summary: string
  generation_source: string
  is_demo: boolean
  created_at: string
  updated_at: string
  duplicate_warning?: string | null
  reuse_suggestion?: string | null
}

export interface ContentVersionItem {
  id: number
  version_number: number
  title: string
  hook: string
  body: string
  cta: string
  change_summary: string
  created_by_agent: string
  created_at: string
}

export interface ContentFeedbackItem {
  id: number
  content_item_id: number | null
  rating: number
  verdict: string
  what_worked: string
  what_to_improve: string
  directive_text: string
  learned_lesson: string
  retained_in_memory: boolean
  memory_status_note: string
  created_at: string
}

export interface ContentDetailResponse extends ContentItem {
  versions: ContentVersionItem[]
  feedback_entries: ContentFeedbackItem[]
}

export interface MemoryStatusSummary {
  bank_id: string
  hindsight_configured: boolean
  hindsight_connected: boolean
  status_label: string
  total_events_logged: number
  synced_hindsight_events: number
  last_memory_summary: string
  configuration_hint: string
}

export interface UsageSummary {
  plan_name: string
  monthly_ai_runs_used: number
  monthly_ai_runs_limit: number
  tokens_used: number
  videos_processed: number
}

export interface IntegrationStatusSummary {
  gemini_configured: boolean
  gemini_model: string
  groq_configured: boolean
  groq_model: string
  hindsight_configured: boolean
  hindsight_connected: boolean
  ffmpeg_available: boolean
  edge_tts_available?: boolean
  coverr_configured?: boolean
}

export interface DashboardOverviewResponse {
  user_full_name: string
  is_demo: boolean
  profile_summary: DashboardProfileSummary | null
  recommended_ideas: ContentIdeaItem[]
  upcoming_schedule: ScheduleItem[]
  recent_agent_activity: AgentRunItem[]
  recent_content: ContentItem[]
  memory_status: MemoryStatusSummary
  usage_summary: UsageSummary
  integrations: IntegrationStatusSummary
}

export interface MemoryInspectResponse {
  bank_id: string
  hindsight_configured: boolean
  hindsight_connected: boolean
  error_message: string
  hindsight_memories: Array<{
    id: string
    text: string
    type: string
    classification: string
    context: string
    tags: string[]
    state: string
    mentioned_at: string
  }>
  audit_events: Array<{
    id: number
    operation: string
    status: string
    hindsight_synced: boolean
    memory_kind: string
    summary: string
    query_or_context: string
    created_at: string
  }>
}

export interface BeforeAfterDemoResponse {
  session_1_baseline: {
    title: string
    hook: string
    outline: string[]
    language_style: string
    target_fit_reason: string
    generation_source: string
  }
  feedback_stored: string
  hindsight_retain_synced: boolean
  hindsight_recall_synced: boolean
  recalled_memories: string[]
  memory_used_summary: string
  session_2_adapted: {
    title: string
    hook: string
    outline: string[]
    language_style: string
    target_fit_reason: string
    generation_source: string
  }
  what_changed_and_why: string
  hindsight_status_note: string
}

export interface TranscriptSegment {
  start: number
  end: number
  text: string
}

export interface VideoClipItem {
  id: number
  video_id: number
  title: string
  start_seconds: number
  end_seconds: number
  transcript_excerpt: string
  reason_selected: string
  hook: string
  caption: string
  platform: string
  export_status: string
  download_ready: boolean
  created_at: string
}

export interface UploadedVideoItem {
  id: number
  title: string
  original_filename: string
  mime_type: string
  size_bytes: number
  duration_seconds: number
  processing_status: string
  pipeline_notes: string
  created_at: string
  transcript: {
    id: number
    language: string
    full_text: string
    segments_json: TranscriptSegment[]
    transcription_source: string
    created_at: string
  } | null
  clips: VideoClipItem[]
}

export interface AnalyticsOverviewResponse {
  counts: {
    content_created: number
    content_approved: number
    content_scheduled: number
    published_verified: number
  }
  engagement_totals: {
    views: number
    likes: number
    saves: number
    shares: number
  }
  data_integrity: {
    data_source_label: string
    has_sample_demo_data: boolean
    real_records_count: number
    sample_demo_records_count: number
  }
  platform_distribution: Array<{ name: string; count: number }>
  format_distribution: Array<{ name: string; count: number }>
  performance_trends: Array<{
    id: number
    date: string
    platform: string
    format: string
    views: number
    likes: number
    saves: number
    shares: number
    is_sample_demo: boolean
  }>
  feedback_patterns: Array<{
    id: number
    rating: number
    verdict: string
    lesson: string
    retained_in_memory: boolean
    created_at: string
  }>
}

export interface TTSVoiceInfo {
  short_name: string
  friendly_name: string
  locale: string
  language: string
  gender: string
  personalities: string[]
}

export interface GeneratedAudioItem {
  id: number
  content_item_id: number | null
  title: string
  source_text: string
  voice: string
  language: string
  rate: string
  pitch: string
  mime_type: string
  size_bytes: number
  duration_seconds: number
  status: string
  error_message: string
  audio_ready: boolean
  created_at: string
  updated_at: string
}

export interface StockVideoClipItem {
  provider: string
  external_id: string
  title: string
  thumbnail_url: string
  preview_url: string
  download_url: string
  duration: number
  width: number
  height: number
  aspect_ratio: string
  available_resolutions?: string[]
  author_name: string
  author_url: string
  source_url: string
  attribution_text: string
  scene_label: string
}

export interface StockVideoSearchResponse {
  provider: string
  query: string
  page: number
  per_page: number
  total_results: number
  rate_limit_remaining: number | null
  rate_limit_reset: number | null
  attribution_credit?: string
  attribution_url?: string
  results: StockVideoClipItem[]
}

export interface SceneSuggestion {
  scene_number: number
  scene_text: string
  search_query: string
  mood_or_visual: string
}

export interface ExtractScenesResponse {
  scenes: SceneSuggestion[]
  extraction_source: string
}

export interface VideoStudioCapabilities {
  ffmpeg_available: boolean
  edge_tts_available: boolean
  stock_video_provider: string
  coverr_configured: boolean
  attribution_credit?: string
  attribution_url?: string
  max_stock_clip_mb: number
  aspect_ratios: Array<'9:16' | '16:9' | '1:1'>
  transitions: Array<'crossfade' | 'none'>
}

export interface VideoProjectItem {
  id: number
  content_item_id: number | null
  audio_id: number | null
  title: string
  script_text: string
  aspect_ratio: '9:16' | '16:9' | '1:1'
  transition_style: 'crossfade' | 'none'
  selected_clips: StockVideoClipItem[]
  status: 'draft' | 'queued' | 'downloading_clips' | 'rendering' | 'completed' | 'failed'
  progress_percent: number
  progress_message: string
  output_ready: boolean
  output_duration_seconds: number
  output_size_bytes: number
  attribution_summary: string
  error_message: string
  audio: GeneratedAudioItem | null
  created_at: string
  updated_at: string
}

export type EventAudioMode = 'narration_only' | 'music_only' | 'narration_and_music' | 'silent'
export type EventStylePreset =
  | 'professional'
  | 'cinematic'
  | 'energetic'
  | 'documentary'
  | 'social_highlight'
export type EventAssetKind = 'video' | 'voiceover' | 'music' | 'logo'

export interface EventDetectedSceneItem {
  id: number
  media_asset_id: number
  scene_index: number
  start_seconds: number
  end_seconds: number
  activity_type: string
  visual_description: string
  transcript_excerpt: string
  relevance_score: number
  has_audible_speech: boolean
  recommended_crop_mode: 'crop' | 'fit_blur'
  suggested_caption: string
  keyframes_count: number
  created_at: string
}

export interface EventMediaAssetItem {
  id: number
  event_project_id: number
  asset_kind: EventAssetKind
  original_filename: string
  mime_type: string
  size_bytes: number
  duration_seconds: number
  width: number
  height: number
  fps: number
  video_codec: string
  audio_codec: string
  has_video_stream: boolean
  has_audio_stream: boolean
  thumbnail_ready: boolean
  validation_status: string
  analysis_status: string
  transcript_text: string
  analysis_summary: string
  error_message: string
  sort_order: number
  scenes: EventDetectedSceneItem[]
  created_at: string
  updated_at: string
}

export interface StoryboardSlotItem {
  slot_index: number
  asset_id: number
  scene_id: number | null
  start_seconds: number
  end_seconds: number
  narrative_role: string
  visual_note: string
  transition: 'crossfade' | 'none'
  crop_mode: 'crop' | 'fit_blur'
  caption: string
  use_clip_audio: boolean
}

export interface EventStoryboardEDL {
  storyboard_theme?: string
  title_card_text?: string
  title_card_subtitle?: string
  outro_card_text?: string
  outro_card_subtitle?: string
  narration_script?: string
  timeline_clips?: StoryboardSlotItem[]
}

export interface EventJobItem {
  id: number
  event_project_id: number
  job_type: string
  status: string
  progress_percent: number
  stage: string
  message: string
  attempts: number
  max_attempts: number
  error_message: string
  started_at?: string | null
  completed_at?: string | null
  created_at: string
  updated_at: string
}

export interface EventProjectItem {
  id: number
  event_name: string
  event_description: string
  event_date: string
  event_location: string
  organizer: string
  highlights: string[]
  target_duration_seconds: number
  aspect_ratio: '9:16' | '16:9' | '1:1'
  style_preset: EventStylePreset
  custom_instructions: string
  audio_mode: EventAudioMode
  narration_source: string
  voiceover_asset_id: number | null
  music_asset_id: number | null
  logo_asset_id: number | null
  tts_audio_id: number | null
  music_track_key: string
  tts_voice: string
  include_original_audio: boolean
  captions_enabled: boolean
  include_title_cards: boolean
  use_event_logo: boolean
  brand_color: string
  storyboard_edl: EventStoryboardEDL
  status: string
  progress_percent: number
  progress_stage: string
  progress_message: string
  output_ready: boolean
  subtitle_ready: boolean
  output_duration_seconds: number
  output_size_bytes: number
  output_metadata: Record<string, unknown>
  error_message: string
  agent_run_id: number | null
  assets: EventMediaAssetItem[]
  latest_job: EventJobItem | null
  created_at: string
  updated_at: string
}

export interface BundledMusicTrack {
  key: string
  title: string
  mood: string
}

export interface EventReelCapabilities {
  ffmpeg_available: boolean
  gemini_configured: boolean
  gemini_model: string
  groq_whisper_configured: boolean
  edge_tts_available: boolean
  max_project_videos: number
  max_video_file_mb: number
  max_audio_upload_mb: number
  max_logo_upload_mb: number
  max_keyframes_per_video: number
  aspect_ratios: Array<'9:16' | '16:9' | '1:1'>
  styles: EventStylePreset[]
  audio_modes: EventAudioMode[]
  bundled_music_tracks: BundledMusicTrack[]
}
