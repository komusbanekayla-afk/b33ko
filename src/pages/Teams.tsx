import { useEffect, useState } from 'react';
import { api, errMsg } from '../lib/api';
import { ErrorBox, Spinner, ModePill, Toasts, useToasts, btnPrimary, btnSecondary } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

type Agent={id:number;name:string;kind:string;provider:string;model:string|null;status:string;heartbeat_at:string|null};
type Task={id:string;department:string;title:string;status:string;attempts:number;trace_id:string;result?:{reply?:string};error?:string;created_at:number};
type Team={name:string;kind:string;purpose:string;roles:string[]};
type Notification={id:string;title:string;body:string;status:string;channel:string;created_at:number};
const TEAMS:Team[]=[
{name:'Executive Office',kind:'executive',purpose:'Coordinate priorities and delegate work.',roles:['Chief of Staff','Strategy Lead','Programme Manager']},
{name:'Engineering & Platform',kind:'engineering',purpose:'Build and maintain B33KO.',roles:['Platform Engineer','Backend Engineer','Frontend Engineer','DevOps Engineer']},
{name:'AI & Research',kind:'research',purpose:'Evaluate models and improve knowledge quality.',roles:['AI Researcher','Model Evaluator','Knowledge Engineer']},
{name:'Quality & Release',kind:'qa',purpose:'Verify changes and releases.',roles:['QA Engineer','Test Automation','Release Manager']},
{name:'Security Operations',kind:'security',purpose:'Defensive monitoring and incident triage.',roles:['SOC Analyst','AppSec Engineer','Incident Responder']},
{name:'OSINT & Intelligence',kind:'osint',purpose:'Lawful public-source research and evidence validation.',roles:['Research Analyst','Threat Intelligence Analyst']},
{name:'Business Operations',kind:'operations',purpose:'Documentation, communications and support.',roles:['Operations Lead','Support Specialist','Documentation Lead']}
];
export default function Teams(){
 const [agents,setAgents]=useState<Agent[]>([]),[tasks,setTasks]=useState<Task[]>([]),[notifications,setNotifications]=useState<Notification[]>([]);
 const [loading,setLoading]=useState(true),[error,setError]=useState(''),[busy,setBusy]=useState('');
 const [department,setDepartment]=useState('executive'),[title,setTitle]=useState(''),[message,setMessage]=useState('');
 const {role}=useAuth(),{toasts,notify}=useToasts(),canWrite=role==='admin'||role==='operator';
 const load=async()=>{try{setError('');const [a,t,n]=await Promise.all([api<Agent[]>('/api/agents'),api<{tasks:Task[]}>('/api/tasks'),api<{notifications:Notification[]}>('/api/notifications')]);setAgents(a);setTasks(t.tasks||[]);setNotifications((n.notifications||[]).filter(x=>x.channel==='dashboard'));}catch(e){setError(errMsg(e));}finally{setLoading(false);}};
 useEffect(()=>{void load();const timer=setInterval(()=>void load(),8000);return()=>clearInterval(timer);},[]);
 const provision=async(team:Team,name:string)=>{setBusy(name);try{await api('/api/agents',{method:'POST',body:{name,kind:team.kind,provider:'unassigned',config:{team:team.name,team_role:name}}});notify('ok','Agent registry record created. Configure a provider before execution.');await load();}catch(e){notify('err',errMsg(e));}finally{setBusy('');}};
 const submit=async(e:React.FormEvent)=>{e.preventDefault();setBusy('submit');try{await api('/api/tasks',{method:'POST',body:{department,title,payload:{message},idempotency_key:crypto.randomUUID(),max_attempts:3}});setTitle('');setMessage('');notify('ok','Task durably queued.');await load();}catch(e){notify('err',errMsg(e));}finally{setBusy('');}};
 const run=async(id:string)=>{setBusy(id);try{await api('/api/tasks/'+encodeURIComponent(id)+'/run',{method:'POST',body:{}});await load();}catch(e){notify('err',errMsg(e));}finally{setBusy('');}};
 const cancel=async(id:string)=>{setBusy(id);try{await api('/api/tasks/'+encodeURIComponent(id)+'/cancel',{method:'POST',body:{}});await load();}catch(e){notify('err',errMsg(e));}finally{setBusy('');}};
 const acknowledge=async(id:string)=>{setBusy(id);try{await api('/api/notifications',{method:'POST',body:{action:'ack',id}});await load();}catch(e){notify('err',errMsg(e));}finally{setBusy('');}};
 if(loading)return <Spinner label="Loading teams and orchestration"/>;
 if(error)return <ErrorBox message={error} onRetry={load}/>;
 return <div>
 <div className="flex flex-wrap items-end justify-between gap-3"><div><h1 className="page-title">Internal Teams</h1><p className="page-sub">Seven departments, shared agent registry and durable task execution.</p></div><button className={btnSecondary} onClick={()=>void load()}>Refresh</button></div>
 <section className="card mt-5"><h2 className="text-lg font-extrabold">Delegate a task</h2><p className="mt-1 text-sm text-stone-500">Tasks are persisted in the shared queue. They execute when an authorised worker tick claims them; configure a recurring worker trigger for unattended processing.</p>
 <form onSubmit={submit} className="mt-3 grid gap-3"><label className="text-sm font-bold">Department<select className="mt-1 w-full rounded-xl border p-3" value={department} onChange={e=>setDepartment(e.target.value)}>{TEAMS.map(t=><option value={t.kind} key={t.kind}>{t.name}</option>)}</select></label>
 <label className="text-sm font-bold">Task title<input className="mt-1 w-full rounded-xl border p-3" value={title} onChange={e=>setTitle(e.target.value)} maxLength={200} required/></label>
 <label className="text-sm font-bold">Instructions<textarea className="mt-1 w-full rounded-xl border p-3" rows={3} value={message} onChange={e=>setMessage(e.target.value)} maxLength={12000} required/></label>
 <div><button className={btnPrimary} disabled={!canWrite||!!busy}> {busy==='submit'?'Queueing…':'Submit task'}</button></div></form></section>
 <section className="card mt-4" aria-labelledby="notification-heading"><div className="flex items-center justify-between gap-3"><h2 id="notification-heading" className="text-lg font-extrabold">Notifications</h2><span className="text-xs text-stone-500" aria-live="polite">{notifications.length} dashboard items</span></div>{notifications.length===0?<p className="py-3 text-sm text-stone-500">No dashboard notifications yet.</p>:<ul className="mt-2 divide-y">{notifications.map(n=><li key={n.id} className="flex flex-wrap items-center justify-between gap-3 py-3"><div><p className="font-bold">{n.title}</p><p className="text-sm text-stone-600">{n.body}</p></div>{n.status!=='delivered'&&<button className={btnSecondary} disabled={!!busy} onClick={()=>void acknowledge(n.id)}>Acknowledge</button>}</li>)}</ul>}</section>
 <section className="card mt-4"><h2 className="text-lg font-extrabold">Task execution</h2>{tasks.length===0?<p className="py-4 text-sm text-stone-500">No tasks submitted yet.</p>:<div className="divide-y">{tasks.map(t=><div key={t.id} className="py-3"><div className="flex flex-wrap items-center justify-between gap-2"><div><p className="font-bold">{t.title}</p><p className="text-xs text-stone-500">{t.department} · {t.attempts} attempts · trace {t.trace_id.slice(0,8)}</p></div><ModePill mode={t.status}/></div>{t.result?.reply&&<p className="mt-2 rounded-xl bg-stone-50 p-3 text-sm">{t.result.reply}</p>}{t.error&&<p className="mt-2 text-sm text-red-700">{t.error}</p>}<div className="mt-2 flex gap-2">{t.status==='queued'&&<button className={btnSecondary} disabled={!!busy} onClick={()=>void run(t.id)}>Run once</button>}{['queued','running'].includes(t.status)&&<button className={btnSecondary} disabled={!!busy} onClick={()=>void cancel(t.id)}>Cancel</button>}</div></div>)}</div>}</section>
 <div className="mt-5 grid gap-4 md:grid-cols-2">{TEAMS.map(team=>{const members=agents.filter(a=>a.kind===team.kind);return <section className="card" key={team.kind}><div className="flex justify-between gap-2"><div><h2 className="text-lg font-extrabold">{team.name}</h2><p className="text-sm text-stone-500">{team.purpose}</p></div><span className="text-xs font-bold">{members.length} agents</span></div><div className="mt-3 divide-y">{team.roles.map(name=>{const m=members.find(a=>a.name===name);return <div className="flex items-center justify-between py-2" key={name}><div><p className="text-sm font-bold">{name}</p><p className="text-xs text-stone-500">{m?m.provider:'Not provisioned'}</p></div>{m?<ModePill mode={m.status}/>:canWrite?<button className={btnSecondary} disabled={!!busy} onClick={()=>void provision(team,name)}>{busy===name?'Adding…':'Add agent'}</button>:null}</div>})}</div></section>})}</div>
 <p className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-950">Task execution is queue-backed. Use the Queue page to inspect jobs, retries, leases and worker outcomes. For unattended processing, configure a scheduled worker trigger. Live model execution requires provider credentials.</p><Toasts toasts={toasts}/>
 </div>;
}
