// ai-interview-coach/frontend/src/pages/VoiceInterviewPage.tsx
//
// Real-time voice interview experience:
//   1. Config screen → choose type, role, difficulty, questions
//   2. Interview arena:
//      ─ AI question card (text + optional TTS auto-play)
//      ─ Waveform + record button (hold or click-to-toggle)
//      ─ Live transcript strip
//      ─ Evaluation panel after each answer
//   3. Summary screen with aggregate scores
//
import { useState, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Mic, MicOff, SkipForward, Square,
  Trophy, BrainCircuit, ChevronRight,
  Volume2, VolumeX, Loader2,
} from 'lucide-react'

import { useVoiceInterview, type ServerMessage, type VoiceConfig } from '@/hooks/useVoiceInterview'
import VoiceWaveform from '@/components/interview/VoiceWaveform'
import { Button } from '@/components/ui/button'
import { Select } from '@/components/ui/select'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { scoreColor } from '@/utils/format'

// ── Constants ─────────────────────────────────────────────────────────────────

const PHASE_LABELS: Record<string, string> = {
  idle:        'Ready to start',
  connecting:  'Connecting…',
  ready:       'Starting…',
  listening:   'Listening…',
  processing:  'Processing…',
  speaking:    'AI is speaking…',
  complete:    'Session complete',
  error:       'Connection error',
}

const PHASE_COLORS: Record<string, string> = {
  idle:       'text-muted-foreground',
  connecting: 'text-yellow-400',
  ready:      'text-blue-400',
  listening:  'text-green-400',
  processing: 'text-yellow-400',
  speaking:   'text-violet-400',
  complete:   'text-green-400',
  error:      'text-red-400',
}

const SCORE_LABELS = [
  { key: 'technical_accuracy', label: 'Technical' },
  { key: 'communication',      label: 'Communication' },
  { key: 'confidence',         label: 'Confidence' },
  { key: 'problem_solving',    label: 'Problem Solving' },
  { key: 'clarity',            label: 'Clarity' },
  { key: 'grammar',            label: 'Grammar' },
  { key: 'completeness',       label: 'Completeness' },
]

// ── Sub-components ────────────────────────────────────────────────────────────

