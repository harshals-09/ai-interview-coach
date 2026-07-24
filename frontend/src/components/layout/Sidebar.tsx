// ai-interview-coach/frontend/src/components/layout/Sidebar.tsx
import { NavLink } from 'react-router-dom'
import { cn } from '@/utils/cn'
import {
  LayoutDashboard, Mic, BarChart2, User,
  ChevronRight, BrainCircuit, Code2, Radio,
} from 'lucide-react'

const NAV_ITEMS = [
  { to: '/dashboard',  icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/interviews', icon: Mic,             label: 'Interviews' },
  { to: '/coding',     icon: Code2,           label: 'Coding' },
  { to: '/voice',      icon: Radio,           label: 'Voice' },
  { to: '/analytics',  icon: BarChart2,       label: 'Analytics' },
  { to: '/profile',    icon: User,            label: 'Profile' },
]

export default function Sidebar() {
  return (
    <aside className="w-64 bg-card border-r border-border flex flex-col">
      {/* Brand */}
      <div className="h-16 flex items-center px-6 border-b border-border">
        <BrainCircuit className="w-7 h-7 text-primary mr-3" />
        <span className="font-bold text-lg text-foreground">AI Coach</span>
      </div>

      {/* Nav */}
      <nav className="flex-1 p-4 space-y-1">
        {NAV_ITEMS.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary/10 text-primary'
                  : 'text-muted-foreground hover:text-foreground hover:bg-accent',
              )
            }
          >
            {({ isActive }) => (
              <>
                <Icon className="w-4 h-4 flex-shrink-0" />
                {label}
                {isActive && <ChevronRight className="w-3 h-3 ml-auto" />}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-border">
        <p className="text-xs text-muted-foreground text-center">
          AI Interview Coach v1.0
        </p>
      </div>
    </aside>
  )
}
