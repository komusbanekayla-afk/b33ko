import { useState, type ReactNode } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Bot, ListChecks, Layers, CalendarClock, BookOpen, Workflow, ScrollText, Plug, Stamp, Stethoscope, Users, Settings as SettingsIcon, Database, FileText, ShieldCheck, LogOut, Menu, X, Send } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import FloatingAssistant from './FloatingAssistant';

const NAV = [
  { section: 'Operate' },
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/agents', label: 'Agents', icon: Bot },
  { to: '/tasks', label: 'Tasks', icon: ListChecks },
  { to: '/queue', label: 'Queue', icon: Layers },
  { to: '/schedules', label: 'Schedules', icon: CalendarClock },
  { to: '/approvals', label: 'Approvals', icon: Stamp },
  { section: 'Build' },
  { to: '/catalog', label: 'Catalog', icon: BookOpen },
  { to: '/workflows', label: 'Workflows', icon: Workflow },
  { to: '/integrations', label: 'Integrations', icon: Plug },
  { to: '/telegram', label: 'Telegram', icon: Send },
  { section: 'Observe' },
  { to: '/activity', label: 'Activity', icon: ScrollText },
  { to: '/diagnostics', label: 'Diagnostics', icon: Stethoscope },
  { to: '/verification', label: 'Verification', icon: ShieldCheck },
  { section: 'Administer' },
  { to: '/users', label: 'Users', icon: Users },
  { to: '/settings', label: 'Settings', icon: SettingsIcon },
  { to: '/backups', label: 'Backups', icon: Database },
  { to: '/docs', label: 'Docs & Recovery', icon: FileText },
];

export default function Layout({ children }: { children: ReactNode }) {
  const { user, role, registered, signOut } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const logout = async () => { await signOut(); navigate('/login'); };
  const canSee = (label: string) => {
    if (role === 'admin') return true;
    if (label === 'Users' || label === 'Settings' || label === 'Backups') return false;
    return true;
  };

  const sidebar = (
    <nav aria-label="Primary" className="flex h-full flex-col">
      <div className="flex items-center gap-3 px-5 pb-4 pt-6">
        <img src="/brand/b33ko-logo.png" alt="B33KO logo — busy as a bee" className="h-11 w-11 rounded-2xl object-cover" />
        <div>
          <p className="text-xl font-black tracking-tight text-white">
            <a href="/" className="hover:underline">B33KO</a>
          </p>
          <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-[#a8a29e]">busy as a bee</p>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto px-3 pb-4">
        {NAV.map((item, i) =>
          item.section ? (
            <p key={i} className="px-3 pb-1 pt-4 text-[11px] font-extrabold uppercase tracking-widest text-[#a8a29e]">{item.section}</p>
          ) : canSee(item.label!) ? (
            <NavLink
              key={item.to}
              to={item.to!}
              end={item.to === '/'}
              onClick={() => setOpen(false)}
              className={({ isActive }) => `mb-0.5 flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold transition-colors ${isActive ? 'bg-[#FFC800] text-[#141414]' : 'text-[#e7e5e4] hover:bg-white/10'}`}
            >
              {item.icon && <item.icon size={18} aria-hidden />}
              {item.label}
            </NavLink>
          ) : null
        )}
      </div>
      <div className="border-t border-white/10 p-4">
        <p className="truncate text-xs text-[#d6d3d1]" title={user?.email || ''}>{user?.email}</p>
        <p className="mt-0.5 text-xs font-bold text-[#FFC800]">{registered ? (role || '…') : 'unregistered'}</p>
        <button onClick={logout} className="mt-2 flex w-full items-center gap-2 rounded-xl bg-white/10 px-3 py-2 text-sm font-bold text-white hover:bg-white/20">
          <LogOut size={16} aria-hidden /> Sign out
        </button>
      </div>
    </nav>
  );

  return (
    <div className="min-h-screen bg-[#FAF6F0] text-[#141414]">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-[70] focus:rounded-full focus:bg-[#141414] focus:px-4 focus:py-2 focus:text-[#FFC800]">Skip to content</a>
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 bg-[#141414] lg:block" aria-label="Sidebar">{sidebar}</aside>
      {open && (
        <div className="fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true" aria-label="Menu">
          <div className="absolute inset-0 bg-black/60" onClick={() => setOpen(false)} aria-hidden />
          <div className="absolute inset-y-0 left-0 w-72 bg-[#141414]">{sidebar}</div>
        </div>
      )}
      <div className="lg:pl-64">
        <header className="sticky top-0 z-30 border-b border-[#e3dcd0] bg-[#FAF6F0]/95 backdrop-blur">
          <div className="flex items-center gap-3 px-4 py-3 lg:px-8">
            <button className="rounded-xl bg-white p-2 shadow-sm lg:hidden" onClick={() => setOpen(!open)} aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open}>
              {open ? <X size={20} aria-hidden /> : <Menu size={20} aria-hidden />}
            </button>
            <p className="text-sm font-bold">B33KO Operations Platform</p>
            <a href="https://t.me/b33ko_bot" target="_blank" rel="noopener noreferrer" className="ml-auto flex items-center gap-1.5 rounded-full bg-[#141414] px-3.5 py-1.5 text-xs font-bold text-[#FFC800] hover:bg-black">
              <Send size={14} aria-hidden /> Open Telegram
            </a>
            <span className="hidden items-center gap-2 text-xs text-[#77716a] sm:flex">
              <span className="inline-block h-2 w-2 rounded-full bg-green-600" aria-hidden />
              build b33ko-ops-20261218-01
            </span>
          </div>
        </header>
        <main id="main" className="mx-auto w-full max-w-6xl px-4 py-6 lg:px-8" tabIndex={-1}>{children}</main>
        <FloatingAssistant />
      </div>
    </div>
  );
}
