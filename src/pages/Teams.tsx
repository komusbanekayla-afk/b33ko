import { useEffect, useState } from 'react';
import { api, errMsg } from '../lib/api';
import { ErrorBox, Spinner, ModePill, Toasts, useToasts, btnPrimary, btnSecondary } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';

type Agent = { id:number; name:string; kind:string; provider:string; model:string|null; status:string; heartbeat_at:string|null };
const TEAMS = [
 {name:'Executive Office',kind:'executive',purpose:'Coordinate priorities, delegate work and report progress.',roles:['Chief of Staff','Strategy Lead','Programme Manager']},
 {name:'Engineering & Platform',kind:'engineering',purpose:'Build and maintain the application, APIs and infrastructure.',roles:['Platform Engineer','Backend Engineer','Frontend Engineer','DevOps Engineer']},
 {name:'AI & Research',kind:'research',purpose:'Evaluate models, tools, agent frameworks and knowledge quality.',roles:['AI Researcher','Model Evaluator','Knowledge Engineer']},
 {name:'Quality & Release',kind:'qa',purpose:'Verify features, run regression tests and validate releases.',roles:['QA Engineer','Test Automation','Release Manager']},
 {name:'Security Operations',kind:'security',purpose:'Defensive monitoring, application security and incident triage.',roles:['SOC Analyst','AppSec Engineer','Incident Responder']},
 {name:'OSINT & Intelligence',kind:'osint',purpose:'Lawful public-source research, evidence validation and reporting.',roles:['Research Analyst','Threat Intelligence Analyst']},
 {name:'Business Operations',kind:'operations',purpose:'Documentation, customer operations and communications.',roles:['Operations Lead','Support Specialist','Documentation Lead']},
];
export default function Teams(){
 const [agents,setAgents]=useState<Agent[]>([]); const [loading,setLoading]=useState(true); const [error,setError]=useState('');
 const [busy,setBusy]=useState(''); const {role}=useAuth(); const {toasts,notify}=useToasts();
 const canWrite=role==='admin'||role==='operator';
 const load=async()=>{try{setError('');setAgents(await api<Agent[]>('/api/agents'));}catch(e){setError(errMsg(e));}finally{setLoading(false);}};
 useEffect(()=>{void load();},[]);
 const provision=async(team:typeof TEAMS[number],roleName:string)=>{
  const key=team.kind+':'+roleName;
  setBusy(key);
  try{await api('/api/agents',{method:'POST',body:{name:roleName,kind:team.kind,provider:'unassigned',model:null,config:{team:team.name,team_role:roleName,provisioned_from:'teams_workspace'}}});notify('ok',roleName+' added to '+team.name+'.');await load();}
  catch(e){notify('err',errMsg(e));}finally{setBusy('');}
 };
 if(loading)return <Spinner label="Loading internal teams"/>;
 if(error)return <ErrorBox message={error} onRetry={load}/>;
 return <div>
  <div className="flex flex-wrap items-end justify-between gap-3"><div><h1 className="page-title">Internal Teams</h1><p className="page-sub">A coordinated organisation using B33KO's real agent registry. Provision specialist agent seats and monitor their status.</p></div><button className={btnSecondary} onClick={()=>void load()}>Refresh teams</button></div>
  <div className="mt-5 grid gap-4 md:grid-cols-2">
   {TEAMS.map(team=>{const members=agents.filter(a=>a.kind===team.kind);return <section className="card" key={team.kind}>
    <div className="flex items-start justify-between gap-3"><div><h2 className="text-lg font-extrabold">{team.name}</h2><p className="mt-1 text-sm text-[#57534e]">{team.purpose}</p></div><span className="rounded-full bg-stone-100 px-3 py-1 text-xs font-bold">{members.length} agents</span></div>
    <div className="mt-4 divide-y divide-stone-200">{team.roles.map(r=>{const member=members.find(a=>a.name===r);return <div key={r} className="flex items-center justify-between gap-2 py-2.5"><div className="min-w-0"><p className="text-sm font-bold">{r}</p>{member?<p className="text-xs text-stone-500">{member.provider}{member.model?' / '+member.model:''}</p>:<p className="text-xs text-stone-500">Not provisioned</p>}</div>{member?<ModePill mode={member.status}/>:canWrite?<button className={btnSecondary} disabled={!!busy} onClick={()=>void provision(team,r)}>{busy===team.kind+':'+r?'Adding…':'Add agent'}</button>:<span className="text-xs text-stone-400">Admin required</span>}</div>})}</div>
   </section>})}
  </div>
  <p className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-950">Provisioning creates real agent registry records. A record is not proof that an agent is running: assign a configured model provider and verify its heartbeat before treating that team member as operational.</p>
  <Toasts toasts={toasts}/>
 </div>;
}
