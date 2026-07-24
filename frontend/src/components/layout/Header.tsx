// ai-interview-coach/frontend/src/components/layout/Header.tsx
import { useLocation } from 'react-router-dom'
import { Bell, LogOut, Sun, Moon } from 'lucide-react'
import { useAuthStore } from '@/store/authStore'
import { useState } from 'react'

const PAGE_TITLES: Record<string, string> = {
  '/dashboard':  'Dashboard',
  '/interviews': 'Interviews',
  '/coding':     'Coding Interview',
  '/voice':      'Voice Interview',
  '/analytics':  'Analytics',
  '/profile':    'Profile',
}

export default function Header() {
  const { pathname } = useLocation()
  const { user, logout } = useAuthStore()
  const [dark, setDark] = useState(true)
  const title = PAGE_TITLES[pathname] ?? 'AI Interview Coach'

  const toggleTheme = () => {
    document.documentElement.classList.toggle('dark')
    setDark((d) => !d)
  }

  return (
    <header className="h-16 border-b border-border px-6 flex items-center justify-between bg-card/50 backdrop-blur-sm">
      <h1 className="text-lg font-semibold text-foreground">{title}</h1>
      <div className="flex items-center gap-3">
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
        >
          {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
        <button className="p-2 rounded-lg text-muted-foreground hover:text-foreground hover:bg-accent transition-colors relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-primary rounded-full" />
        </button>
        <div className="flex items-center gap-2 pl-2 border-l border-border">
          <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center text-primary font-semibold text-sm">
            {user?.full_name?.[0]?.toUpperCase() ?? 'U'}
          </div>
          <span className="text-sm text-foreground hidden md:block">{user?.full_name}</span>
          <button
            onClick={logout}
            className="p-2 rounded-lg text-muted-foreground hover:text-destructive hover:bg-destructive/10 transition-colors ml-1"
            title="Sign out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  )
}