function ConfigScreen({ onStart }: { onStart: (cfg: VoiceConfig) => void }) {
  const [cfg, setCfg] = useState<VoiceConfig>({
    interview_type: 'hr',
    difficulty: 'medium',
    role: '',
    company: '',
    num_questions: 5,
    tts_enabled: true,
    tts_voice: 'alloy',
  })

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
      className="max-w-md mx-auto space-y-6"
    >
      <div className="text-center">
        <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center mx-auto mb-4">
          <Mic className="w-8 h-8 text-primary" />
        </div>
        <h2 className="text-2xl font-bold text-foreground">Voice Interview</h2>
        <p className="text-muted-foreground mt-1 text-sm">
          The AI will ask questions aloud. Answer by speaking naturally.
        </p>
      </div>

      <Card>
        <CardContent className="p-5 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-muted-foreground mb-1.5">Type</label>
              <Select
                value={cfg.interview_type}
                onChange={(e) => setCfg((c) => ({ ...c, interview_type: e.target.value }))}
                options={[
                  { value: 'hr',          label: 'HR' },
                  { value: 'technical',   label: 'Technical' },
                  { value: 'behavioral',  label: 'Behavioral' },
                  { value: 'aptitude',    label: 'Aptitude' },
                ]}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-muted-foreground mb-1.5">Difficulty</label>
              <Select
                value={cfg.difficulty}
                onChange={(e) => setCfg((c) => ({ ...c, difficulty: e.target.value }))}
                options={[
                  { value: 'easy',   label: 'Easy' },
                  { value: 'medium', label: 'Medium' },
                  { value: 'hard',   label: 'Hard' },
                ]}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-muted-foreground mb-1.5">Target Role (optional)</label>
            <input
              type="text"
              value={cfg.role}
              onChange={(e) => setCfg((c) => ({ ...c, role: e.target.value }))}
              placeholder="e.g. Software Engineer"
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-muted-foreground mb-1.5">Questions</label>
              <Select
                value={String(cfg.num_questions)}
                onChange={(e) => setCfg((c) => ({ ...c, num_questions: Number(e.target.value) }))}
                options={[3, 5, 7, 10].map((n) => ({ value: String(n), label: `${n} questions` }))}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-muted-foreground mb-1.5">AI Voice</label>
              <Select
                value={cfg.tts_voice}
                onChange={(e) => setCfg((c) => ({ ...c, tts_voice: e.target.value }))}
                options={[
                  { value: 'alloy',   label: 'Alloy (neutral)' },
                  { value: 'echo',    label: 'Echo (male)' },
                  { value: 'fable',   label: 'Fable (british)' },
                  { value: 'onyx',    label: 'Onyx (deep)' },
                  { value: 'nova',    label: 'Nova (female)' },
                  { value: 'shimmer', label: 'Shimmer (soft)' },
                ]}
              />
            </div>
          </div>

          <div className="flex items-center gap-3 p-3 rounded-lg bg-secondary/50">
            <button
              onClick={() => setCfg((c) => ({ ...c, tts_enabled: !c.tts_enabled }))}
              className={`w-10 h-5 rounded-full transition-colors flex-shrink-0 ${
                cfg.tts_enabled ? 'bg-primary' : 'bg-muted'
              }`}
            >
              <span className={`block w-4 h-4 rounded-full bg-white shadow transition-transform mx-0.5 ${
                cfg.tts_enabled ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
            <span className="text-sm text-foreground">
              {cfg.tts_enabled ? 'AI speaks questions aloud (TTS)' : 'Text-only mode'}
            </span>
          </div>
        </CardContent>
      </Card>

      <Button className="w-full" size="lg" onClick={() => onStart(cfg)}>
        <Mic className="w-4 h-4" /> Start Voice Interview
      </Button>

      <p className="text-xs text-muted-foreground text-center">
        Microphone permission required · Requires OpenAI API key for TTS + transcription
      </p>
    </motion.div>
  )
}

// ── Evaluation mini-card ──────────────────────────────────────────────────────

function EvalCard({ evaluation }: { evaluation: Record<string, unknown> }) {
  const scores = evaluation.scores as Record<string, number>
  const overall = scores?.overall ?? 0

  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}>
      <Card className="border-primary/30 bg-primary/5">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center justify-between text-sm">
            <span>Evaluation</span>
            <span className={`text-xl font-bold ${scoreColor(overall)}`}>
              {(overall * 10).toFixed(0)}%
            </span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {/* Score bars */}
          <div className="grid grid-cols-2 gap-2">
            {SCORE_LABELS.map(({ key, label }) => (
              <div key={key}>
                <div className="flex justify-between text-xs mb-0.5">
                  <span className="text-muted-foreground">{label}</span>
                  <span className={scoreColor(scores?.[key] ?? 0)}>
                    {((scores?.[key] ?? 0) * 10).toFixed(0)}%
                  </span>
                </div>
                <Progress value={(scores?.[key] ?? 0) * 10} className="h-1" />
              </div>
            ))}
          </div>

          {/* Feedback */}
          <p className="text-xs text-muted-foreground italic border-l-2 border-primary/50 pl-2">
            {evaluation.detailed_feedback as string}
          </p>

          {/* Ideal answer */}
          {evaluation.ideal_answer && (
            <div>
              <p className="text-xs font-semibold text-primary uppercase mb-1">Ideal Answer</p>
              <p className="text-xs text-muted-foreground bg-secondary/50 rounded p-2">
                {evaluation.ideal_answer as string}
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}

// ── Summary screen ────────────────────────────────────────────────────────────

function SummaryScreen({
  summary,
  onRestart,
  onDashboard,
}: {
  summary: Record<string, unknown>
  onRestart: () => void
  onDashboard: () => void
}) {
  const avg = summary.average_score as number ?? 0
  const duration = summary.duration_seconds as number ?? 0
  const mins = Math.floor(duration / 60)
  const secs = duration % 60

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
      className="max-w-lg mx-auto space-y-6"
    >
      <div className="text-center">
        <Trophy className="w-16 h-16 text-yellow-400 mx-auto mb-4" />
        <h2 className="text-3xl font-bold text-foreground">Interview Complete!</h2>
        <p className="text-muted-foreground mt-1">
          {summary.total_questions as number} questions · {mins}m {secs}s
        </p>
      </div>

      <Card>
        <CardContent className="p-6 text-center">
          <div className={`text-6xl font-bold mb-2 ${scoreColor(avg)}`}>
            {(avg * 10).toFixed(0)}%
          </div>
          <p className="text-muted-foreground text-sm">Average Score</p>
          <Progress value={avg * 10} className="mt-4 h-3" />
        </CardContent>
      </Card>

      <div className="grid md:grid-cols-2 gap-4">
        {(summary.strengths as string[])?.length > 0 && (
          <Card>
            <CardHeader className="pb-2"><CardTitle className="text-green-400 text-sm">💪 Strengths</CardTitle></CardHeader>
            <CardContent className="space-y-1">
              {(summary.strengths as string[]).map((s, i) => (
                <p key={i} className="text-xs text-foreground flex gap-1.5">
                  <span className="text-green-400 flex-shrink-0">✓</span>{s}
                </p>
              ))}
            </CardContent>
          </Card>
        )}
        {(summary.weaknesses as string[])?.length > 0 && (
          <Card>
            <CardHeader className="pb-2"><CardTitle className="text-red-400 text-sm">🎯 Improve</CardTitle></CardHeader>
            <CardContent className="space-y-1">
              {(summary.weaknesses as string[]).map((w, i) => (
                <p key={i} className="text-xs text-foreground flex gap-1.5">
                  <span className="text-red-400 flex-shrink-0">▸</span>{w}
                </p>
              ))}
            </CardContent>
          </Card>
        )}
      </div>

      {(summary.recommendations as string[])?.length > 0 && (
        <Card>
          <CardHeader className="pb-2"><CardTitle className="text-sm">💡 Recommendations</CardTitle></CardHeader>
          <CardContent className="space-y-1">
            {(summary.recommendations as string[]).map((r, i) => (
              <p key={i} className="text-xs text-foreground">{r}</p>
            ))}
          </CardContent>
        </Card>
      )}

      <div className="flex gap-3">
        <Button variant="outline" className="flex-1" onClick={onRestart}>Try Again</Button>
        <Button className="flex-1" onClick={onDashboard}>Go to Dashboard</Button>
      </div>
    </motion.div>
  )
}

// ── Main page ─────────────────────────────────────────────────────────────────

export default function VoiceInterviewPage() {
  const navigate = useNavigate()
  const [screen, setScreen] = useState<'config' | 'interview' | 'summary'>('config')
  const [config, setConfig] = useState<VoiceConfig>({})
  const [messages, setMessages] = useState<ServerMessage[]>([])
  const [currentQuestion, setCurrentQuestion] = useState('')
  const [questionNum, setQuestionNum] = useState(0)
  const [totalQuestions, setTotalQuestions] = useState(5)
  const [transcript, setTranscript] = useState('')
  const [lastEval, setLastEval] = useState<Record<string, unknown> | null>(null)
  const [summary, setSummary] = useState<Record<string, unknown> | null>(null)
  const [ttsEnabled, setTtsEnabled] = useState(true)
  const [error, setError] = useState('')

  const handleMessage = useCallback((msg: ServerMessage) => {
    setMessages((prev) => [...prev, msg])

    if (msg.type === 'ai_question' || msg.type === 'ready') {
      setCurrentQuestion(msg.text as string)
      setQuestionNum(msg.question_num as number)
      setTotalQuestions(msg.total as number)
      setTranscript('')
      setLastEval(null)
    } else if (msg.type === 'transcript') {
      setTranscript(msg.text as string)
    } else if (msg.type === 'evaluation') {
      setLastEval(msg as Record<string, unknown>)
    } else if (msg.type === 'session_complete') {
      setSummary(msg as Record<string, unknown>)
      setScreen('summary')
    } else if (msg.type === 'error') {
      setError(msg.detail as string)
    }
  }, [])

  const vi = useVoiceInterview({
    onMessage: handleMessage,
    onError: setError,
  })

  const handleStart = (cfg: VoiceConfig) => {
    setConfig(cfg)
    setTtsEnabled(cfg.tts_enabled ?? true)
    setScreen('interview')
    setMessages([])
    setCurrentQuestion('')
    setQuestionNum(0)
    setLastEval(null)
    setSummary(null)
    setError('')

    const token = localStorage.getItem('access_token') ?? ''
    vi.connect(token, cfg)
  }

  const handleEnd = () => {
    vi.endSession()
    vi.disconnect()
  }

  const handleRestart = () => {
    vi.disconnect()
    setScreen('config')
    setMessages([])
    setCurrentQuestion('')
    setLastEval(null)
    setSummary(null)
    setError('')
  }

  const isListening = vi.phase === 'listening'
  const isProcessing = vi.phase === 'processing' || vi.phase === 'connecting' || vi.phase === 'ready'
  const isSpeaking = vi.phase === 'speaking'

  if (screen === 'config') {
    return (
      <div className="max-w-2xl mx-auto py-8 px-4 animate-fade-in">
        <ConfigScreen onStart={handleStart} />
      </div>
    )
  }

  if (screen === 'summary' && summary) {
    return (
      <div className="max-w-2xl mx-auto py-8 px-4 animate-fade-in">
        <SummaryScreen
          summary={summary}
          onRestart={handleRestart}
          onDashboard={() => navigate('/dashboard')}
        />
      </div>
    )
  }

  // ── Interview arena ───────────────────────────────────────────────────────
  return (
    <div className="max-w-2xl mx-auto py-6 px-4 space-y-5 animate-fade-in">

      {/* Top bar */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-foreground">Voice Interview</h2>
          <p className={`text-xs mt-0.5 ${PHASE_COLORS[vi.phase] ?? 'text-muted-foreground'}`}>
            {PHASE_LABELS[vi.phase] ?? vi.phase}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setTtsEnabled((t) => !t)}
            className="p-2 rounded-lg text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            title={ttsEnabled ? 'Mute AI voice' : 'Unmute AI voice'}
          >
            {ttsEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
          </button>
          <Button variant="outline" size="sm" onClick={handleEnd}>
            <Square className="w-3 h-3" /> End
          </Button>
        </div>
      </div>

      {/* Progress */}
      {totalQuestions > 0 && (
        <div>
          <div className="flex justify-between text-xs text-muted-foreground mb-1.5">
            <span>Question {questionNum} of {totalQuestions}</span>
            <span>{Math.round((questionNum / totalQuestions) * 100)}%</span>
          </div>
          <Progress value={(questionNum / totalQuestions) * 100} className="h-1.5" />
        </div>
      )}

      {/* Error banner */}
      {error && (
        <div className="p-3 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">
          {error}
          <button className="ml-2 underline text-xs" onClick={() => setError('')}>dismiss</button>
        </div>
      )}

      {/* Question card */}
      <AnimatePresence mode="wait">
        {currentQuestion ? (
          <motion.div
            key={currentQuestion}
            initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
          >
            <Card className={isSpeaking ? 'border-violet-500/40 bg-violet-500/5' : ''}>
              <CardContent className="p-6">
                <div className="flex items-start gap-3">
                  <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <BrainCircuit className="w-4 h-4 text-primary" />
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground mb-1">AI Interviewer</p>
                    <p className="text-foreground leading-relaxed">{currentQuestion}</p>
                  </div>
                </div>
                {isSpeaking && (
                  <div className="flex items-center gap-2 mt-3 text-xs text-violet-400">
                    <VoiceWaveform active size="sm" />
                    <span>Speaking…</span>
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>
        ) : (
          <motion.div
            key="waiting"
            initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            className="flex items-center justify-center h-32 text-muted-foreground"
          >
            <Loader2 className="w-5 h-5 animate-spin mr-2" />
            <span className="text-sm">Preparing your interview…</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Microphone arena */}
      <div className="flex flex-col items-center gap-4 py-6">
        {/* Waveform */}
        <VoiceWaveform active={isListening} size="lg" />

        {/* Big mic button */}
        <button
          onClick={isListening ? vi.stopRecording : vi.startRecording}
          disabled={isProcessing || isSpeaking || !currentQuestion}
          className={`
            w-20 h-20 rounded-full flex items-center justify-center transition-all
            focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-primary/50
            disabled:opacity-40 disabled:cursor-not-allowed
            ${isListening
              ? 'bg-red-500 hover:bg-red-600 shadow-[0_0_30px_rgba(239,68,68,0.5)] scale-110'
              : 'bg-primary hover:bg-primary/90 shadow-[0_0_20px_rgba(59,130,246,0.4)]'
            }
          `}
          aria-label={isListening ? 'Stop recording' : 'Start recording'}
        >
          {isListening
            ? <MicOff className="w-8 h-8 text-white" />
            : <Mic className="w-8 h-8 text-white" />
          }
        </button>

        <p className="text-xs text-muted-foreground">
          {isListening
            ? 'Click to stop — answer will be evaluated'
            : isProcessing
              ? 'Processing…'
              : isSpeaking
                ? 'AI is speaking — wait…'
                : 'Click to start answering'
          }
        </p>

        {/* Skip button */}
        <button
          onClick={vi.skip}
          disabled={isProcessing || !currentQuestion}
          className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground disabled:opacity-40 transition-colors"
        >
          <SkipForward className="w-3.5 h-3.5" /> Skip this question
        </button>
      </div>

      {/* Live transcript */}
      <AnimatePresence>
        {transcript && (
          <motion.div
            initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="overflow-hidden"
          >
            <div className="p-4 rounded-xl border border-border bg-secondary/30">
              <p className="text-xs text-muted-foreground mb-1.5 uppercase tracking-wider">Your answer (transcript)</p>
              <p className="text-sm text-foreground leading-relaxed">{transcript}</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Last evaluation */}
      <AnimatePresence>
        {lastEval && <EvalCard evaluation={lastEval} />}
      </AnimatePresence>

    </div>
  )
}
