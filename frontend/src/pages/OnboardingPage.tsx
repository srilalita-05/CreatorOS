import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Check, ChevronLeft, ChevronRight, Save, Sparkles } from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import { useToast } from '../contexts/ToastContext'
import { apiClient, extractApiError } from '../services/api'
import type { OnboardingPayload, OnboardingResponse } from '../types/api'

const PLATFORM_OPTIONS = ['YouTube', 'Instagram', 'LinkedIn', 'Facebook', 'X']
const FORMAT_OPTIONS = [
  'Short Reels / Shorts',
  'YouTube Tutorials',
  'LinkedIn Carousels & Posts',
  'X Threads',
  'Long-form Video Breakdowns',
]

function parseCsv(value: string): string[] {
  return value
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)
}

export function OnboardingPage() {
  const { user, refreshUser } = useAuth()
  const { showToast } = useToast()
  const navigate = useNavigate()

  const [step, setStep] = useState(0)
  const [loadingInitial, setLoadingInitial] = useState(true)
  const [saving, setSaving] = useState(false)

  const [creatorName, setCreatorName] = useState(user?.full_name || '')
  const [niche, setNiche] = useState('')
  const [subNichesText, setSubNichesText] = useState('')
  const [targetAudience, setTargetAudience] = useState('')
  const [audienceAgeRange, setAudienceAgeRange] = useState('18-28')
  const [experienceLevel, setExperienceLevel] = useState('intermediate')
  const [bioSummary, setBioSummary] = useState('')

  const [preferredLanguage, setPreferredLanguage] = useState('English')
  const [secondaryLanguagesText, setSecondaryLanguagesText] = useState('')
  const [contentTone, setContentTone] = useState('Practical, energetic, relatable')
  const [preferredFormats, setPreferredFormats] = useState<string[]>(['Short Reels / Shorts'])
  const [preferredVideoLength, setPreferredVideoLength] = useState('45-90 seconds')

  const [mainPlatforms, setMainPlatforms] = useState<string[]>(['Instagram', 'YouTube'])
  const [postingFrequency, setPostingFrequency] = useState('4x per week')
  const [growthGoalsText, setGrowthGoalsText] = useState('Grow organic followers, Drive newsletter signups')
  const [topicsToAvoidText, setTopicsToAvoidText] = useState('')
  const [inspirationAccountsText, setInspirationAccountsText] = useState('')
  const [handles, setHandles] = useState<Record<string, string>>({})

  useEffect(() => {
    let active = true
    async function loadExisting() {
      try {
        const res = await apiClient.get<OnboardingResponse>('/onboarding')
        if (!active) return
        const d = res.data
        setCreatorName(d.creator_name)
        setNiche(d.niche)
        setSubNichesText(d.sub_niches.join(', '))
        setTargetAudience(d.target_audience)
        setAudienceAgeRange(d.audience_age_range)
        setExperienceLevel(d.experience_level)
        setBioSummary(d.bio_summary)
        setPreferredLanguage(d.preferred_language)
        setSecondaryLanguagesText(d.secondary_languages.join(', '))
        setContentTone(d.content_tone)
        setPreferredFormats(d.preferred_formats.length ? d.preferred_formats : ['Short Reels / Shorts'])
        setPreferredVideoLength(d.preferred_video_length)
        setMainPlatforms(d.main_platforms.length ? d.main_platforms : ['Instagram'])
        setPostingFrequency(d.posting_frequency)
        setGrowthGoalsText(d.growth_goals.join(', '))
        setTopicsToAvoidText(d.topics_to_avoid.join(', '))
        setInspirationAccountsText(d.inspiration_accounts.join(', '))
        const handleMap: Record<string, string> = {}
        d.social_accounts.forEach((acc) => {
          handleMap[acc.platform] = acc.handle
        })
        setHandles(handleMap)
      } catch {
        // First-time onboarding
      } finally {
        if (active) setLoadingInitial(false)
      }
    }
    void loadExisting()
    return () => {
      active = false
    }
  }, [])

  const toggleItem = (list: string[], setter: (v: string[]) => void, item: string) => {
    setter(list.includes(item) ? list.filter((i) => i !== item) : [...list, item])
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!creatorName.trim() || !niche.trim() || !targetAudience.trim() || mainPlatforms.length === 0) {
      showToast('Please complete creator name, niche, target audience, and at least one platform.', 'error')
      return
    }
    setSaving(true)
    const payload: OnboardingPayload = {
      creator_name: creatorName.trim(),
      niche: niche.trim(),
      sub_niches: parseCsv(subNichesText),
      target_audience: targetAudience.trim(),
      audience_age_range: audienceAgeRange.trim(),
      preferred_language: preferredLanguage.trim(),
      secondary_languages: parseCsv(secondaryLanguagesText),
      content_tone: contentTone.trim(),
      preferred_formats: preferredFormats,
      main_platforms: mainPlatforms,
      posting_frequency: postingFrequency.trim(),
      growth_goals: parseCsv(growthGoalsText),
      experience_level: experienceLevel,
      topics_to_avoid: parseCsv(topicsToAvoidText),
      inspiration_accounts: parseCsv(inspirationAccountsText),
      preferred_video_length: preferredVideoLength.trim(),
      bio_summary: bioSummary.trim(),
      social_handles: mainPlatforms.map((plat) => ({
        platform: plat,
        handle: handles[plat] || '',
      })),
    }

    try {
      const res = await apiClient.put<OnboardingResponse>('/onboarding', payload)
      await refreshUser()
      showToast(
        res.data.memory_sync_status
          ? `Profile saved (${res.data.memory_sync_status})`
          : 'Creator profile and preferences saved.',
        'success'
      )
      navigate('/dashboard')
    } catch (err) {
      showToast(extractApiError(err, 'Failed to save creator preferences'), 'error')
    } finally {
      setSaving(false)
    }
  }

  const steps = ['Identity & Niche', 'Voice & Formats', 'Platforms & Goals', 'Guardrails & Handles']

  if (loadingInitial) {
    return (
      <div className="glass-panel rounded-2xl p-8 text-center text-sm text-slate-300">
        Loading creator profile…
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-medium text-indigo-300">
            <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
            Creator Identity & Memory Calibration
          </div>
          <h1 className="mt-1 text-2xl font-bold text-white sm:text-3xl">
            Configure Your Creator DNA
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Every specialized agent and your persistent memory bank personalize from these preferences.
          </p>
        </div>
      </div>

      {/* Stepper */}
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {steps.map((label, idx) => (
          <button
            key={label}
            type="button"
            onClick={() => setStep(idx)}
            className={`flex items-center gap-2 rounded-xl border px-3 py-2 text-left text-xs font-medium transition-colors ${
              step === idx
                ? 'border-indigo-500/60 bg-indigo-500/15 text-white'
                : idx < step
                  ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200'
                  : 'border-slate-800 bg-slate-900/50 text-slate-400 hover:text-slate-200'
            }`}
          >
            <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-slate-800 text-[11px]">
              {idx < step ? <Check className="h-3 w-3 text-emerald-400" aria-hidden="true" /> : idx + 1}
            </span>
            <span className="truncate">{label}</span>
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="glass-panel space-y-6 rounded-3xl p-6 sm:p-8">
        {step === 0 && (
          <div className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="creator_name" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Creator / Channel Name *
                </label>
                <input
                  id="creator_name"
                  type="text"
                  required
                  value={creatorName}
                  onChange={(e) => setCreatorName(e.target.value)}
                  placeholder="e.g. TechWithKiran"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white focus-visible:border-indigo-400 focus-visible:ring-2 focus-visible:ring-indigo-500/30"
                />
              </div>
              <div>
                <label htmlFor="experience_level" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Experience Level
                </label>
                <select
                  id="experience_level"
                  value={experienceLevel}
                  onChange={(e) => setExperienceLevel(e.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white focus-visible:border-indigo-400"
                >
                  <option value="beginner">Beginner (0–10 posts)</option>
                  <option value="intermediate">Intermediate (consistent weekly creator)</option>
                  <option value="advanced">Advanced / Full-time creator</option>
                </select>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="niche" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Primary Content Niche *
                </label>
                <input
                  id="niche"
                  type="text"
                  required
                  value={niche}
                  onChange={(e) => setNiche(e.target.value)}
                  placeholder="e.g. AI Tools & Student Productivity"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
              <div>
                <label htmlFor="sub_niches" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Sub-Niches (comma-separated)
                </label>
                <input
                  id="sub_niches"
                  type="text"
                  value={subNichesText}
                  onChange={(e) => setSubNichesText(e.target.value)}
                  placeholder="Coding Workflows, Campus Careers, AI Agents"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-3">
              <div className="sm:col-span-2">
                <label htmlFor="target_audience" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Target Audience *
                </label>
                <input
                  id="target_audience"
                  type="text"
                  required
                  value={targetAudience}
                  onChange={(e) => setTargetAudience(e.target.value)}
                  placeholder="College students and early-career engineers in India"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
              <div>
                <label htmlFor="age_range" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Audience Age Range
                </label>
                <input
                  id="age_range"
                  type="text"
                  value={audienceAgeRange}
                  onChange={(e) => setAudienceAgeRange(e.target.value)}
                  placeholder="18-24"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
            </div>

            <div>
              <label htmlFor="bio_summary" className="mb-1.5 block text-xs font-medium text-slate-300">
                Creator Mission / Bio Summary
              </label>
              <textarea
                id="bio_summary"
                rows={3}
                value={bioSummary}
                onChange={(e) => setBioSummary(e.target.value)}
                placeholder="Describe what makes your perspective unique…"
                className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
              />
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="preferred_language" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Preferred Language
                </label>
                <input
                  id="preferred_language"
                  type="text"
                  value={preferredLanguage}
                  onChange={(e) => setPreferredLanguage(e.target.value)}
                  placeholder="e.g. English, Telugu-English, Hinglish"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
              <div>
                <label htmlFor="secondary_languages" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Secondary Languages (comma-separated)
                </label>
                <input
                  id="secondary_languages"
                  type="text"
                  value={secondaryLanguagesText}
                  onChange={(e) => setSecondaryLanguagesText(e.target.value)}
                  placeholder="Telugu, Hindi"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="content_tone" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Content Tone & Style
                </label>
                <input
                  id="content_tone"
                  type="text"
                  value={contentTone}
                  onChange={(e) => setContentTone(e.target.value)}
                  placeholder="Practical, energetic, zero-jargon"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
              <div>
                <label htmlFor="video_length" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Preferred Video Length
                </label>
                <input
                  id="video_length"
                  type="text"
                  value={preferredVideoLength}
                  onChange={(e) => setPreferredVideoLength(e.target.value)}
                  placeholder="45-60 seconds for Reels; 8-12 min YouTube"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
            </div>

            <div>
              <span className="mb-2 block text-xs font-medium text-slate-300">
                Preferred Content Formats
              </span>
              <div className="flex flex-wrap gap-2">
                {FORMAT_OPTIONS.map((fmt) => {
                  const selected = preferredFormats.includes(fmt)
                  return (
                    <button
                      key={fmt}
                      type="button"
                      onClick={() => toggleItem(preferredFormats, setPreferredFormats, fmt)}
                      className={`rounded-xl border px-3 py-1.5 text-xs font-medium transition-colors ${
                        selected
                          ? 'border-indigo-500 bg-indigo-500/20 text-indigo-100'
                          : 'border-slate-700 bg-slate-900/60 text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {fmt}
                    </button>
                  )
                })}
              </div>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <div>
              <span className="mb-2 block text-xs font-medium text-slate-300">
                Main Platforms *
              </span>
              <div className="flex flex-wrap gap-2">
                {PLATFORM_OPTIONS.map((plat) => {
                  const selected = mainPlatforms.includes(plat)
                  return (
                    <button
                      key={plat}
                      type="button"
                      onClick={() => toggleItem(mainPlatforms, setMainPlatforms, plat)}
                      className={`rounded-xl border px-3.5 py-2 text-xs font-semibold transition-colors ${
                        selected
                          ? 'border-blue-500 bg-blue-500/20 text-white'
                          : 'border-slate-700 bg-slate-900/60 text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {plat}
                    </button>
                  )
                })}
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="posting_frequency" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Target Posting Frequency
                </label>
                <input
                  id="posting_frequency"
                  type="text"
                  value={postingFrequency}
                  onChange={(e) => setPostingFrequency(e.target.value)}
                  placeholder="4x per week"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
              <div>
                <label htmlFor="growth_goals" className="mb-1.5 block text-xs font-medium text-slate-300">
                  Growth Goals (comma-separated)
                </label>
                <input
                  id="growth_goals"
                  type="text"
                  value={growthGoalsText}
                  onChange={(e) => setGrowthGoalsText(e.target.value)}
                  placeholder="Hit 50k subscribers, Increase saves and shares"
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
                />
              </div>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <div>
              <label htmlFor="topics_to_avoid" className="mb-1.5 block text-xs font-medium text-slate-300">
                Topics to Avoid (comma-separated)
              </label>
              <input
                id="topics_to_avoid"
                type="text"
                value={topicsToAvoidText}
                onChange={(e) => setTopicsToAvoidText(e.target.value)}
                placeholder="Crypto speculation, Clickbait drama, Overly academic theory"
                className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
              />
            </div>

            <div>
              <label htmlFor="inspiration_accounts" className="mb-1.5 block text-xs font-medium text-slate-300">
                Competitor / Inspiration Accounts (optional, comma-separated)
              </label>
              <input
                id="inspiration_accounts"
                type="text"
                value={inspirationAccountsText}
                onChange={(e) => setInspirationAccountsText(e.target.value)}
                placeholder="@fireship, @aliabdaal"
                className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-2.5 text-sm text-white"
              />
            </div>

            <div className="space-y-2">
              <span className="block text-xs font-medium text-slate-300">
                Platform Handles (planned internally unless OAuth connected)
              </span>
              <div className="grid gap-3 sm:grid-cols-2">
                {mainPlatforms.map((plat) => (
                  <div key={plat}>
                    <label
                      htmlFor={`handle-${plat}`}
                      className="mb-1 block text-[11px] text-slate-400"
                    >
                      {plat} Handle
                    </label>
                    <input
                      id={`handle-${plat}`}
                      type="text"
                      value={handles[plat] || ''}
                      onChange={(e) =>
                        setHandles((prev) => ({ ...prev, [plat]: e.target.value }))
                      }
                      placeholder={`@${creatorName.toLowerCase().replace(/\s+/g, '') || 'creator'}`}
                      className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3 py-2 text-xs text-white"
                    />
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-5">
          <button
            type="button"
            disabled={step === 0}
            onClick={() => setStep((s) => Math.max(0, s - 1))}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 px-4 py-2 text-xs font-semibold text-slate-300 hover:bg-slate-800 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" aria-hidden="true" />
            Previous
          </button>

          <div className="flex items-center gap-2">
            {step < steps.length - 1 ? (
              <button
                type="button"
                onClick={() => setStep((s) => Math.min(steps.length - 1, s + 1))}
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
              >
                Next Step
                <ChevronRight className="h-4 w-4" aria-hidden="true" />
              </button>
            ) : (
              <button
                type="submit"
                disabled={saving}
                className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-xs font-semibold text-white shadow-lg shadow-indigo-600/25 hover:opacity-95 disabled:opacity-60"
              >
                <Save className="h-4 w-4" aria-hidden="true" />
                {saving ? 'Saving Creator Profile…' : 'Save & Activate Creator Memory'}
              </button>
            )}
          </div>
        </div>
      </form>
    </div>
  )
}
