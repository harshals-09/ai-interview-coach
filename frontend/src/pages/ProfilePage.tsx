// ai-interview-coach/frontend/src/pages/ProfilePage.tsx
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Save, User, Mail, BarChart2, Send, CheckCircle } from 'lucide-react'

import api from '@/services/api'
import { useAuthStore } from '@/store/authStore'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { formatDate, scoreColor } from '@/utils/format'
import type { User as UserType } from '@/types'

const schema = z.object({
  full_name: z.string().min(2),
  bio: z.string().max(500).optional(),
  target_role: z.string().optional(),
  experience_years: z.coerce.number().min(0).max(50).optional(),
})
type FormValues = z.infer<typeof schema>

export default function ProfilePage() {
  const { user, setUser } = useAuthStore()
  const [saved, setSaved] = useState(false)

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      full_name: user?.full_name ?? '',
      bio: user?.bio ?? '',
      target_role: user?.target_role ?? '',
      experience_years: user?.experience_years,
    },
  })

  const mutation = useMutation({
    mutationFn: (data: FormValues) => api.patch<UserType>('/users/me', data).then((r) => r.data),
    onSuccess: (updated) => {
      setUser(updated)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  if (!user) return null

  return (
    <div className="max-w-2xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h2 className="text-xl font-bold text-foreground">Profile</h2>
        <p className="text-sm text-muted-foreground mt-0.5">Manage your account information</p>
      </div>

      {/* Avatar / summary card */}
      <Card>
        <CardContent className="p-6">
          <div className="flex items-center gap-5">
            <div className="w-20 h-20 rounded-full bg-primary/20 flex items-center justify-center text-primary text-3xl font-bold">
              {user.full_name[0].toUpperCase()}
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-foreground">{user.full_name}</h3>
              <p className="text-muted-foreground">@{user.username}</p>
              <p className="text-sm text-muted-foreground">{user.email}</p>
              <div className="flex items-center gap-2 mt-2">
                <Badge variant={user.role === 'admin' ? 'default' : 'secondary'}>{user.role}</Badge>
                {user.is_verified && <Badge variant="success">Verified</Badge>}
                <span className="text-xs text-muted-foreground">Joined {formatDate(user.created_at)}</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Edit form */}
      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><User className="w-4 h-4" />Edit Profile</CardTitle></CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-foreground mb-1.5">Full Name</label>
                <Input {...register('full_name')} />
                {errors.full_name && <p className="text-destructive text-xs mt-1">{errors.full_name.message}</p>}
              </div>
              <div>
                <label className="block text-sm font-medium text-foreground mb-1.5">Target Role</label>
                <Input {...register('target_role')} placeholder="Software Engineer" />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-1.5">Bio</label>
              <textarea
                {...register('bio')}
                rows={3}
                placeholder="Tell us about yourself…"
                className="w-full rounded-lg border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring resize-none"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-1.5">Years of Experience</label>
              <Input {...register('experience_years')} type="number" min={0} max={50} className="w-32" />
            </div>

            <Button type="submit" loading={isSubmitting || mutation.isPending}>
              {saved ? '✓ Saved!' : <><Save className="w-4 h-4" />Save Changes</>}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* ── Weekly Report Preview ──────────────────────────────────────────── */}
      <WeeklyReportCard />

      {/* ── Email Preferences ─────────────────────────────────────────────── */}
      <EmailPreferencesCard />
    </div>
  )
}

// ── Weekly Report Preview Card ────────────────────────────────────────────────

