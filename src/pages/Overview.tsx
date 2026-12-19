import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, errMsg } from '../lib/api';
import { Spinner, ErrorBox, ModePill, Toasts, useToasts, btnPrimary, btnSecondary } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

interface StatusData {
  build: string; time: string;
  counts: Record<string, number>;
  integrations: { name: string; provider: string; mode: string; last_check_at: string | null; last_result: string | null }[];
  recentActivity: { id: number; actor: string; action: string; entity_type: string; entity_id: string | null; created_at: string }[];
  diagnostics: { check_name: string; status: string; checked_at: string }[];
}

export default function Overview() {
  const [data, setData] = useState<StatusData | null>(null);
  const [error, setError] = useState('');
  const [ticking, setTicking] = useState(false);
  const { toasts, notify } = useToasts();
  const { role } = useAuth();
  const canOperate = role === 'admin' || role === 'operator';

  const load = async () => {
    try { setError(''); setData(await api<StatusData>('/api/status')); }
    catch (e) { setError(errMsg(e)); }
  };
  useEffect(() => { load(); }, []);

  const tick = async () => {
    setTicking(true);
    try {
      const r = await api<{ schedules_run: number; jobs_claimed: number; jobs_done: number; jobs_failed: number; jobs_held: number }>('/api/worker', { method: 'POST', body: { action: 'tick' } });
      notify('ok', `Tick done: ${r.jobs_claimed} claimed, ${r.jobs_done} done, ${r.jobs_failed} failed, ${r.schedules_run} schedules.`);
      load();
    } catch (e) { notify('err', errMsg(e)); }
    finally { setTicking(false); }
  };

  if (error && !data) return <ErrorBox message={error} onRetry={load} />;
  if (!data) return <Spinner label="Loading live status" />;
  const c = data.counts;
  const cards = [
    { label: 'Agents', value: `${c.agentsActive ?? 0} / ${c.agents ?? 0} active`, to: '/agents' },
    { label: 'Open tasks', value: String(c.tasksOpen ?? 0), to: '/tasks' },
    { label: 'Jobs pending', value: String(c.jobsPending ?? 0), to: '/queue' },
    { label: 'Jobs running', value: String(c.jobsRunning ?? 0), to: '/queue' },
    { label: 'Dead jobs', value: String(c.jobsDead ?? 0), to: '/queue' },
    { label: 'Approvals pending', value: String(c.approvalsPending ?? 0), to: '/approvals' },
    { label: 'Schedules on', value: `${c.schedulesOn ?? 0} / ${c.schedules ?? 0}`, to: '/schedules' },
    { label: 'Catalog live', value: `${c.catalogLive ?? 0} / ${c.catalog ?? 0}`, to: '/catalog' },
  ];

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="page-title">Overview</h1>
          <p className="page-sub">Live database state · {data.build} · updated {new Date(data.time).toLocaleString()}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={load} className={btnSecondary}>Refresh</button>
          {canOperate && <button onClick={tick} disabled={ticking} className={btnPrimary}>{ticking ? 'Ticking…' : 'Run worker tick'}</button>}
        </div>
      </div>
      <div className="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4">
        {cards.map((k) => (
          <Link key={k.label} to={k.to} className="card hover:shadow-md transition-shadow" aria-label={`${k.label}: ${k.value}`}>
            <p className="text-xs font-bold uppercase tracking-wide text-[#77716a]">{k.label}</p>
            <p className="mt-1 text-2xl font-black">{k.value}</p>
          </Link>
        ))}
      </div>
      <div className="mt-5 grid gap-4 lg:grid-cols-2">
        <section className="card" aria-label="Integrations">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-extrabold">Integrations</h2>
            <Link to="/integrations" className="text-sm font-bold underline">Manage</Link>
          </div>
          <ul className="flex flex-col gap-2">
            {data.integrations.map((i) => (
              <li key={i.provider} className="flex items-center justify-between gap-2 rounded-xl bg-[#FAF6F0] px-3 py-2">
                <span className="text-sm font-semibold">{i.name}</span>
                <ModePill mode={i.mode} />
              </li>
            ))}
            {data.integrations.length === 0 && <li className="text-sm text-[#77716a]">No integrations configured.</li>}
          </ul>
        </section>
        <section className="card" aria-label="Recent activity">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-extrabold">Recent activity</h2>
            <Link to="/activity" className="text-sm font-bold underline">View all</Link>
          </div>
          <ul className="flex flex-col gap-2">
            {data.recentActivity.map((a) => (
              <li key={a.id} className="text-sm">
                <span className="font-bold">{a.action}</span> <span className="text-[#77716a]">by {a.actor} · {new Date(a.created_at).toLocaleString()}</span>
              </li>
            ))}
            {data.recentActivity.length === 0 && <li className="text-sm text-[#77716a]">No activity yet. Actions you take will appear here.</li>}
          </ul>
        </section>
      </div>
      <Toasts toasts={toasts} />
    </div>
  );
}
