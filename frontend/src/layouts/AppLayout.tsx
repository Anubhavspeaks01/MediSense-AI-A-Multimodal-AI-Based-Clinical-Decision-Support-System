import { useState } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  Activity,
  BookOpen,
  FileText,
  Info,
  LayoutDashboard,
  Menu,
  MessageSquareText,
  ScanLine,
  Settings,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/xray', label: 'Chest X-ray', icon: ScanLine },
  { to: '/laboratory', label: 'Lab Reports', icon: FileText },
  { to: '/chatbot', label: 'Medical Chatbot', icon: MessageSquareText },
  { to: '/research', label: 'Research & Methods', icon: BookOpen },
  { to: '/about', label: 'About Project', icon: Info },
  { to: '/settings', label: 'System Status', icon: Settings },
];

export function AppLayout() {
  const [mobileOpen, setMobileOpen] = useState(false);

  const renderLinks = (onNavigate?: () => void) => (
    <nav className="space-y-1" aria-label="Primary navigation">
      {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
        <NavLink
          key={to}
          to={to}
          onClick={onNavigate}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
              isActive
                ? 'bg-clinical-50 text-clinical-800 ring-1 ring-inset ring-clinical-200'
                : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
            }`
          }
        >
          <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{label}</span>
        </NavLink>
      ))}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      {/* Desktop sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-200 bg-white lg:flex">
        <div className="flex h-16 items-center gap-2.5 border-b border-slate-200 px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-clinical-700 text-white">
            <Activity className="h-4 w-4" aria-hidden="true" />
          </div>
          <NavLink to="/" className="leading-tight">
            <span className="block text-sm font-bold text-slate-900">MediSense AI</span>
            <span className="block text-[11px] text-slate-500">Clinical AI Prototype</span>
          </NavLink>
        </div>

        <div className="flex-1 overflow-y-auto px-3 py-4">{renderLinks()}</div>

        <div className="border-t border-slate-200 p-4 text-[11px] leading-relaxed text-slate-500">
          KIET Group of Institutions · B.Tech Capstone 2026–27
        </div>
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={() => setMobileOpen(false)}
            aria-hidden="true"
          />
          <div className="relative z-10 flex w-72 flex-col bg-white shadow-xl">
            <div className="flex h-16 items-center justify-between border-b border-slate-200 px-4">
              <div className="flex items-center gap-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-clinical-700 text-white">
                  <Activity className="h-4 w-4" />
                </div>
                <span className="text-sm font-bold text-slate-900">MediSense AI</span>
              </div>
              <button
                type="button"
                aria-label="Close navigation menu"
                onClick={() => setMobileOpen(false)}
                className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-3">
              {renderLinks(() => setMobileOpen(false))}
            </div>
          </div>
        </div>
      )}

      {/* Main area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-slate-200 bg-white/95 px-4 backdrop-blur lg:hidden">
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              aria-label="Open navigation menu"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-1.5 text-slate-700 hover:bg-slate-100"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="text-sm font-bold text-slate-900">MediSense AI</span>
          </div>
          <NavLink
            to="/settings"
            className="rounded-md px-2 py-1 text-xs font-medium text-clinical-700 hover:bg-clinical-50"
          >
            Status
          </NavLink>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
