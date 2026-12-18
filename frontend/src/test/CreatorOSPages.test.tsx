import '@testing-library/jest-dom/vitest'
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { AuthPage } from '../pages/AuthPage'
import { MemoryUsedBadge } from '../components/MemoryUsedBadge'
import { AgentPipelineGraph } from '../components/AgentPipelineGraph'
import { ToastProvider } from '../contexts/ToastContext'
import { AuthProvider } from '../contexts/AuthContext'
import type { AgentRunItem } from '../types/api'

vi.mock('../services/api', () => ({
  TOKEN_STORAGE_KEY: 'creatoros_access_token',
  apiClient: {
    get: vi.fn().mockRejectedValue(new Error('No token')),
    post: vi.fn(),
    put: vi.fn(),
  },
  extractApiError: (err: unknown, fallback = 'Error') =>
    err instanceof Error ? err.message : fallback,
}))

describe('CreatorOS Frontend Components & Views', () => {
  it('renders AuthPage with live hackathon demo button', () => {
    render(
      <ToastProvider>
        <AuthProvider>
          <MemoryRouter>
            <AuthPage />
          </MemoryRouter>
        </AuthProvider>
      </ToastProvider>
    )
    expect(screen.getByRole('button', { name: /Launch Live Hackathon Demo Account/i })).toBeInTheDocument()
  })

  it('renders MemoryUsedBadge with truthful memory explanation and agents', () => {
    render(
      <MemoryUsedBadge
        summary="Personalized using 2 Hindsight memories: Telugu-English style"
        generationSource="gemini_llm"
        contributingAgents={['CreatorIntelligenceAgent', 'ScriptWriterAgent']}
      />
    )
    expect(screen.getByText(/Telugu-English style/i)).toBeInTheDocument()
    expect(screen.getByText('CreatorIntelligenceAgent')).toBeInTheDocument()
    expect(screen.getByText('ScriptWriterAgent')).toBeInTheDocument()
  })

  it('renders AgentPipelineGraph from actual AgentRun trace', () => {
    const mockRun: AgentRunItem = {
      id: 7,
      workflow_type: 'script_generation',
      request_text: 'Reel script',
      status: 'completed',
      selected_agents: ['CreatorIntelligenceAgent', 'ScriptWriterAgent'],
      input_summary: 'script_generation',
      output_summary: 'Executed 2 agents',
      memory_operations: [{ operation: 'recall', hindsight_connected: true }],
      memory_used_summary: 'Used Hindsight',
      total_duration_ms: 420,
      error_message: '',
      final_output_json: {},
      created_at: new Date().toISOString(),
      messages: [
        {
          id: 1,
          step_order: 1,
          agent_name: 'CreatorIntelligenceAgent',
          task_id: 'run_7_step_1',
          status: 'completed',
          input_summary: 'Analyze profile',
          output_summary: 'Done',
          structured_output: {},
          evidence_refs: [],
          validation_warnings: [],
          next_recommended_action: '',
          model_used: 'llama-3.3-70b-versatile',
          tokens_used: 90,
          duration_ms: 150,
          error_message: '',
          created_at: new Date().toISOString(),
        },
      ],
    }

    render(<AgentPipelineGraph run={mockRun} />)
    expect(screen.getByText(/Run #7/i)).toBeInTheDocument()
    expect(screen.getByText(/Live Hindsight/i)).toBeInTheDocument()
    expect(screen.getByText(/CreatorIntelligence/i)).toBeInTheDocument()
  })
})
