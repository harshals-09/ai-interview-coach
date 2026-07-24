// ai-interview-coach/frontend/src/pages/InterviewSessionPage.tsx
// The live interview experience — question → answer → AI evaluation
import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, Mic, MicOff, CheckCircle, ChevronRight, Trophy, Lightbulb, AlertTriangle } from 'lucide-react'

import { interviewService } from '@/services/interviewService'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { scoreColor, scoreBg, difficultyColor } from '@/utils/format'
import type { InterviewAnswer, Question } from '@/types'

export default function InterviewSessionPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()
  const qc = useQueryClient()

  const { data: session, isLoading } = useQuery({
    queryKey: ['session', sessionId],
    queryFn: () => interviewService.getSession(sessionId!),
    refetchInterval: false,
  })

  const { data: questions = [] } = useQuery({
    queryKey: ['questions', session?.interview_type, session?.difficulty],
    queryFn: () => interviewService.getQuestions({
      interview_type: session!.interview_type,
      difficulty: session!.difficulty,
      limit: session!.total_questions || 5,
    }),
    enabled: !!session,
  })

  const [currentIdx, setCurrentIdx] = useState(0)
  const [answer, setAnswer] = useState('')
  const [lastEval, setLastEval] = useState<InterviewAnswer | null>(null)
  const [completed, setCompleted] = useState(false)
  const [recording, setRecording] = useState(false)
  const mediaRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])

  const submitMutation = useMutation({
    mutationFn: interviewService.submitAnswer,
    onSuccess: (data) => {
      setLastEval(data)
      qc.invalidateQueries({ queryKey: ['session', sessionId] })
    },
  })

  const completeMutation = useMutation({
    mutationFn: () => interviewService.completeSession(sessionId!),
    onSuccess: () => {
      setCompleted(true)
      qc.invalidateQueries({ queryKey: ['sessions'] })
    },
  })

  const currentQuestion: Question | undefined = questions[currentIdx]
  const progress = questions.length > 0 ? (currentIdx / questions.length) * 100 : 0

  const handleSubmit = async () => {
    if (!currentQuestion || !answer.trim()) return
    await submitMutation.mutateAsync({
      session_id: sessionId!,
      question_id: currentQuestion.id,
      answer_text: answer,
    })
  }

  const handleNext = () => {
    setLastEval(null)
    setAnswer('')
    if (currentIdx + 1 >= questions.length) {
      completeMutation.mutate()
    } else {
      setCurrentIdx((i) => i + 1)
    }
  }

  // Voice recording
  const toggleRecording = async () => {
    if (recording) {
      mediaRef.current?.stop()
      setRecording(false)
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mr = new MediaRecorder(stream)
      mediaRef.current = mr
      chunksRef.current = []
      mr.ondataavailable = (e) => chunksRef.current.push(e.data)
      mr.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        const file = new File([blob], 'answer.webm', { type: 'audio/webm' })
        try {
          const { transcript } = await interviewService.transcribeAudio(file)
          setAnswer((prev) => prev + (prev ? ' ' : '') + transcript)
        } catch { /* whisper unavailable */ }
        stream.getTracks().forEach((t) => t.stop())
      }
      mr.start()
      setRecording(true)
    } catch { /* permission denied */ }
  }

  if (isLoading) {
    return <div className="flex items-center justify-center h-60 text-muted-foreground">Loading session…</div>
  }

  if (!session) {
    return <div className="text-center text-muted-foreground py-20">Session not found.</div>
  }

  // ── Completed screen ───────────────────────────────────────────────────────
  if (completed || session.status === 'completed') {
    const s = session
    return (
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
        className="max-w-2xl mx-auto space-y-6">
        <div className="text-center py-8">
          <Trophy className="w-16 h-16 text-yellow-400 mx-auto mb-4" />
          <h2 className="text-3xl font-bold text-foreground mb-2">Interview Complete!</h2>
          <p className="text-muted-foreground">Here's your performance summary</p>
        </div>

        {s.overall_score != null && (
          <Card>
            <CardContent className="p-6 text-center">
              <div className={`text-6xl font-bold mb-2 ${scoreColor(s.overall_score)}`}>
                {(s.overall_score * 10).toFixed(0)}%
              </div>
              <p className="text-muted-foreground">Overall Score</p>
              <Progress value={s.overall_score * 10} className="mt-4 h-3" />
            </CardContent>
          </Card>
        )}

        <div className="grid md:grid-cols-2 gap-4">
          {s.strengths?.length ? (
            <Card>
              <CardHeader><CardTitle className="text-green-400 flex items-center gap-2"><CheckCircle className="w-4 h-4" />Strengths</CardTitle></CardHeader>
              <CardContent className="space-y-2">
                {s.strengths.map((str, i) => (
                  <p key={i} className="text-sm text-foreground flex gap-2"><span className="text-green-400">✓</span>{str}</p>
                ))}
              </CardContent>
            </Card>
          ) : null}
          {s.weaknesses?.length ? (
            <Card>
              <CardHeader><CardTitle className="text-red-400 flex items-center gap-2"><AlertTriangle className="w-4 h-4" />Areas to Improve</CardTitle></CardHeader>
              <CardContent className="space-y-2">
                {s.weaknesses.map((w, i) => (
                  <p key={i} className="text-sm text-foreground flex gap-2"><span className="text-red-400">✗</span>{w}</p>
                ))}
              </CardContent>
            </Card>
          ) : null}
        </div>

        {s.recommendations?.length ? (
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Lightbulb className="w-4 h-4 text-yellow-400" />Recommendations</CardTitle></CardHeader>
            <CardContent className="space-y-2">
              {s.recommendations.map((r, i) => (
                <p key={i} className="text-sm text-foreground flex gap-2">💡 {r}</p>
              ))}
            </CardContent>
          </Card>
        ) : null}

        <div className="flex gap-3">
          <Button variant="outline" className="flex-1" onClick={() => navigate('/interviews')}>Back to Interviews</Button>
          <Button className="flex-1" onClick={() => navigate('/analytics')}>View Analytics</Button>
        </div>
      </motion.div>
    )
  }

  // ── Active interview ───────────────────────────────────────────────────────
  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <h2 className="font-semibold text-foreground">{session.title}</h2>
          <span className="text-sm text-muted-foreground">
            {currentIdx + 1} / {questions.length}
          </span>
        </div>
        <Progress value={progress} className="h-2" />
      </div>

      {/* Question */}
      {currentQuestion ? (
        <AnimatePresence mode="wait">
          <motion.div
            key={currentIdx}
            initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}
          >
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center gap-2 mb-4">
                  <Badge variant="info">{currentQuestion.category}</Badge>
                  <Badge variant="outline" className={difficultyColor[currentQuestion.difficulty]}>
                    {currentQuestion.difficulty}
                  </Badge>
                </div>
                <p className="text-foreground text-lg leading-relaxed">{currentQuestion.text}</p>
              </CardContent>
            </Card>
          </motion.div>
        </AnimatePresence>
      ) : (
        <div className="text-muted-foreground text-center py-8">
          No questions found for this type. Add questions via the admin panel.
        </div>
      )}

      {/* Answer area (hidden after evaluation shown) */}
      {!lastEval && currentQuestion && (
        <div className="space-y-3">
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Type your answer here… Be thorough, use examples, explain your reasoning."
            rows={6}
            className="w-full rounded-xl border border-input bg-background px-4 py-3 text-sm text-foreground placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring resize-none"
          />
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleRecording}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                recording
                  ? 'bg-red-500/20 text-red-400 border border-red-500/30 animate-pulse-ring'
                  : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'
              }`}
            >
              {recording ? <><MicOff className="w-4 h-4" />Stop Recording</> : <><Mic className="w-4 h-4" />Voice Answer</>}
            </button>
            <div className="flex-1" />
            <Button
              onClick={handleSubmit}
              disabled={!answer.trim() || submitMutation.isPending}
              loading={submitMutation.isPending}
            >
              <Send className="w-4 h-4" /> Evaluate Answer
            </Button>
          </div>
        </div>
      )}

      {/* Evaluation result */}
      <AnimatePresence>
        {lastEval?.evaluation && (
          <motion.div
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            className="space-y-4"
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  AI Evaluation
                  <span className={`ml-auto text-2xl font-bold ${scoreColor(lastEval.evaluation.scores.overall)}`}>
                    {(lastEval.evaluation.scores.overall * 10).toFixed(0)}%
                  </span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-5">
                {/* Score breakdown */}
                <div className="grid grid-cols-2 gap-3">
                  {Object.entries(lastEval.evaluation.scores).filter(([k]) => k !== 'overall').map(([key, val]) => (
                    <div key={key} className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className="text-muted-foreground capitalize">{key.replace(/_/g, ' ')}</span>
                        <span className={scoreColor(val as number)}>{((val as number) * 10).toFixed(0)}%</span>
                      </div>
                      <Progress value={(val as number) * 10} className="h-1.5" />
                    </div>
                  ))}
                </div>

                {/* Narrative */}
                <p className="text-sm text-muted-foreground border-l-2 border-primary pl-4 italic">
                  {lastEval.evaluation.detailed_feedback}
                </p>

                {/* Strengths & Weaknesses */}
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <h4 className="text-xs font-semibold text-green-400 uppercase mb-2">Strengths</h4>
                    {lastEval.evaluation.strengths.map((s, i) => (
                      <p key={i} className="text-sm text-foreground flex gap-2 mb-1"><span className="text-green-400">✓</span>{s}</p>
                    ))}
                  </div>
                  <div>
                    <h4 className="text-xs font-semibold text-red-400 uppercase mb-2">Improve</h4>
                    {lastEval.evaluation.weaknesses.map((w, i) => (
                      <p key={i} className="text-sm text-foreground flex gap-2 mb-1"><span className="text-red-400">▸</span>{w}</p>
                    ))}
                  </div>
                </div>

                {/* Ideal answer */}
                <div>
                  <h4 className="text-xs font-semibold text-primary uppercase mb-2">Ideal Answer</h4>
                  <p className="text-sm text-muted-foreground bg-primary/5 rounded-lg p-3 border border-primary/20">
                    {lastEval.evaluation.ideal_answer}
                  </p>
                </div>

                {/* Follow-up questions */}
                {lastEval.evaluation.follow_up_questions.length > 0 && (
                  <div>
                    <h4 className="text-xs font-semibold text-yellow-400 uppercase mb-2">Follow-up Questions</h4>
                    {lastEval.evaluation.follow_up_questions.map((q, i) => (
                      <p key={i} className="text-sm text-foreground flex gap-2 mb-1"><span className="text-yellow-400">?</span>{q}</p>
                    ))}
                  </div>
                )}

                <Button className="w-full" onClick={handleNext} loading={completeMutation.isPending}>
                  {currentIdx + 1 >= questions.length ? 'Finish Interview' : 'Next Question'}
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
