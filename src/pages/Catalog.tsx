import { useEffect, useState } from 'react';
import { api, errMsg } from '../lib/api';
import { Spinner, ErrorBox, Empty, inputCls, btnSecondary, Toasts, useToasts } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

interface Item { id: number; category: string; about: string | null; name: string; status: string; tool: string | null; enabled: boolean }

const STATUS_STYLE: Record<string, string> = {
  'In v1.0': 'bg-green-100 text-green-900 border-green-300',
  'Record only': 'bg-amber-100 text-amber-900 border-amber-300',
  'Blueprint': 'bg-stone-200 text-stone-700 border-stone-300',
};

export default function Catalog() {
  const [items, setItems] = useState<Item[]>([]);
  const [q, setQ] = useState('');
  const [status, setStatus] = useState('');
  const [category, setCategory] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const { toasts, notify } = useToasts();
  const { role } = useAuth();
  const isAdmin = role === 'admin';

  const load = async () => {
    try {
      setError('');
      const p = new URLSearchParams();
      if (q) p.set('q', q);
      if (status) p.set('status', status);
      if (category) p.set('category', category);
      setItems(await api<Item[]>(`/api/catalog?${p.toString()}`));
    } catch (e) { setError(errMsg(e)); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, []);

  const toggle = async (it: Item) => {
    try { await api('/api/catalog', { method: 'PUT', body: { id: it.id, enabled: !it.enabled } }); load(); }
    catch (e) { notify('err', errMsg(e)); }
  };
  const promote = async (it: Item, s: string) => {
    try { await api('/api/catalog', { method: 'PUT', body: { id: it.id, status: s } }); notify('ok', `Status → ${s}.`); load(); }
    catch (e) { notify('err', errMsg(e)); }
  };

  const cats = [...new Set(items.map((i) => i.category))].sort();
  if (loading) return <Spinner label="Loading catalog" />;
  if (error) return <ErrorBox message={error} onRetry={load} />;
  return (
    <div>
      <h1 className="page-title">Catalog</h1>
      <p className="page-sub">103 reconciled skills in 17 categories. Labels are honest: only “In v1.0” has a real tool mapping.</p>
      <form onSubmit={(e) => { e.preventDefault(); load(); }} className="mt-4 flex flex-wrap gap-2">
        <input aria-label="Search catalog" className={`${inputCls} !w-56`} value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search skills…" />
        <select aria-label="Filter by status" className={`${inputCls} !w-40`} value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All statuses</option><option>In v1.0</option><option>Record only</option><option>Blueprint</option>
        </select>
        <button className={btnSecondary} type="submit">Apply</button>
        <span className="ml-auto self-center text-sm text-[#77716a]">{items.length} shown</span>
      </form>
      {items.length === 0 ? <div className="mt-5"><Empty title="No catalog entries" /></div> : (
        <div className="mt-4 flex flex-col gap-4">
          {(category ? [category] : cats).map((c) => (
            <section key={c} className="card" aria-label={c}>
              <h2 className="font-extrabold">{c}</h2>
              <ul className="mt-2 grid gap-2 md:grid-cols-2">
                {items.filter((i) => i.category === c).map((i) => (
                  <li key={i.id} className="rounded-xl bg-[#FAF6F0] px-3 py-2 text-sm">
                    <div className="flex items-start justify-between gap-2">
                      <span className="font-semibold">{i.name}</span>
                      <span className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-bold uppercase ${STATUS_STYLE[i.status] || ''}`}>{i.status}</span>
                    </div>
                    <p className="text-xs text-[#77716a]">{i.about || ''}{i.tool ? ` · tool: ${i.tool}` : ''} · {i.enabled ? 'enabled' : 'disabled'}</p>
                    {(role === 'admin' || role === 'operator') && (
                      <div className="mt-1.5 flex flex-wrap gap-1.5">
                        <button className="text-xs font-bold underline" onClick={() => toggle(i)}>{i.enabled ? 'Disable' : 'Enable'}</button>
                        {isAdmin && i.status !== 'In v1.0' && <button className="text-xs font-bold underline" onClick={() => promote(i, 'In v1.0')}>Promote to v1.0</button>}
                        {isAdmin && i.status === 'In v1.0' && <button className="text-xs font-bold underline" onClick={() => promote(i, 'Record only')}>Demote</button>}
                      </div>
                    )}
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
      <Toasts toasts={toasts} />
    </div>
  );
}
