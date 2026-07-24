// ai-interview-coach/frontend/src/pages/CodingInterviewPage.tsx
//
// Full coding interview experience:
//   Left  — question panel + test cases + timer
//   Right — Monaco editor (top) + results panel (bottom)
//
// Flow:  Select question → Write code → Run (Ctrl+Enter) → See test results
//        → Get AI Review → Submit to session
//
import { useState, useEffect, useCallback, useRef } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Play, BrainCircuit, ChevronDown, Clock,
  RefreshCw, ChevronLeft, ChevronRight, Maximize2,
  Tag, BarChart2,
} from 'lucide-react'

import { interviewService, codingService } from '@/services/interviewService'
import CodeEditor from '@/components/coding/CodeEditor'
import CodeResultPanel from '@/components/coding/CodeResultPanel'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Select } from '@/components/ui/select'
import { Card, CardContent } from '@/components/ui/card'
import { difficultyColor } from '@/utils/format'
import type { CodeExecutionResult, CodeReviewResult, LanguageInfo, Question } from '@/types'

// ── Helpers ───────────────────────────────────────────────────────────────────

function useTimer(running: boolean) {
  const [elapsed, setElapsed] = useState(0)
  const ref = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    if (running) {
      ref.current = setInterval(() => setElapsed((s) => s + 1), 1000)
    } else {
      if (ref.current) clearInterval(ref.current)
    }
    return () => { if (ref.current) clearInterval(ref.current) }
  }, [running])

  const reset = () => setElapsed(0)
  const fmt = `${String(Math.floor(elapsed / 60)).padStart(2, '0')}:${String(elapsed % 60).padStart(2, '0')}`
  return { elapsed, fmt, reset }
}

const DIFFICULTY_VARIANT: Record<string, 'success' | 'warning' | 'destructive'> = {
  easy: 'success',
  medium: 'warning',
  hard: 'destructive',
}

// ── Component ─────────────────────────────────────────────────────────────────

