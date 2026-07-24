// ai-interview-coach/frontend/src/services/interviewService.ts
import api from './api'
import type {
  DashboardStats, InterviewAnswer, InterviewSession,
  Question, SkillBreakdown,
} from '@/types'

export interface SessionCreatePayload {
  interview_type: string
  title: string
  company?: string
  role?: string
  difficulty?: string
  num_questions?: number
}

export interface AnswerSubmitPayload {
  session_id: string
  question_id: string
  answer_text?: string
  answer_code?: string
  language?: string
  time_taken_seconds?: number
}

export const interviewService = {
  // Questions
  getQuestions: (params?: Record<string, string | number>) =>
    api.get<Question[]>('/interviews/questions', { params }).then((r) => r.data),

  // Sessions
  createSession: (payload: SessionCreatePayload) =>
    api.post<InterviewSession>('/interviews/sessions', payload).then((r) => r.data),

  getSessions: (params?: Record<string, string | number>) =>
    api.get<InterviewSession[]>('/interviews/sessions', { params }).then((r) => r.data),

  getSession: (id: string) =>
    api.get<InterviewSession>(`/interviews/sessions/${id}`).then((r) => r.data),

  completeSession: (id: string) =>
    api.post<InterviewSession>(`/interviews/sessions/${id}/complete`).then((r) => r.data),

  // Answers
  submitAnswer: (payload: AnswerSubmitPayload) =>
    api.post<InterviewAnswer>('/interviews/answers', payload).then((r) => r.data),

  // Analytics
  getDashboardStats: () =>
    api.get<DashboardStats>('/analytics/dashboard').then((r) => r.data),

  getSkillBreakdown: () =>
    api.get<SkillBreakdown[]>('/analytics/skills').then((r) => r.data),

  // AI
  generateQuestions: (payload: {
    interview_type: string
    role: string
    difficulty: string
    company?: string
    count?: number
  }) =>
    api.post<{ questions: string[] }>('/ai/generate-questions', payload).then((r) => r.data),

  transcribeAudio: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post<{ transcript: string }>('/ai/transcribe', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then((r) => r.data)
  },
}

// ── Coding service ────────────────────────────────────────────────────────────

import type {
  CodeExecutionResult, CodeReviewResult,
  LanguageInfo, CodeRunPayload, CodeReviewPayload,
} from '@/types'

export const codingService = {
  getLanguages: () =>
    api.get<LanguageInfo[]>('/coding/languages').then((r) => r.data),

  runCode: (payload: CodeRunPayload) =>
    api.post<CodeExecutionResult>('/coding/run', payload).then((r) => r.data),

  reviewCode: (payload: CodeReviewPayload) =>
    api.post<CodeReviewResult>('/coding/review', payload).then((r) => r.data),
}
