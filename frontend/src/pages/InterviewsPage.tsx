// ai-interview-coach/frontend/src/pages/InterviewsPage.tsx
// Lists sessions + start new interview modal
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, X, Mic, Code, Brain, Heart, Lightbulb, Star } from 'lucide-react'

import { interviewService } from '@/services/interviewService'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { formatDate, interviewTypeLabel, scoreBg } from '@/utils/format'

const INTERVIEW_TYPES = [
  { value: 'technical',  label: 'Technical',  icon: Brain,     color: 'text-blue-400',   route: null },
  { value: 'hr',         label: 'HR',         icon: Heart,     color: 'text-pink-400',   route: null },
  { value: 'behavioral', label: 'Behavioral', icon: Lightbulb, color: 'text-yellow-400', route: null },
  { value: 'coding',     label: 'Coding',     icon: Code,      color: 'text-green-400',  route: '/coding' },
  { value: 'aptitude',   label: 'Aptitude',   icon: Star,      color: 'text-violet-400', route: null },
]

const schema = z.object({
  title: z.string().min(3, 'Title is required'),
  interview_type: z.string().min(1, 'Select a type'),
  role: z.string().optional(),
  company: z.string().optional(),
  difficulty: z.enum(['easy', 'medium', 'hard']),
  num_questions: z.coerce.number().min(1).max(20),
})
type FormValues = z.infer<typeof schema>

export default function InterviewsPage() {
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()
  const qc = useQueryClient()

  const { data: sessions = [], isLoading } = useQuery({
    queryKey: ['sessions'],
    queryFn: () => interviewService.getSessions({ limit: 50 }),
  })

  const { register, handleSubmit, formState: { errors, isSubmitting }, reset } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { difficulty: 'medium', num_questions: 5 },
  })

  const createMutation = useMutation({
    mutationFn: interviewService.createSession,
    onSuccess: (session) => {
      qc.invalidateQueries({ queryKey: ['sessions'] })
      reset()
      setOpen(false)
      navigate(`/interviews/${session.id}`)
    },
  })

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-foreground">My Interviews</h2>
          <p className="text-muted-foreground text-sm mt-0.5">{sessions.length} total sessions</p>
        </div>
        <Button onClick={() => setOpen(true)}>
          <Plus className="w-4 h-4" /> New Interview
        </Button>
      </div>

      {/* Quick-start type cards */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
        {INTERVIEW_TYPES.map(({ value, label, icon: Icon, color, route }) =>
          route ? (
            <Link
              key={value}
              to={route}
              className="flex flex-col items-center gap-2 p-4 rounded-xl border border-border bg-card hover:border-primary/50 hover:bg-primary/5 transition-all group"
            >
              <Icon className={`w-6 h-6 ${color} group-hover:scale-110 transition-transform`} />
              <span className="text-xs font-medium text-foreground">{label}</span>
              <span className="text-[10px] text-primary">IDE ↗</span>
            </Link>
          ) : (
            <button
              key={value}
              onClick={() => setOpen(true)}
              className="flex flex-col items-center gap-2 p-4 rounded-xl border border-border bg-card hover:border-primary/50 hover:bg-primary/5 transition-all group"
            >
              <Icon className={`w-6 h-6 ${color} group-hover:scale-110 transition-transform`} />
              <span className="text-xs font-medium text-foreground">{label}</span>
            </button>
          )
        )}
        {/* Voice shortcut */}
        <Link
          to="/voice"
          className="flex flex-col items-center gap-2 p-4 rounded-xl border border-border bg-card hover:border-primary/50 hover:bg-primary/5 transition-all group"
        >
          <Mic className="w-6 h-6 text-red-400 group-hover:scale-110 transition-transform" />
          <span className="text-xs font-medium text-foreground">Voice</span>
          <span className="text-[10px] text-primary">Live ↗</span>
        </Link>
      </div>

      {/* Sessions list */}
      {isLoading ? (
        <div className="flex items-center justify-center h-40 text-muted-foreground">Loading…</div>
      ) : sessions.length === 0 ? (
        <div className="flex flex-col items-center justify-center h-60 text-muted-foreground">
          <Mic className="w-12 h-12 mb-4 opacity-30" />
          <p>No interviews yet. Start your first one above.</p>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
          {sessions.map((s, i) => (
            <motion.div key={s.id} initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.04 }}>
              <Card
                className="hover:border-primary/40 transition-colors cursor-pointer"
                onClick={() => navigate(`/interviews/${s.id}`)}
              >
                <CardContent className="p-5">
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="font-semibold text-foreground truncate pr-2">{s.title}</h3>
                    <Badge variant={s.status === 'completed' ? 'success' : 'warning'} className="flex-shrink-0">
                      {s.status}
                    </Badge>
                  </div>
                  <div className="flex items-center gap-2 mb-3 flex-wrap">
                    <Badge variant="info">{interviewTypeLabel[s.interview_type]}</Badge>
                    <Badge variant="outline">{s.difficulty}</Badge>
                    {s.company && <Badge variant="secondary">{s.company}</Badge>}
                  </div>
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <span>{s.answered_questions}/{s.total_questions} answered</span>
                    {s.overall_score != null ? (
                      <span className={scoreBg(s.overall_score) + ' px-2 py-0.5 rounded-full text-xs font-semibold'}>
                        {(s.overall_score * 10).toFixed(0)}%
                      </span>
                    ) : null}
                  </div>
                  <p className="text-xs text-muted-foreground mt-2">{formatDate(s.created_at)}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      )}

      {/* New Interview Modal */}
      <AnimatePresence>
        {open && (
          <div className="fixed inset-0 z-50 flex items-center justify-center">
            <motion.div
              initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="absolute inset-0 bg-black/60 backdrop-blur-sm"
              onClick={() => setOpen(false)}
            />
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 10 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 10 }}
              className="relative bg-card border border-border rounded-2xl p-6 w-full max-w-md mx-4 shadow-2xl z-10"
            >
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-bold text-foreground">New Interview Session</h3>
                <button onClick={() => setOpen(false)} className="text-muted-foreground hover:text-foreground">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-foreground mb-1.5">Title</label>
                  <Input {...register('title')} placeholder="e.g. Google SWE Mock Interview" />
                  {errors.title && <p className="text-destructive text-xs mt-1">{errors.title.message}</p>}
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-foreground mb-1.5">Type</label>
                    <Select {...register('interview_type')} placeholder="Select type" options={INTERVIEW_TYPES.map((t) => ({ value: t.value, label: t.label }))} />
                    {errors.interview_type && <p className="text-destructive text-xs mt-1">{errors.interview_type.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-foreground mb-1.5">Difficulty</label>
                    <Select {...register('difficulty')} options={[
                      { value: 'easy', label: 'Easy' },
                      { value: 'medium', label: 'Medium' },
                      { value: 'hard', label: 'Hard' },
                    ]} />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-sm font-medium text-foreground mb-1.5">Role (optional)</label>
                    <Input {...register('role')} placeholder="Software Engineer" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-foreground mb-1.5">Company (optional)</label>
                    <Input {...register('company')} placeholder="Google" />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-foreground mb-1.5">Questions (1–20)</label>
                  <Input {...register('num_questions')} type="number" min={1} max={20} defaultValue={5} />
                </div>

                <div className="flex gap-3 pt-2">
                  <Button type="button" variant="outline" className="flex-1" onClick={() => setOpen(false)}>Cancel</Button>
                  <Button type="submit" className="flex-1" loading={isSubmitting || createMutation.isPending}>
                    Start Interview
                  </Button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  )
}