export default function CodingInterviewPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const sessionId = searchParams.get('session')

  // ── Language state ────────────────────────────────────────────────────────
  const [selectedLang, setSelectedLang] = useState('python')
  const [code, setCode] = useState('')

  // ── Question navigation ───────────────────────────────────────────────────
  const [questionIdx, setQuestionIdx] = useState(0)

  // ── Execution & review state ──────────────────────────────────────────────
  const [execResult, setExecResult] = useState<CodeExecutionResult | null>(null)
  const [reviewResult, setReviewResult] = useState<CodeReviewResult | null>(null)

  // ── Layout: split or fullscreen editor ───────────────────────────────────
  const [editorFull, setEditorFull] = useState(false)

  // ── Stdin panel ───────────────────────────────────────────────────────────
  const [stdin, setStdin] = useState('')
  const [showStdin, setShowStdin] = useState(false)

  // ── Timer ─────────────────────────────────────────────────────────────────
  const { fmt: timerFmt, reset: resetTimer } = useTimer(true)

  // ── Data fetching ─────────────────────────────────────────────────────────
  const { data: languages = [] } = useQuery({
    queryKey: ['coding-languages'],
    queryFn: codingService.getLanguages,
    staleTime: Infinity,
  })

  const { data: questions = [], isLoading: qLoading } = useQuery({
    queryKey: ['coding-questions'],
    queryFn: () => interviewService.getQuestions({ interview_type: 'coding', limit: 20 }),
  })

  const currentQuestion: Question | undefined = questions[questionIdx]

  // Set starter code when question or language changes
  useEffect(() => {
    if (!currentQuestion) return
    const lang = languages.find((l: LanguageInfo) => l.id === selectedLang)
    setCode(currentQuestion.starter_code || lang?.default_snippet || '')
    setExecResult(null)
    setReviewResult(null)
    resetTimer()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentQuestion?.id, selectedLang])

  // ── Mutations ─────────────────────────────────────────────────────────────
  const runMutation = useMutation({
    mutationFn: (payload: { source_code: string; language: string; question_id?: string; stdin?: string }) =>
      codingService.runCode(payload),
    onSuccess: (result) => {
      setExecResult(result)
      setReviewResult(null)
    },
  })

  const reviewMutation = useMutation({
    mutationFn: () =>
      codingService.reviewCode({
        question_id: currentQuestion!.id,
        language: selectedLang,
        source_code: code,
        execution_result: execResult ?? undefined,
      }),
    onSuccess: setReviewResult,
  })

  // ── Submit answer to session ──────────────────────────────────────────────
  const submitMutation = useMutation({
    mutationFn: () =>
      interviewService.submitAnswer({
        session_id: sessionId!,
        question_id: currentQuestion!.id,
        answer_code: code,
        language: selectedLang,
      }),
    onSuccess: () => {
      if (questionIdx + 1 < questions.length) {
        setQuestionIdx((i) => i + 1)
      } else {
        navigate(sessionId ? `/interviews/${sessionId}` : '/interviews')
      }
    },
  })

  const handleRun = useCallback(() => {
    if (!currentQuestion || !code.trim()) return
    runMutation.mutate({
      source_code: code,
      language: selectedLang,
      question_id: currentQuestion.id,
      stdin: stdin || undefined,
    })
  }, [currentQuestion, code, selectedLang, stdin, runMutation])

  const langOptions = languages.map((l: LanguageInfo) => ({ value: l.id, label: l.label }))

  if (qLoading) {
    return (
      <div className="flex items-center justify-center h-60 text-muted-foreground">
        Loading questions…
      </div>
    )
  }

  if (!questions.length) {
    return (
      <div className="flex flex-col items-center justify-center h-60 text-muted-foreground gap-3">
        <p>No coding questions found.</p>
        <p className="text-sm">Seed the database or add questions via the admin panel.</p>
        <Button variant="outline" onClick={() => navigate('/interviews')}>Back</Button>
      </div>
    )
  }

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col overflow-hidden">
      {/* ── Top bar ────────────────────────────────────────────────────────── */}
      <div className="flex items-center gap-3 px-4 py-2.5 border-b border-border bg-card/80 backdrop-blur-sm flex-shrink-0">
        <Button variant="ghost" size="sm" onClick={() => navigate('/interviews')}>
          <ChevronLeft className="w-4 h-4" />
        </Button>

        {/* Question navigator */}
        <div className="flex items-center gap-2">
          <Button
            variant="ghost" size="icon"
            disabled={questionIdx === 0}
            onClick={() => { setQuestionIdx((i) => i - 1); setExecResult(null); setReviewResult(null) }}
          >
            <ChevronLeft className="w-4 h-4" />
          </Button>
          <span className="text-sm font-medium text-foreground">
            {questionIdx + 1} / {questions.length}
          </span>
          <Button
            variant="ghost" size="icon"
            disabled={questionIdx === questions.length - 1}
            onClick={() => { setQuestionIdx((i) => i + 1); setExecResult(null); setReviewResult(null) }}
          >
            <ChevronRight className="w-4 h-4" />
          </Button>
        </div>

        <div className="h-4 w-px bg-border" />

        {/* Language selector */}
        <div className="w-44">
          <Select
            value={selectedLang}
            onChange={(e) => setSelectedLang(e.target.value)}
            options={langOptions.length ? langOptions : [{ value: 'python', label: 'Python 3' }]}
          />
        </div>

        <div className="flex-1" />

        {/* Timer */}
        <div className="flex items-center gap-1.5 text-sm text-muted-foreground font-mono">
          <Clock className="w-3.5 h-3.5" />
          {timerFmt}
        </div>

        {/* Run button */}
        <Button
          onClick={handleRun}
          loading={runMutation.isPending}
          disabled={!code.trim()}
          size="sm"
        >
          <Play className="w-3.5 h-3.5" /> Run
        </Button>

        {/* AI Review button */}
        <Button
          variant="outline"
          size="sm"
          onClick={() => reviewMutation.mutate()}
          loading={reviewMutation.isPending}
          disabled={!execResult}
          title={!execResult ? 'Run code first to enable AI review' : 'Get AI code review'}
        >
          <BrainCircuit className="w-3.5 h-3.5" /> Review
        </Button>

        {/* Submit (only in session) */}
        {sessionId && (
          <Button
            variant="secondary"
            size="sm"
            onClick={() => submitMutation.mutate()}
            loading={submitMutation.isPending}
          >
            Submit →
          </Button>
        )}

        <Button
          variant="ghost" size="icon"
          title="Toggle fullscreen editor"
          onClick={() => setEditorFull((f) => !f)}
        >
          <Maximize2 className="w-4 h-4" />
        </Button>
      </div>

      {/* ── Main split pane ─────────────────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden">

        {/* LEFT — Question panel (hidden in fullscreen) */}
        <AnimatePresence initial={false}>
          {!editorFull && (
            <motion.aside
              key="question-panel"
              initial={{ width: 0, opacity: 0 }}
              animate={{ width: '38%', opacity: 1 }}
              exit={{ width: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="border-r border-border flex flex-col overflow-hidden flex-shrink-0"
            >
              <div className="flex-1 overflow-y-auto p-5">
                {currentQuestion && (
                  <div className="space-y-4">
                    {/* Title & badges */}
                    <div>
                      <h2 className="text-base font-bold text-foreground leading-snug mb-3">
                        {currentQuestion.text}
                      </h2>
                      <div className="flex flex-wrap gap-2">
                        <Badge variant={DIFFICULTY_VARIANT[currentQuestion.difficulty]}>
                          {currentQuestion.difficulty}
                        </Badge>
                        <Badge variant="info">{currentQuestion.category}</Badge>
                        {currentQuestion.time_complexity && (
                          <Badge variant="secondary">
                            Time: {currentQuestion.time_complexity}
                          </Badge>
                        )}
                        {currentQuestion.space_complexity && (
                          <Badge variant="secondary">
                            Space: {currentQuestion.space_complexity}
                          </Badge>
                        )}
                      </div>
                    </div>

                    {/* Tags */}
                    {currentQuestion.tags && currentQuestion.tags.length > 0 && (
                      <div className="flex flex-wrap gap-1.5">
                        {currentQuestion.tags.map((tag) => (
                          <span
                            key={tag}
                            className="inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full bg-secondary text-secondary-foreground"
                          >
                            <Tag className="w-2.5 h-2.5" />
                            {tag}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Test cases preview */}
                    {currentQuestion.test_cases && currentQuestion.test_cases.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
                          Example Test Cases
                        </p>
                        <div className="space-y-2">
                          {currentQuestion.test_cases.slice(0, 3).map((tc, i) => (
                            <div key={i} className="font-mono text-xs bg-secondary/50 rounded-lg p-3 space-y-1">
                              <p>
                                <span className="text-muted-foreground">Input:   </span>
                                <span className="text-foreground">{tc.input || '(none)'}</span>
                              </p>
                              <p>
                                <span className="text-muted-foreground">Output:  </span>
                                <span className="text-green-300">{tc.output}</span>
                              </p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Follow-up questions (revealed after running) */}
                    {execResult && currentQuestion.follow_up_questions?.length && (
                      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                        <p className="text-xs font-semibold text-yellow-400 uppercase tracking-wider mb-2">
                          Follow-up Questions
                        </p>
                        {currentQuestion.follow_up_questions.map((q, i) => (
                          <p key={i} className="text-sm text-muted-foreground flex gap-2 mb-1">
                            <span className="text-yellow-400">?</span>{q}
                          </p>
                        ))}
                      </motion.div>
                    )}
                  </div>
                )}
              </div>

              {/* stdin toggle */}
              <div className="border-t border-border flex-shrink-0">
                <button
                  className="w-full flex items-center gap-2 px-4 py-2 text-xs text-muted-foreground hover:text-foreground transition-colors"
                  onClick={() => setShowStdin((s) => !s)}
                >
                  <ChevronDown className={`w-3.5 h-3.5 transition-transform ${showStdin ? 'rotate-180' : ''}`} />
                  Custom stdin (free-run)
                </button>
                <AnimatePresence>
                  {showStdin && (
                    <motion.div
                      initial={{ height: 0 }} animate={{ height: 'auto' }} exit={{ height: 0 }}
                      className="overflow-hidden"
                    >
                      <textarea
                        value={stdin}
                        onChange={(e) => setStdin(e.target.value)}
                        placeholder="Type stdin here…"
                        rows={3}
                        className="w-full bg-secondary/30 border-0 border-t border-border px-4 py-2 text-xs font-mono text-foreground placeholder:text-muted-foreground focus:outline-none resize-none"
                      />
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </motion.aside>
          )}
        </AnimatePresence>

        {/* RIGHT — Editor + Results */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Monaco Editor — top half */}
          <div className="flex-1 overflow-hidden">
            <CodeEditor
              value={code}
              onChange={setCode}
              language={selectedLang}
              height="100%"
              onRun={handleRun}
              className="h-full border-0 rounded-none"
            />
          </div>

          {/* Results panel — bottom half (collapsible) */}
          <div className="h-[45%] border-t border-border overflow-y-auto bg-background flex-shrink-0">
            <div className="p-4">
              <CodeResultPanel
                execution={execResult}
                review={reviewResult}
                isRunning={runMutation.isPending}
                isReviewing={reviewMutation.isPending}
              />
            </div>
          </div>
        </div>

      </div>
    </div>
  )
}
