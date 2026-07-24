// ai-interview-coach/frontend/src/types/index.ts
// Shared TypeScript types — mirror backend Pydantic schemas

export interface User {
  id: string
  email: string
  username: string
  full_name: string
  avatar_url?: string
  bio?: string
  target_role?: string
  experience_years?: number
  skills?: string
  role: 'admin' | 'user'
  is_active: boolean
  is_verified: boolean
  created_at: string
  last_login?: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface Question {
  id: string
  interview_type: InterviewType
  category: string
  difficulty: Difficulty
  company?: string
  role?: string
  text: string
  ideal_answer?: string
  tags?: string[]
  follow_up_questions?: string[]
  starter_code?: string
  test_cases?: Array<{ input: string; output: string }>
  time_complexity?: string
  space_complexity?: string
  is_active: boolean
  created_at: string
}

export interface InterviewSession {
  id: string
  user_id: string
  interview_type: InterviewType
  title: string
  company?: string
  role?: string
  difficulty: Difficulty
  overall_score?: number
  total_questions: number
  answered_questions: number
  status: SessionStatus
  summary?: Record<string, unknown>
  strengths?: string[]
  weaknesses?: string[]
  recommendations?: string[]
  created_at: string
  completed_at?: string
}

export interface EvaluationScore {
  technical_accuracy: number
  communication: number
  confidence: number
  problem_solving: number
  clarity: number
  grammar: number
  completeness: number
  overall: number
}

export interface EvaluationResult {
  scores: EvaluationScore
  strengths: string[]
  weaknesses: string[]
  suggested_improvements: string[]
  ideal_answer: string
  follow_up_questions: string[]
  detailed_feedback: string
}

export interface InterviewAnswer {
  id: string
  session_id: string
  question_id: string
  answer_text?: string
  answer_code?: string
  language?: string
  time_taken_seconds?: number
  evaluation?: EvaluationResult
  created_at: string
}

export interface DashboardStats {
  total_sessions: number
  completed_sessions: number
  average_score: number
  total_questions_answered: number
  strongest_category?: string
  weakest_category?: string
  sessions_this_week: number
  improvement_trend: number
}

export interface SkillBreakdown {
  category: string
  average_score: number
  total_attempts: number
}

export type InterviewType = 'hr' | 'technical' | 'behavioral' | 'aptitude' | 'coding' | 'custom'
export type Difficulty = 'easy' | 'medium' | 'hard'
export type SessionStatus = 'in_progress' | 'completed' | 'abandoned'

// ── Coding Interview ──────────────────────────────────────────────────────────

export interface TestCaseResult {
  input: string
  expected_output: string
  actual_output: string
  passed: boolean
  error?: string
  execution_time_ms: number
  status: string
}

export interface CodeExecutionResult {
  language: string
  passed: boolean
  passed_count: number
  total_count: number
  test_results: TestCaseResult[]
  avg_execution_time_ms: number
  stdout: string
  stderr: string
  status: string
}

export interface CodeReviewResult {
  correctness_score: number
  efficiency_score: number
  readability_score: number
  overall_score: number
  time_complexity: string
  space_complexity: string
  strengths: string[]
  issues: string[]
  suggestions: string[]
  optimised_solution: string
  detailed_feedback: string
}

export interface LanguageInfo {
  id: string
  label: string
  judge0_id?: number
  local_supported: boolean
  default_snippet: string
}

export interface CodeRunPayload {
  language: string
  source_code: string
  stdin?: string
  question_id?: string
  timeout_secs?: number
}

export interface CodeReviewPayload {
  question_id: string
  language: string
  source_code: string
  execution_result?: CodeExecutionResult
}
