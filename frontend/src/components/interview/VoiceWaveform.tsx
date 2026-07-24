// ai-interview-coach/frontend/src/components/interview/VoiceWaveform.tsx
// Animated microphone waveform — shows live amplitude bars while recording.
import { useEffect, useRef } from 'react'
import { cn } from '@/utils/cn'

interface VoiceWaveformProps {
  active: boolean          // true = animate (recording)
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

const SIZE_MAP = {
  sm: { bars: 5, h: 24, gap: 2, barW: 3 },
  md: { bars: 7, h: 40, gap: 3, barW: 4 },
  lg: { bars: 9, h: 64, gap: 4, barW: 6 },
}

export default function VoiceWaveform({ active, size = 'md', className }: VoiceWaveformProps) {
  const { bars, h, gap, barW } = SIZE_MAP[size]
  const barsRef = useRef<HTMLDivElement[]>([])
  const animRef = useRef<number | null>(null)

  useEffect(() => {
    if (!active) {
      // Reset bars to centre height
      barsRef.current.forEach((el) => {
        if (el) el.style.height = `${h * 0.25}px`
      })
      if (animRef.current) cancelAnimationFrame(animRef.current)
      return
    }

    const animate = () => {
      barsRef.current.forEach((el, i) => {
        if (!el) return
        const base = h * 0.25
        const phase = Date.now() / 120 + i * 0.7
        const amplitude = h * 0.35
        const height = base + amplitude * (0.5 + 0.5 * Math.sin(phase))
        el.style.height = `${height}px`
      })
      animRef.current = requestAnimationFrame(animate)
    }

    animRef.current = requestAnimationFrame(animate)
    return () => { if (animRef.current) cancelAnimationFrame(animRef.current) }
  }, [active, h])

  return (
    <div
      className={cn('flex items-center justify-center', className)}
      style={{ gap: `${gap}px`, height: `${h}px` }}
      aria-hidden="true"
    >
      {Array.from({ length: bars }).map((_, i) => (
        <div
          key={i}
          ref={(el) => { if (el) barsRef.current[i] = el }}
          className={cn(
            'rounded-full transition-none',
            active ? 'bg-primary' : 'bg-muted-foreground/40',
          )}
          style={{
            width: `${barW}px`,
            height: `${h * 0.25}px`,
            transition: active ? 'none' : 'height 0.3s ease',
          }}
        />
      ))}
    </div>
  )
}
