import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Bot, X, Send, Plus, LoaderCircle, Sparkles, MessageCircle, Minimize2 } from 'lucide-react';
import { api, errMsg } from '../lib/api';

type ChatMessage = { role: 'user' | 'assistant'; content: string };

export default function FloatingAssistant() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (open) {
      window.setTimeout(() => inputRef.current?.focus(), 80);
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
    }
  }, [open, messages, busy]);

  const reset = () => { setMessages([]); setDraft(''); setError(''); };

  const send = async (event?: FormEvent) => {
    event?.preventDefault();
    const message = draft.trim();
    if (!message || busy) return;
    setDraft('');
    setError('');
    setMessages((old) => [...old, { role: 'user', content: message }]);
    setBusy(true);
    try {
      const result = await api<{ reply: string }>('/api/agent-chat', {
        method: 'POST',
        body: { message },
      });
      setMessages((old) => [...old, { role: 'assistant', content: result.reply }]);
    } catch (e) {
      setError(errMsg(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      {open && (
        <section className="fixed inset-0 z-[80] flex flex-col bg-[#11110f] text-[#f8f5ed] shadow-2xl sm:inset-auto sm:bottom-24 sm:right-6 sm:h-[min(680px,calc(100vh-8rem))] sm:w-[min(440px,calc(100vw-2rem))] sm:overflow-hidden sm:rounded-[1.75rem] sm:border sm:border-white/10" aria-label="B33KO assistant" aria-live="polite">
          <header className="flex items-center gap-3 border-b border-white/10 bg-[#191916] px-4 py-4">
            <div className="grid h-10 w-10 place-items-center rounded-2xl bg-[#ffc800] text-[#141414]"><Bot size={21} /></div>
            <div className="min-w-0 flex-1">
              <p className="font-extrabold tracking-tight">B33KO <span className="ml-1 text-[#ffc800]">Agent</span></p>
              <p className="text-[11px] text-stone-400">Your workspace assistant</p>
            </div>
            <button type="button" onClick={reset} className="rounded-xl p-2 text-stone-400 hover:bg-white/10 hover:text-white" aria-label="New conversation" title="New conversation"><Plus size={18}/></button>
            <button type="button" onClick={() => setOpen(false)} className="rounded-xl p-2 text-stone-400 hover:bg-white/10 hover:text-white" aria-label="Close assistant"><X size={19}/></button>
          </header>

          <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto px-4 py-5">
            {messages.length === 0 && (
              <div className="flex min-h-full flex-col justify-center">
                <div className="mb-4 grid h-12 w-12 place-items-center rounded-2xl border border-[#ffc800]/30 bg-[#ffc800]/10 text-[#ffc800]"><Sparkles size={23}/></div>
                <p className="text-2xl font-black tracking-tight">What are we getting done?</p>
                <p className="mt-2 max-w-xs text-sm leading-6 text-stone-400">Ask B33KO to think, research, plan or help with a task. Connected tools depend on your active configuration and permissions.</p>
                <div className="mt-5 grid gap-2">
                  {['Help me plan a project','Research an idea and compare options','Review my next engineering steps'].map((suggestion) => (
                    <button key={suggestion} type="button" onClick={() => setDraft(suggestion)} className="rounded-xl border border-white/10 px-3 py-2.5 text-left text-xs font-semibold text-stone-300 transition hover:border-[#ffc800]/50 hover:bg-white/5">{suggestion}</button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m, i) => (
              <div key={i} className={m.role === 'user' ? 'flex justify-end' : 'flex justify-start'}>
                <div className={m.role === 'user' ? 'max-w-[88%] rounded-2xl rounded-br-md bg-[#ffc800] px-3.5 py-3 text-sm font-medium leading-6 text-[#171612]' : 'max-w-[92%] rounded-2xl rounded-bl-md border border-white/10 bg-[#20201c] px-3.5 py-3 text-sm leading-6 text-stone-100'}>
                  <p className="mb-1 text-[10px] font-extrabold uppercase tracking-wider opacity-60">{m.role === 'user' ? 'You' : 'B33KO'}</p>
                  <p className="whitespace-pre-wrap break-words">{m.content}</p>
                </div>
              </div>
            ))}
            {busy && <div className="flex items-center gap-2 text-xs text-stone-400"><LoaderCircle size={15} className="animate-spin text-[#ffc800]"/> B33KO is thinking…</div>}
            {error && <div role="alert" className="rounded-xl border border-red-400/20 bg-red-400/10 p-3 text-xs leading-5 text-red-200">{error} <button type="button" onClick={() => setDraft(messages.filter(m => m.role === 'user').at(-1)?.content || '')} className="ml-1 font-bold underline">Retry</button></div>}
          </div>

          <form onSubmit={send} className="border-t border-white/10 bg-[#191916] p-3">
            <div className="flex items-end gap-2 rounded-2xl border border-white/10 bg-[#10100e] p-2 focus-within:border-[#ffc800]/60">
              <textarea ref={inputRef} rows={1} value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); void send(); } }} placeholder="Message B33KO…" aria-label="Message B33KO" className="max-h-28 min-h-10 flex-1 resize-y bg-transparent px-2 py-2 text-sm text-white outline-none placeholder:text-stone-500" maxLength={12000}/>
              <button type="submit" disabled={!draft.trim() || busy} className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-[#ffc800] text-[#141414] transition hover:bg-[#ffda4d] disabled:cursor-not-allowed disabled:opacity-40" aria-label="Send message"><Send size={17}/></button>
            </div>
            <p className="mt-2 px-1 text-[10px] text-stone-500">Enter to send · Shift + Enter for a new line</p>
          </form>
        </section>
      )}
      <button type="button" onClick={() => setOpen((v) => !v)} className="fixed bottom-5 right-5 z-[81] flex items-center gap-2 rounded-full border border-[#ffe37a]/30 bg-[#ffc800] px-4 py-3.5 text-sm font-black text-[#171612] shadow-[0_12px_40px_rgba(0,0,0,.28)] transition hover:-translate-y-0.5 hover:bg-[#ffda4d] focus-visible:outline focus-visible:outline-4 focus-visible:outline-offset-4 focus-visible:outline-[#ffc800] sm:bottom-6 sm:right-6" aria-label={open ? 'Close B33KO assistant' : 'Open B33KO assistant'} aria-expanded={open}>
        {open ? <Minimize2 size={18}/> : <MessageCircle size={19}/>}
        <span>{open ? 'Close' : 'Ask B33KO'}</span>
      </button>
    </>
  );
}
