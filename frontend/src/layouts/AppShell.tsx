import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import {
  BarChart3,
  Bot,
  Brain,
  BrainCircuit,
  CalendarDays,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Menu,
  SlidersHorizontal,
  Sparkles,
  Video,
  Wand2,
  X,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'

interface NavItem {
  to: string
  label: string
  icon: React.ComponentType<{ className?: string }>
}

const NAV_ITEMS: NavItem[] = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/studio', label: 'AI Content Studio', icon: Wand2 },
  { to: '/memory', label: 'Hindsight Memory', icon: Brain },
  { to: '/agents', label: 'Agent Control Center', icon: Bot },
  { to: '/video', label: 'Video Intelligence', icon: Video },
  { to: '/library', label: 'Content Library', icon: FolderKanban },
  { to: '/calendar', label: 'Smart Calendar', icon: CalendarDays },
  { to: '/analytics', label: 'Growth & Learning', icon: BarChart3 },
  { to: '/onboarding', label: 'Creator Profile', icon: SlidersHorizontal },
]

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/auth')
  }

  const sidebarContent = (
    <div className="flex h-full flex-col justify-between p-4">
      <div className="space-y-5 overflow-y-auto">
        <Link
          to="/dashboard"
          className="flex items-center gap-3 rounded-xl px-2 py-1.5 focus-visible:ring-2 focus-visible:ring-indigo-400"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-blue-500 to-violet-600 text-white shadow-lg shadow-indigo-500/25">
            <BrainCircuit className="h-5 w-5" aria-hidden="true" />
          </div>
          <div className="min-w-0">
            <div className="truncate text-base font-bold text-white">CreatorOS AI</div>
            <div className="truncate text-[11px] text-indigo-300/80">Autonomous Partner</div>
          </div>
        </Link>

        <nav aria-label="Primary navigation" className="space-y-1">
          {NAV_ITEMS.map((item) => {
            const active = location.pathname === item.to
            const Icon = item.icon
            return (
              <Link
                key={item.to}
                to={item.to}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors focus-visible:ring-2 focus-visible:ring-indigo-400 ${
                  active
                    ? 'border border-indigo-500/35 bg-indigo-500/15 text-white'
                    : 'text-slate-300 hover:bg-slate-800/60 hover:text-white'
                }`}
              >
                <Icon className="h-4 w-4 shrink-0 text-indigo-400" aria-hidden="true" />
                <span className="truncate">{item.label}</span>
              </Link>
            )
          })}
        </nav>
      </div>

      <div className="mt-4 space-y-3 border-t border-slate-800/80 pt-4">
        {user && (
          <div className="rounded-xl border border-slate-800/80 bg-slate-900/60 px-3 py-2.5">
            <div className="flex items-center justify-between gap-2">
              <span className="truncate text-xs font-semibold text-white">{user.full_name}</span>
              {user.is_demo && (
                <span className="rounded-full bg-violet-500/20 px-2 py-0.5 text-[10px] font-medium text-violet-300">
                  Demo
                </span>
              )}
            </div>
            <div className="truncate text-[11px] text-slate-400">{user.email}</div>
          </div>
        )}
        <button
          type="button"
          onClick={handleLogout}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-700/70 bg-slate-900/70 px-3 py-2 text-sm font-medium text-slate-200 transition-colors hover:border-rose-500/40 hover:bg-rose-500/10 hover:text-rose-200 focus-visible:ring-2 focus-visible:ring-indigo-400"
        >
          <LogOut className="h-4 w-4" aria-hidden="true" />
          Sign Out
        </button>
      </div>
    </div>
  )

  return (
    <div className="creator-bg flex min-h-[100dvh] text-slate-100">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-indigo-600 focus:px-3 focus:py-2 focus:text-white"
      >
        Skip to content
      </a>

      <aside className="hidden w-64 shrink-0 border-r border-slate-800/80 bg-[#070b18]/90 lg:block">
        <div className="sticky top-0 h-[100dvh]">{sidebarContent}</div>
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-950/75 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-68 border-r border-slate-800 bg-[#070b18]">
            <button
              type="button"
              onClick={() => setMobileOpen(false)}
              aria-label="Close navigation menu"
              className="absolute right-3 top-3 rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
            {sidebarContent}
          </aside>
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-800/80 bg-[#070b18]/80 px-4 backdrop-blur-md lg:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="rounded-lg border border-slate-800 p-2 text-slate-300 hover:bg-slate-800 lg:hidden"
            >
              <Menu className="h-5 w-5" aria-hidden="true" />
            </button>
            <div className="flex items-center gap-2 text-xs text-slate-400">
              <Sparkles className="h-3.5 w-3.5 text-indigo-400" aria-hidden="true" />
              <span className="truncate">Your AI creator partner that learns and grows with you</span>
            </div>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <Link
              to="/memory"
              className="rounded-full border border-indigo-500/30 bg-indigo-500/10 px-3 py-1 font-medium text-indigo-300 transition-colors hover:bg-indigo-500/20"
            >
              Memory Proof Demo
            </Link>
          </div>
        </header>

        <main id="main-content" className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6 lg:p-8">
          {children}
        </main>
      </div>
    </div>
  )
}
