// ai-interview-coach/frontend/src/pages/DashboardPage.tsx
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import {
  BarChart2, Target, Zap, TrendingUp,
  Clock, CheckCircle, PlayCircle, ArrowRight,
} from 'lucide-react'
import { Link } from 'react-router-dom'

import { interviewService } from '@/services/interviewService'
import { useAuthStore } from '@/store/authStore'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Button } from '@/components/ui/button'
import { formatDate, scoreColor, interviewTypeLabel, scoreBg } from '@/utils/format'
import {
  RadarChart, PolarGrid, PolarAngleAxis, Radar,
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid,
} from 'recharts'

export default function DashboardPage() {
  const { user } = useAuthStore()
  const { data: stats } = useQuery({ queryKey: ['dashboard'], queryFn: interviewService.getDashboardStats })
  const { data: skills } = useQuery({ queryKey: ['skills'], queryFn: interviewService.getSkillBreakdown })
  const { data: sessions } = useQuery({ queryKey: ['sessions'], queryFn: () => interviewService.getSessions({ limit: 5 }) })

  const statCards = [
    { label: 'Total Sessions', value: stats?.total_sessions ?? 0, icon: PlayCircle, color: 'text-blue-400' },
    { label: 'Completed', value: stats?.completed_sessions ?? 0, icon: CheckCircle, color: 'text-green-400' },
    { label: 'Avg Score', value: stats ? `${(stats.average_score * 10).toFixed(0)}%` : '—', icon: Target, color: 'text-violet-400' },
    { label: 'This Week', value: stats?.sessions_this_week ?? 0, icon: Zap, color: 'text-yellow-400' },
  ]

  const radarData = skills?.map((s) => ({
    subject: s.category,
    score: s.average_score * 10,
    fullMark: 100,
  })) ?? []

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Welcome */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-foreground">
            Good day, {user?.full_name?.split(' ')[0]} 👋
          </h2>
          <p className="text-muted-foreground mt-1">Here's your interview progress overview</p>
        </div>
        <Button asChild>
          <Link to="/interviews">
            Start Interview <ArrowRight className="w-4 h-4" />
          </Link>
        </Button>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((s, i) => (
          <motion.div key={s.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <Card>
              <CardContent className="p-5">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm text-muted-foreground">{s.label}</span>
                  <s.icon className={`w-4 h-4 ${s.color}`} />
                </div>
                <div className="text-2xl font-bold text-foreground">{s.value}</div>
                {s.label === 'Avg Score' && stats && (
                  <div className={`text-xs mt-1 ${stats.improvement_trend >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {stats.improvement_trend >= 0 ? '▲' : '▼'} {Math.abs(stats.improvement_trend).toFixed(1)}% vs last week
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Skill Radar */}
        <Card>
          <CardHeader><CardTitle>Skill Breakdown</CardTitle></CardHeader>
          <CardContent>
            {radarData.length > 0 ? (
              <ResponsiveContainer width="100%" height={260}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="hsl(var(--border))" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 12 }} />
                  <Radar dataKey="score" stroke="hsl(var(--primary))" fill="hsl(var(--primary))" fillOpacity={0.25} />
                </RadarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[260px] flex items-center justify-center text-muted-foreground text-sm">
                Complete a few interviews to see your skill breakdown
              </div>
            )}
          </CardContent>
        </Card>

        {/* Recent Sessions */}
        <Card>
          <CardHeader className="flex-row items-center justify-between pb-4">
            <CardTitle>Recent Sessions</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link to="/interviews">View all</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-3">
            {sessions?.length ? sessions.map((s) => (
              <div key={s.id} className="flex items-center gap-3 p-3 rounded-lg bg-accent/50 hover:bg-accent transition-colors">
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-foreground truncate">{s.title}</p>
                  <p className="text-xs text-muted-foreground">{formatDate(s.created_at)} · {interviewTypeLabel[s.interview_type]}</p>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  {s.overall_score != null && (
                    <span className={`text-sm font-semibold ${scoreColor(s.overall_score)}`}>
                      {(s.overall_score * 10).toFixed(0)}%
                    </span>
                  )}
                  <Badge variant={s.status === 'completed' ? 'success' : 'warning'} className="text-xs">
                    {s.status}
                  </Badge>
                </div>
              </div>
            )) : (
              <div className="text-center text-muted-foreground text-sm py-8">
                No sessions yet.{' '}
                <Link to="/interviews" className="text-primary hover:underline">Start your first interview</Link>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* AI Recommendations */}
      {sessions?.some((s) => s.recommendations?.length) && (
        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><TrendingUp className="w-4 h-4 text-primary" />AI Recommendations</CardTitle></CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-2 gap-3">
              {sessions.filter((s) => s.recommendations?.length).slice(0, 1).map((s) =>
                s.recommendations?.slice(0, 4).map((rec, i) => (
                  <div key={i} className="flex gap-3 p-3 rounded-lg bg-primary/5 border border-primary/20">
                    <span className="text-primary text-sm mt-0.5">💡</span>
                    <p className="text-sm text-foreground">{rec}</p>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
