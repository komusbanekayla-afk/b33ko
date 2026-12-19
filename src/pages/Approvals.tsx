import { useEffect, useState } from 'react';
import { api, errMsg } from '../lib/api';
import { Spinner, ErrorBox, Empty, ModePill, Modal, Field, inputCls, btnPrimary, btnSecondary, Toasts, useToasts } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

interface Ap { id: number; title: string; action_type: string; payload: Record<string, unknown>; requested_by: string; status: string; decided_by: string | null; decided_at: string | null; created_at: string }

export default function Approvals() {
  const [rows, setRows] = useState<Ap[]>([]);
  const [status, setStatus] = useState('pending');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [show, setShow] = useState(false);
  const [form, setForm] = useState({ title: '', action_type: 'generic', note: '' });
  const [open, setOpen] = useState<number | null>(null);
  const { toasts, notify } = useToasts();
  const { role } = useAuth();
  const canWrite = role === 'admin' || role === 'operator';

  const load = async () => {
    try { setError(''); setRows(await api<Ap[]>(`/api/approvals${status ? `?status=${status}` : ''}`)); }
    catch (e) { setError(errMsg(e)); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [status]);

  const request = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api('/api/approvals', { method: 'POST', body: { action: 'request', title: form.title, action_type: form.action_type, payload: { note: form.note } } });
      notify('ok', 'Approval requested (default-deny until decided).'); setShow(false);
      setForm({ title: '', action_type: 'generic', note: '' }); load();
    } catch (e) { notify('err', errMsg(e)); }
  };
  const decide = async (id: number, decision: 'approved' | 'denied') => {
    if (!confirm(`${decision === 'approved' ? 'Approve' : 'Deny'} request #${id}?`)) return;
    try { await api('/api/approvals', { method: 'POST', body: { action: 'decide', id, decision } }); notify('ok', `Request ${decision}.`); load(); }
    catch (e) { notify('err', errMsg(e)); }
  };

  if (loading) return <Spinner label="Loading approvals" />;
  if (error) return <ErrorBox message={error} onRetry={load} />;
  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div><h1 className="page-title">Approvals</h1><p className="page-sub">Default deny. Requesters cannot self-approve (admin override only).</p></div>
        <div className="flex gap-2">
          <select aria-label="Filter by status" className={inputCls} value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All</option><option value="pending">pending</option><option value="approved">approved</option><option value="denied">denied</option>
          </select>
          {canWrite && <button onClick={() => setShow(true)} className={btnPrimary}>Request</button>}
        </div>
      </div>
      {rows.length === 0 ? <div className="mt-5"><Empty title="No approvals" hint="Requests from tasks and the Telegram bot appear here." /></div> : (
        <div className="mt-5 grid gap-3 md:grid-cols-2">
          {rows.map((a) => (
            <article key={a.id} className="card">
              <div className="flex items-start justify-between gap-2">
                <h2 className="font-extrabold">#{a.id} {a.title}</h2>
                <ModePill mode={a.status} />
              </div>
              <p className="mt-1 text-sm text-[#57534e]">{a.action_type} · requested by {a.requested_by} · {new Date(a.created_at).toLocaleString()}</p>
              {a.decided_by && <p className="text-sm text-[#57534e]">decided by {a.decided_by} · {a.decided_at ? new Date(a.decided_at).toLocaleString() : ''}</p>}
              <button className="mt-1 text-sm font-bold underline" onClick={() => setOpen(open === a.id ? null : a.id)}>{open === a.id ? 'Hide payload' : 'Show payload'}</button>
              {open === a.id && <pre className="mt-1 overflow-x-auto rounded-xl bg-[#141414] p-2 text-xs text-[#FFC800]">{JSON.stringify(a.payload, null, 2)}</pre>}
              {canWrite && a.status === 'pending' && (
                <div className="mt-3 flex gap-2">
                  <button className={btnPrimary} onClick={() => decide(a.id, 'approved')}>Approve</button>
                  <button className={btnSecondary} onClick={() => decide(a.id, 'denied')}>Deny</button>
                </div>
              )}
            </article>
          ))}
        </div>
      )}
      {show && (
        <Modal title="Request approval" onClose={() => setShow(false)}>
          <form onSubmit={request} className="flex flex-col gap-4">
            <Field label="Title" htmlFor="at"><input id="at" className={inputCls} value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required maxLength={200} /></Field>
            <Field label="Action type" htmlFor="aa"><input id="aa" className={inputCls} value={form.action_type} onChange={(e) => setForm({ ...form, action_type: e.target.value })} maxLength={80} /></Field>
            <Field label="Note" htmlFor="an"><textarea id="an" className={inputCls} rows={3} value={form.note} onChange={(e) => setForm({ ...form, note: e.target.value })} maxLength={1000} /></Field>
            <div className="flex justify-end gap-2"><button type="button" className={btnSecondary} onClick={() => setShow(false)}>Cancel</button><button className={btnPrimary} type="submit">Submit request</button></div>
          </form>
        </Modal>
      )}
      <Toasts toasts={toasts} />
    </div>
  );
}
