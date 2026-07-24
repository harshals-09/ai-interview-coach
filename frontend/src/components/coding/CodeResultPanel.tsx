// ai-interview-coach/frontend/src/components/coding/CodeResultPanel.tsx
// Displays test results, stdout/stderr, and the AI code review.
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle, XCircle, Clock, AlertTriangle, Lightbulb, Zap, Code2 } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import CodeEditor from './CodeEditor'
import { scoreColor } from '@/utils/format'
import type { CodeExecutionResult, CodeReviewResult } from '@/types'

interface Props {
  execution: CodeExecutionResult | null
  review: CodeReviewResult | null
  isRunning: boolean
  isReviewing: boolean
}

const STATUS_COLORS: Record<string, string> = {
  accepted: 'text-green-400',
  wrong_answer: 'text-red-400',
  time_limit_exceeded: 'text-yellow-400',
  runtime_error: 'text-orange-400',
  compilation_error: 'text-red-400',
}

const STATUS_LABELS: Record<string, string> = {
  accepted: 'All Tests Passed',
  wrong_answer: 'Wrong Answer',
  time_limit_exceeded: 'Time Limit Exceeded',
  runtime_error: 'Runtime Error',
  compilation_error: 'Compilation Error',
  not_supported: 'Not Supported',
  error: 'Error',
}

