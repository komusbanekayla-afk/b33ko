import { useEffect, useState } from 'react';
import { api, errMsg } from '../lib/api';
import { Spinner, ErrorBox, ModePill, Field, inputCls, btnPrimary, btnSecondary, Toasts, useToasts } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

interface TgStatus { bot_username: string; token_configured: boolean; allowlist_count: number; mode: string; live: { username: string; id: number } | null; deeplinks: string[] }
interface AllowedTelegramUser { id: string; telegram_user_id: string; display_name: string | null; enabled: boolean; created_at: string }

export default function Telegram() {
  const [st, setSt] = useState<TgStatus | null>(null);
  const [error, setError] = useState('');
  const [parseIn, setParseIn] = useState('/status');
  const [parseOut, setParseOut] = useState<unknown>(null);
  const [chatId, setChatId] = useState('');
  const [text, setText] = useState('');
  const [allowedUsers, setAllowedUsers] = useState<AllowedTelegramUser[]>([]);
  const [allowlistBusy, setAllowlistBusy] = useState(false);
  const [telegramUserId, setTelegramUserId] = useState('');
  const [displayName, setDisplayName] = useState('');
  const { toasts, notify } = useToasts();
  const { role } = useAuth();
  const canWrite = role === 'admin' || role === 'operator';
  const isAdmin = role === 'admin';

  const load = async (live = false) => {
    try { setError(''); setSt(await api<TgStatus>(`/api/telegram${live ? '?live=1' : ''}`)); }
    catch (e) { setError(errMsg(e)); }
  };
  const loadAllowlist = async () => {
    if (!isAdmin) return;
    try { setAllowlistBusy(true); setAllowedUsers(await api<AllowedTelegramUser[]>('/api/telegram-users')); }
    catch (e) { notify('err', errMsg(e)); }
    finally { setAllowlistBusy(false); }
  };
  useEffect(() => { void load(); }, []);
  useEffect(() => { if (isAdmin) void loadAllowlist(); }, [isAdmin]);

  const addUser = async (e: React.FormEvent) => {
    e.preventDefault();
    const id = telegramUserId.trim();
    if (!/^[0-9]{1,20}$/.test(id)) { notify('err', 'Enter the numeric Telegram user ID.'); return; }
    try {
      await api('/api/telegram-users', { method: 'POST', body: { telegram_user_id: id, display_name: displayName.trim() } });
      setTelegramUserId(''); setDisplayName('');
      notify('ok', 'Telegram user added to the allowlist.');
      await loadAllowlist(); await load();
    } catch (e) { notify('err', errMsg(e)); }
  };
  const setUserEnabled = async (user: AllowedTelegramUser, enabled: boolean) => {
    try {
      await api('/api/telegram-users', { method: 'PUT', body: { id: user.id, enabled } });
      notify('ok', enabled ? 'Telegram access enabled.' : 'Telegram access disabled.');
      await loadAllowlist(); await load();
    } catch (e) { notify('err', errMsg(e)); }
  };
  const removeUser = async (user: AllowedTelegramUser) => {
    try {
      await api('/api/telegram-users', { method: 'DELETE', body: { id: user.id } });
      notify('ok', 'Telegram user removed.');
      await loadAllowlist(); await load();
    } catch (e) { notify('err', errMsg(e)); }
  };

  const parse = async (e: React.FormEvent) => {
    e.preventDefault();
    try { setParseOut(await api('/api/telegram', { method: 'POST', body: { action: 'parse_test', text: parseIn } })); }
    catch (e) { notify('err', errMsg(e)); }
  };
  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    try { const r = await api<{ message_id: number }>('/api/telegram', { method: 'POST', body: { action: 'send', chat_id: chatId, text } }); notify('ok', `Sent (message ${r.message_id}).`); setText(''); }
    catch (e) { notify('err', errMsg(e)); }
  };

  if (error && !st) return <ErrorBox message={error} onRetry={() => load()} />;
  if (!st) return <Spinner label="Loading telegram status" />;
  return (
    <div>
      <h1 className="page-title">Telegram</h1>
      <p className="page-sub">Bot {st.bot_username} · allow-list enforced · default deny outside the allow-list.</p>
      <div className="mt-5 grid gap-4 lg:grid-cols-2">
        <section className="card" aria-label="Connection">
          <div className="flex items-center justify-between"><h2 className="text-lg font-extrabold">Connection</h2><ModePill mode={st.mode} /></div>
          <ul className="mt-3 text-sm">
            <li>Token configured: <strong>{st.token_configured ? 'Yes' : 'No'}</strong></li>
            <li>Allow-list entries: <strong>{allowedUsers.length || st.allowlist_count}</strong></li>
            <li>Live identity: <strong>{st.live ? `@${st.live.username} (${st.live.id})` : 'not checked'}</strong></li>
            <li>Deeplinks: <span className="font-mono text-xs">{st.deeplinks.join(', ')}</span></li>
          </ul>
          {!st.token_configured && <p className="mt-3 rounded-xl bg-stone-100 p-3 text-sm" role="note">Telegram is <strong>unavailable</strong>: TELEGRAM_BOT_TOKEN is not set on the server. Webhook and sends are blocked until an operator configures it. See Docs → Installation.</p>}
          {canWrite && <div className="mt-3 flex gap-2"><button className={btnSecondary} onClick={() => load(true)}>Check live (getMe)</button></div>}
        </section>
        <section className="card" aria-label="Command parser test (mocked)">
          <div className="flex items-center justify-between"><h2 className="text-lg font-extrabold">Command parser</h2><ModePill mode="mocked" /></div>
          <p className="text-sm text-[#57534e]">Local parse only — nothing is sent. Supported: /start /help /status /tasks /task /approvals /yes /no.</p>
          <form onSubmit={parse} className="mt-3 flex gap-2">
            <input aria-label="Command to parse" className={inputCls} value={parseIn} onChange={(e) => setParseIn(e.target.value)} />
            <button className={btnSecondary} type="submit">Parse</button>
          </form>
          {parseOut !== null && <pre className="mt-2 overflow-x-auto rounded-xl bg-[#141414] p-3 text-xs text-[#FFC800]">{JSON.stringify(parseOut, null, 2)}</pre>}
        </section>
      </div>

      <section className="card mt-4" aria-label="Telegram access management">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div><h2 className="text-lg font-extrabold">Allowed Telegram users</h2><p className="text-sm text-[#57534e]">Only administrators can add, disable or remove access. Use the numeric Telegram user ID, not a username.</p></div>
          <span className="rounded-full bg-stone-100 px-3 py-1 text-xs font-bold">{allowedUsers.filter(u => u.enabled).length} enabled</span>
        </div>
        {isAdmin ? <>
          <form onSubmit={addUser} className="mt-4 grid gap-3 md:grid-cols-[1fr_1fr_auto]">
            <Field label="Telegram user ID" htmlFor="telegram-user-id"><input id="telegram-user-id" inputMode="numeric" pattern="[0-9]{1,20}" className={inputCls} value={telegramUserId} onChange={e => setTelegramUserId(e.target.value)} placeholder="e.g. 123456789" required /></Field>
            <Field label="Display name (optional)" htmlFor="telegram-display-name"><input id="telegram-display-name" className={inputCls} value={displayName} onChange={e => setDisplayName(e.target.value)} maxLength={100} placeholder="Name for your reference" /></Field>
            <div className="flex items-end"><button className={btnPrimary} type="submit">Add user</button></div>
          </form>
          <div className="mt-4 divide-y divide-stone-200">
            {allowlistBusy && <p className="py-3 text-sm text-stone-500">Loading access list…</p>}
            {!allowlistBusy && allowedUsers.length === 0 && <p className="py-3 text-sm text-stone-500">No users have been added. Access remains denied to everyone not explicitly allowed.</p>}
            {allowedUsers.map(user => <div key={user.id} className="flex flex-wrap items-center gap-3 py-3">
              <div className="min-w-0 flex-1"><p className="truncate text-sm font-bold">{user.display_name || 'Telegram user'}</p><p className="font-mono text-xs text-stone-500">{user.telegram_user_id}</p></div>
              <span className={user.enabled ? 'rounded-full bg-emerald-100 px-2.5 py-1 text-xs font-bold text-emerald-800' : 'rounded-full bg-stone-200 px-2.5 py-1 text-xs font-bold text-stone-600'}>{user.enabled ? 'Enabled' : 'Disabled'}</span>
              <button type="button" className={btnSecondary} onClick={() => setUserEnabled(user, !user.enabled)}>{user.enabled ? 'Disable' : 'Enable'}</button>
              <button type="button" className="rounded-full border border-red-200 px-3 py-2 text-xs font-bold text-red-700 hover:bg-red-50" onClick={() => removeUser(user)}>Remove</button>
            </div>)}
          </div>
          <button type="button" className={btnSecondary} onClick={() => void loadAllowlist()}>Refresh list</button>
        </> : <p className="mt-3 text-sm text-stone-500">Access-list management is restricted to administrators.</p>}
      </section>

      <section className="card mt-4" aria-label="Send message">
        <h2 className="text-lg font-extrabold">Send a message</h2>
        <p className="text-sm text-[#57534e]">Operator+. Only allow-listed chat ids. Fails honestly when unconfigured.</p>
        {canWrite ? (
          <form onSubmit={send} className="mt-3 grid gap-3 md:grid-cols-[200px_1fr_auto]">
            <Field label="Chat ID" htmlFor="tgc"><input id="tgc" className={inputCls} value={chatId} onChange={(e) => setChatId(e.target.value)} required /></Field>
            <Field label="Text" htmlFor="tgt"><input id="tgt" className={inputCls} value={text} onChange={(e) => setText(e.target.value)} required maxLength={4000} /></Field>
            <div className="flex items-end"><button className={btnPrimary} type="submit">Send</button></div>
          </form>
        ) : <p className="mt-2 text-sm text-[#77716a]">Viewers cannot send.</p>}
      </section>
      <Toasts toasts={toasts} />
    </div>
  );
}
