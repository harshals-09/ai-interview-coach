// ai-interview-coach/frontend/src/utils/format.ts
import { format, formatDistanceToNow } from 'date-fns'

export const formatDate = (d: string | Date) =>
  format(new Date(d), 'MMM d, yyyy')

export const timeAgo = (d: string | Date) =>
  formatDistanceToNow(new Date(d), { addSuffix: true })

export const formatScore = (score: number) =>
  `${(score * 10).toFixed(0)}%`

export const scoreColor = (score: number): string => {
  if (score >= 8) return 'text-green-400'
  if (score >= 6) return 'text-yellow-400'
  if (score >= 4) return 'text-orange-400'
  return 'text-red-400'
}

export const scoreBg = (score: number): string => {
  if (score >= 8) return 'bg-green-500/20 text-green-300'
  if (score >= 6) return 'bg-yellow-500/20 text-yellow-300'
  if (score >= 4) return 'bg-orange-500/20 text-orange-300'
  return 'bg-red-500/20 text-red-300'
}

export const interviewTypeLabel: Record<string, string> = {
  hr: 'HR Interview',
  technical: 'Technical',
  behavioral: 'Behavioral',
  aptitude: 'Aptitude',
  coding: 'Coding',
  custom: 'Custom',
}

export const difficultyColor: Record<string, string> = {
  easy: 'text-green-400',
  medium: 'text-yellow-400',
  hard: 'text-red-400',
}
