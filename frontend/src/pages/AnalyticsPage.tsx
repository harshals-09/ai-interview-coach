// ai-interview-coach/frontend/src/pages/AnalyticsPage.tsx
import { useQuery } from '@tanstack/react-query'
import {
  RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell,
} from 'recharts'
import { TrendingUp, Award, Target } from 'lucide-react'

import { interviewService } from '@/services/interviewService'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { scoreBg, scoreColor } from '@/utils/format'

const SCORE_COLORS = ['#ef4444', '#f97316', '#eab308', '#22c55e', '#3b82f6']
const barColor = (score: number) => {
  if (score >= 80) return '#22c55e'
  if (score >= 60) return '#eab308'
  if (score >= 40) return '#f97316'
  return '#ef4444'
}

export default function AnalyticsPage() {
  const { data: stats } = useQuery({ queryKey: ['dashboard'], queryFn: interviewService.getDashboardStats })
  const { data: skills = [] } = useQuery({ queryKey: ['skills'], queryFn: interviewService.getSkillBreakdown })
  const { data: sessions = [] } = useQuery({ queryKey: ['sessions'], queryFn: () => interviewService.getSessions({ status: 'completed', limit: 50 }) })

  const radarData = skills.map((s) => ({
    subject: s.category.length > 12 ? s.category.slice(0, 12) + '…' : s.category,
    score: s.average_score * 10,
  }))

  const barData = skills.sort((a, b) => b.average_score - a.average_score).map((s) => ({
    name: s.category,
    score: parseFloat((s.average_score * 10).toFixed(1)),
  }))

  const trendData = sessions.slice(-10).map((s, i) => ({
    name: `#${i + 1}`,
    score: s.overall_score ? parseFloat((s.overall_score * 10).toFixed(1)) : 0,
  }))

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h2 className="text-xl font-bold text-foreground">Analytics & Progress</h2>
        <p className="text-sm text-muted-foreground mt-0.5">Track your improvement over time</p>
      </div>

      {/* KPI row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Avg Score', value: stats ? `${(stats.average_score * 10).toFixed(1)}%` : '—', icon: Target },
          { label: 'Total Answered', value: stats?.total_questions_answered ?? 0, icon: Award },
          { label: 'Completed', value: stats?.completed_sessions ?? 0, icon: TrendingUp },
          {
            label: 'Trend',
            value: stats ? `${stats.improvement_trend >= 0 ? '+' : ''}${stats.improvement_trend.toFixed(1)}%` : '—',
            icon: TrendingUp,
          },
        ].map((kpi) => (
          <Card key={kpi.label}>
            <CardContent className="p-5">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-muted-foreground">{kpi.label}</span>
                <kpi.icon className="w-4 h-4 text-primary" />
              </div>
              <div className="text-2xl font-bold text-foreground">{kpi.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader><CardTitle>Skill Radar</CardTitle></CardHeader>
          <CardContent>
            {radarData.length > 0 ? (
              <ResponsiveContainer width="100%" height={280}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="hsl(var(--border))" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }} />
                  <Radar dataKey="score" stroke="hsl(var(--primary))" fill="hsl(var(--primary))" fillOpacity={0.3} />
                </RadarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[280px] flex items-center justify-center text-muted-foreground text-sm">
                Complete interviews to see radar chart
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Score by Category</CardTitle></CardHeader>
          <CardContent>
            {barData.length > 0 ? (
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={barData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis type="number" domain={[0, 100]} tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }} />
                  <YAxis dataKey="name" type="category" width={100} tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }} />
                  <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
                  <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                    {barData.map((entry, i) => (
                      <Cell key={i} fill={barColor(entry.score)} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[280px] flex items-center justify-center text-muted-foreground text-sm">
                No category data yet
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Score progression */}
      {trendData.length > 0 && (
        <Card>
          <CardHeader><CardTitle>Score Progression (last 10 sessions)</CardTitle></CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="name" tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fill: 'hsl(var(--muted-foreground))', fontSize: 11 }} />
                <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8 }} />
                <Bar dataKey="score" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {/* Detailed skill table */}
      {skills.length > 0 && (
        <Card>
          <CardHeader><CardTitle>Detailed Skill Breakdown</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-4">
              {skills.sort((a, b) => b.average_score - a.average_score).map((s) => (
                <div key={s.category}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-foreground">{s.category}</span>
                    <div className="flex items-center gap-3">
                      <span className="text-xs text-muted-foreground">{s.total_attempts} attempts</span>
                      <span className={`text-sm font-semibold ${scoreColor(s.average_score)}`}>
                        {(s.average_score * 10).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                  <Progress value={s.average_score * 10} className="h-2" />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