function WeeklyReportCard() {
  const [requested, setRequested] = useState(false)
  const [sending, setSending] = useState(false)

  const { data: preview, isLoading } = useQuery({
    queryKey: ['report-preview'],
    queryFn: () => api.get('/reports/preview/me').then((r) => r.data),
    staleTime: 1000 * 60 * 5,
  })

  const handleSendNow = async () => {
    setSending(true)
    try {
      await api.post('/reports/weekly/trigger/me')
      setRequested(true)
    } catch { /* ignore */ }
    finally { setSending(false) }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-sm">
          <BarChart2 className="w-4 h-4 text-primary" />
          Weekly Report Preview
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading preview…</p>
        ) : preview ? (
          <div className="space-y-4">
            <div className="grid grid-cols-3 gap-3">
              {[
                { label: 'Avg Score', value: `${(preview.average_score * 10).toFixed(0)}%`, color: scoreColor(preview.average_score) },
                { label: 'Sessions', value: preview.sessions_this_week },
                { label: 'Trend', value: `${preview.improvement_trend >= 0 ? '+' : ''}${preview.improvement_trend.toFixed(1)}%`,
                  color: preview.improvement_trend >= 0 ? 'text-green-400' : 'text-red-400' },
              ].map((kpi) => (
                <div key={kpi.label} className="text-center p-3 rounded-lg bg-secondary/40">
                  <div className={`text-xl font-bold ${kpi.color ?? 'text-foreground'}`}>{kpi.value}</div>
                  <div className="text-xs text-muted-foreground mt-0.5">{kpi.label}</div>
                </div>
              ))}
            </div>

            {preview.top_skills?.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">Top Skills</p>
                {preview.top_skills.slice(0, 3).map((s: { category: string; score: number }) => (
                  <div key={s.category} className="mb-2">
                    <div className="flex justify-between text-xs mb-0.5">
                      <span className="text-foreground">{s.category}</span>
                      <span className={scoreColor(s.score)}>{(s.score * 10).toFixed(0)}%</span>
                    </div>
                    <Progress value={s.score * 10} className="h-1.5" />
                  </div>
                ))}
              </div>
            )}

            {preview.recommendations?.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">Recommendations</p>
                {preview.recommendations.slice(0, 2).map((r: string, i: number) => (
                  <p key={i} className="text-xs text-muted-foreground flex gap-1.5 mb-1">
                    <span className="text-primary">💡</span>{r}
                  </p>
                ))}
              </div>
            )}
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">Complete some interviews to see your report preview.</p>
        )}

        <div className="flex items-center gap-3 pt-2 border-t border-border">
          {requested ? (
            <p className="text-sm text-green-400 flex items-center gap-1.5">
              <CheckCircle className="w-4 h-4" /> Report queued! Check your email.
            </p>
          ) : (
            <Button size="sm" variant="outline" onClick={handleSendNow} loading={sending}>
              <Send className="w-3.5 h-3.5" /> Send Report Now
            </Button>
          )}
          <p className="text-xs text-muted-foreground">
            Auto-sends every Monday 08:00 UTC
          </p>
        </div>
      </CardContent>
    </Card>
  )
}

// ── Email Preferences Card ────────────────────────────────────────────────────

function EmailPreferencesCard() {
  const [weeklyEnabled, setWeeklyEnabled] = useState(true)
  const [welcomeInfo] = useState(true)

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-sm">
          <Mail className="w-4 h-4 text-primary" />
          Email Preferences
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {[
          {
            label: 'Weekly Progress Report',
            description: 'Receive a summary of your interview performance every Monday.',
            value: weeklyEnabled,
            onChange: setWeeklyEnabled,
          },
          {
            label: 'Tips & Product Updates',
            description: 'Occasional emails about new features and interview tips.',
            value: welcomeInfo,
            onChange: () => {},
          },
        ].map((pref) => (
          <div key={pref.label} className="flex items-start justify-between gap-4">
            <div>
              <p className="text-sm font-medium text-foreground">{pref.label}</p>
              <p className="text-xs text-muted-foreground mt-0.5">{pref.description}</p>
            </div>
            <button
              onClick={() => pref.onChange(!pref.value)}
              className={`w-10 h-5 rounded-full transition-colors flex-shrink-0 mt-0.5 ${
                pref.value ? 'bg-primary' : 'bg-muted'
              }`}
              aria-label={pref.value ? 'Disable' : 'Enable'}
            >
              <span className={`block w-4 h-4 rounded-full bg-white shadow transition-transform mx-0.5 ${
                pref.value ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </div>
        ))}
        <p className="text-xs text-muted-foreground pt-1 border-t border-border">
          SMTP must be configured in backend settings for emails to deliver.
        </p>
      </CardContent>
    </Card>
  )
}