export default function CodeResultPanel({ execution, review, isRunning, isReviewing }: Props) {
  if (!execution && !isRunning) {
    return (
      <div className="flex flex-col items-center justify-center h-48 text-muted-foreground text-sm gap-2">
        <Code2 className="w-8 h-8 opacity-30" />
        <p>Run your code to see results here</p>
        <p className="text-xs opacity-60">Ctrl + Enter to run quickly</p>
      </div>
    )
  }

  if (isRunning) {
    return (
      <div className="flex flex-col items-center justify-center h-48 gap-3">
        <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
        <p className="text-sm text-muted-foreground">Executing code…</p>
      </div>
    )
  }

  return (
    <div className="space-y-4 animate-fade-in">
      {/* ── Summary bar ──────────────────────────────────────────────────── */}
      {execution && (
        <div className="flex items-center gap-4 p-4 rounded-xl border border-border bg-card">
          <div className={`text-lg font-bold ${STATUS_COLORS[execution.status] ?? 'text-foreground'}`}>
            {STATUS_LABELS[execution.status] ?? execution.status}
          </div>
          <div className="flex-1" />
          {execution.total_count > 0 && (
            <>
              <Badge variant={execution.passed ? 'success' : 'destructive'}>
                {execution.passed_count}/{execution.total_count} tests
              </Badge>
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <Clock className="w-3 h-3" />
                {execution.avg_execution_time_ms.toFixed(0)} ms avg
              </div>
            </>
          )}
        </div>
      )}

      {/* ── Test case breakdown ───────────────────────────────────────────── */}
      {execution && execution.test_results.length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm flex items-center gap-2">
              <Zap className="w-4 h-4 text-primary" />
              Test Cases ({execution.passed_count}/{execution.total_count} passed)
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {execution.test_results.map((tc, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className={`rounded-lg border p-3 text-xs font-mono ${
                  tc.passed
                    ? 'border-green-500/30 bg-green-500/5'
                    : 'border-red-500/30 bg-red-500/5'
                }`}
              >
                <div className="flex items-center gap-2 mb-2">
                  {tc.passed
                    ? <CheckCircle className="w-3.5 h-3.5 text-green-400 flex-shrink-0" />
                    : <XCircle className="w-3.5 h-3.5 text-red-400 flex-shrink-0" />}
                  <span className={tc.passed ? 'text-green-300' : 'text-red-300'}>
                    Test {i + 1}
                  </span>
                  <span className="text-muted-foreground ml-auto">
                    {tc.execution_time_ms.toFixed(1)} ms
                  </span>
                </div>
                <div className="grid grid-cols-3 gap-2 mt-1">
                  <div>
                    <p className="text-muted-foreground mb-0.5">Input</p>
                    <p className="text-foreground break-all">{tc.input || '(none)'}</p>
                  </div>
                  <div>
                    <p className="text-muted-foreground mb-0.5">Expected</p>
                    <p className="text-foreground break-all">{tc.expected_output}</p>
                  </div>
                  <div>
                    <p className="text-muted-foreground mb-0.5">Got</p>
                    <p className={`break-all ${tc.passed ? 'text-green-300' : 'text-red-300'}`}>
                      {tc.actual_output || '(empty)'}
                    </p>
                  </div>
                </div>
                {tc.error && (
                  <p className="text-red-400 mt-2 text-xs">{tc.error}</p>
                )}
              </motion.div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* ── stdout / stderr (free-run mode) ───────────────────────────────── */}
      {execution && execution.test_results.length === 0 && (
        <Card>
          <CardContent className="p-4">
            {execution.stdout && (
              <div className="mb-3">
                <p className="text-xs text-muted-foreground mb-1 uppercase tracking-wider">Output</p>
                <pre className="text-sm text-green-300 bg-black/30 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap break-all">
                  {execution.stdout}
                </pre>
              </div>
            )}
            {execution.stderr && (
              <div>
                <p className="text-xs text-red-400 mb-1 uppercase tracking-wider">Error</p>
                <pre className="text-sm text-red-300 bg-black/30 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap break-all">
                  {execution.stderr}
                </pre>
              </div>
            )}
            {!execution.stdout && !execution.stderr && (
              <p className="text-muted-foreground text-sm text-center py-4">No output</p>
            )}
          </CardContent>
        </Card>
      )}

      {/* ── AI Review ─────────────────────────────────────────────────────── */}
      {isReviewing && (
        <div className="flex items-center gap-3 p-4 rounded-xl border border-primary/30 bg-primary/5">
          <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
          <p className="text-sm text-primary">AI is reviewing your code…</p>
        </div>
      )}

      <AnimatePresence>
        {review && (
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-4"
          >
            {/* Score cards */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-sm">
                  <Lightbulb className="w-4 h-4 text-yellow-400" /> AI Code Review
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* 4 score bars */}
                <div className="grid grid-cols-2 gap-4">
                  {[
                    { label: 'Correctness', value: review.correctness_score },
                    { label: 'Efficiency', value: review.efficiency_score },
                    { label: 'Readability', value: review.readability_score },
                    { label: 'Overall', value: review.overall_score },
                  ].map(({ label, value }) => (
                    <div key={label}>
                      <div className="flex justify-between text-xs mb-1">
                        <span className="text-muted-foreground">{label}</span>
                        <span className={scoreColor(value)}>{(value * 10).toFixed(0)}%</span>
                      </div>
                      <Progress value={value * 10} className="h-1.5" />
                    </div>
                  ))}
                </div>

                {/* Complexity */}
                <div className="flex gap-4 text-xs">
                  <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-500/10 border border-blue-500/20">
                    <span className="text-blue-400 font-medium">Time:</span>
                    <span className="text-foreground font-mono">{review.time_complexity}</span>
                  </div>
                  <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-500/10 border border-violet-500/20">
                    <span className="text-violet-400 font-medium">Space:</span>
                    <span className="text-foreground font-mono">{review.space_complexity}</span>
                  </div>
                </div>

                {/* Narrative */}
                <p className="text-sm text-muted-foreground border-l-2 border-primary/50 pl-3 italic">
                  {review.detailed_feedback}
                </p>

                {/* Strengths & Issues */}
                <div className="grid md:grid-cols-2 gap-3">
                  {review.strengths.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-green-400 uppercase mb-2">Strengths</p>
                      {review.strengths.map((s, i) => (
                        <p key={i} className="text-xs text-foreground flex gap-1.5 mb-1">
                          <CheckCircle className="w-3 h-3 text-green-400 mt-0.5 flex-shrink-0" />{s}
                        </p>
                      ))}
                    </div>
                  )}
                  {review.issues.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-red-400 uppercase mb-2">Issues</p>
                      {review.issues.map((s, i) => (
                        <p key={i} className="text-xs text-foreground flex gap-1.5 mb-1">
                          <AlertTriangle className="w-3 h-3 text-red-400 mt-0.5 flex-shrink-0" />{s}
                        </p>
                      ))}
                    </div>
                  )}
                </div>

                {/* Suggestions */}
                {review.suggestions.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-yellow-400 uppercase mb-2">Suggestions</p>
                    {review.suggestions.map((s, i) => (
                      <p key={i} className="text-xs text-foreground flex gap-1.5 mb-1">
                        <span className="text-yellow-400">›</span>{s}
                      </p>
                    ))}
                  </div>
                )}

                {/* Optimal solution */}
                {review.optimised_solution && (
                  <div>
                    <p className="text-xs font-semibold text-primary uppercase mb-2">Optimised Solution</p>
                    <CodeEditor
                      value={review.optimised_solution}
                      onChange={() => {}}
                      language="python"
                      readOnly
                      height="180px"
                    />
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
