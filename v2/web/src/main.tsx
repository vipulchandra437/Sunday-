import {useEffect, useRef, useState} from 'react';
import type {FormEvent} from 'react';
import {createRoot} from 'react-dom/client';
import {ApiError, loadTasks, parseTask, request} from './api';
import type {Task} from './api';
import './style.css';

const label = (t: Task) => t.plan.action === 'window.list' ? 'List open windows' : 'Focus ' + t.plan.target;
const status = (t: Task) => t.state === 'completed' && t.verified ? 'Verified · simulated' : t.state;
const commands = ['list open apps','focus calculator','focus notepad','खुले ऐप दिखाओ','calculator par focus karo'];
type Notice = {kind:'info'|'error'; text:string};
function App(){
  const [token,setToken] = useState('');
  const [inputToken,setInputToken] = useState('');
  const [command,setCommand] = useState('');
  const [tasks,setTasks] = useState<Task[]>([]);
  const [selected,setSelected] = useState<string|null>(null);
  const [connected,setConnected] = useState(false);
  const [busy,setBusy] = useState(false);
  const [paused,setPaused] = useState(false);
  const [notice,setNotice] = useState<Notice>({kind:'info',text:'Connect to the local development service to begin.'});
  const [lastCheck,setLastCheck] = useState('');
  const [online,setOnline] = useState(navigator.onLine);
  const auth = useRef('');
  const lock = useRef(false);
  const active = useRef<AbortController|null>(null);
  const generation = useRef(0);
  const current = tasks.find(t=>t.task_id===selected);
  const pending = tasks.filter(t=>t.state==='preview');
  const available = Boolean(token && connected && online && !busy);
  function reset(message='Disconnected. Reconnect to recover server history; in-flight requests may have completed.'){
    generation.current++; active.current?.abort(); active.current=null; lock.current=false; auth.current='';
    setToken('');setInputToken('');setTasks([]);setSelected(null);setCommand('');setConnected(false);
    setBusy(false);setPaused(false);setLastCheck('');setNotice({kind:'info',text:message});
  }
  async function run(work:(signal:AbortSignal, key:string, valid:()=>boolean)=>Promise<void>, key=auth.current){
    if (lock.current) return;
    const g=generation.current; const valid=()=>g===generation.current;
    lock.current=true;setBusy(true);
    const controller=new AbortController();active.current=controller;
    const timer=window.setTimeout(()=>controller.abort(),10000);
    try { await work(controller.signal,key,valid); }
    catch(e){
      if (!valid()) return;
      if(e instanceof ApiError && e.status===401){ reset(e.message); return; }
      if(!(e instanceof ApiError) || e.status!==422){setConnected(false);}
      setNotice({kind:'error',text:e instanceof ApiError ? e.message : 'Connection or response could not be verified. Refresh history before acting.'});
    } finally {
      clearTimeout(timer);
      if(valid()){active.current=null;lock.current=false;setBusy(false);}
    }
  }
  function update(list:Task[], valid:()=>boolean){
    if(!valid())return;
    setTasks(list);setConnected(true);setLastCheck(new Date().toLocaleTimeString());
    setSelected(previous=>list.some(t=>t.task_id===previous)?previous:list[0]?.task_id??null);
  }
  async function refresh(signal:AbortSignal,key:string,valid:()=>boolean){
    const health=await request(key,'/health',signal) as Record<string,unknown>;
    if(health.status!=='ready'||health.simulation_only!==true||health.cloud_ai_enabled!==false||health.device_connected!==false)throw new Error('Unexpected service mode');
    update(await loadTasks(key,signal),valid);
  }
  function connect(e:FormEvent){
    e.preventDefault();
    const key=inputToken;setInputToken('');
    if(!key||key.length<32){setNotice({kind:'error',text:'Enter your private development token (at least 32 characters).'});return;}
    void run(async(signal,_,valid)=>{
      await refresh(signal,key,valid);
      if(valid()){auth.current=key;setToken(key);setNotice({kind:'info',text:'Connected to the simulation service. No device or live AI is connected.'});}
    },key);
  }
  function getHistory(){if(!auth.current||!navigator.onLine)return;void run(async(s,k,v)=>{await refresh(s,k,v);if(v())setNotice({kind:'info',text:'History refreshed from the server.'});});}
  function preview(e:FormEvent){
    e.preventDefault(); if(!available||paused||!command.trim())return;
    const text=command.trim(); setCommand('');
    void run(async(s,k,v)=>{
      const t=parseTask(await request(k,'/tasks/preview',s,{command:text}));
      if(t.state!=='preview')throw new Error('Unexpected preview state');
      if(v()){setTasks(old=>[t,...old.filter(x=>x.task_id!==t.task_id)]);setSelected(t.task_id);setNotice({kind:'info',text:'Preview ready. Review the exact simulated action before running.'});}
    });
  }
  function act(t:Task,action:'simulate'|'cancel'){
    if(!available||t.state!=='preview'||(action==='simulate'&&(paused||t.expires_in_seconds===0)))return;
    void run(async(s,k,v)=>{
      const result=parseTask(await request(k,'/tasks/'+t.task_id+'/'+action,s,{}));
      if(result.task_id!==t.task_id||result.plan.action!==t.plan.action||result.plan.target!==t.plan.target)throw new Error('Receipt mismatch');
      if(v()){setTasks(old=>old.map(x=>x.task_id===t.task_id?result:x));
        setNotice({kind:result.state==='failed'?'error':'info',text:result.state==='completed'?'Simulation receipt verified. No real action occurred.':result.state==='cancelled'?'Preview cancelled.': 'Server reports '+result.state+'.'});}
    });
  }
  function stop(){
    setPaused(true);
    if(!available)return;
    void run(async(s,k,v)=>{
      const list=await loadTasks(k,s);
      let count=0;
      for(const t of list.filter(x=>x.state==='preview')){
        try{const r=parseTask(await request(k,'/tasks/'+t.task_id+'/cancel',s,{}));if(r.task_id!==t.task_id||r.state!=='cancelled')throw new Error('Cancel not verified');count++;}
        catch(e){if(!(e instanceof ApiError && e.status===409))throw e;}
      }
      await refresh(s,k,v);
      if(v())setNotice({kind:'info',text:count+' pending preview(s) cancelled. New actions paused in this tab; refresh to confirm server state.'});
    });
  }
  useEffect(()=>{
    const off=()=>{setOnline(false);setConnected(false);setNotice({kind:'error',text:'Offline. Actions disabled; reconnect and refresh.'});};
    const on=()=>{setOnline(true);setConnected(false);setNotice({kind:'info',text:'Network restored. Refresh to confirm service state.'});};
    window.addEventListener('online',on);window.addEventListener('offline',off);
    return()=>{window.removeEventListener('online',on);window.removeEventListener('offline',off);};
  },[]);
  useEffect(()=>{
    if(!token)return;
    const id=window.setInterval(()=>{if(document.visibilityState==='visible'&&navigator.onLine&&!lock.current)void run(refresh);},5000);
    return()=>clearInterval(id);
  },[token]);
  return <div className="app">
    <header className="topbar"><a className="brand" href="/" aria-label="SUNDAY home"><img src="/icon.svg" alt=""/><span>SUNDAY<span className="brand-sub">AGENT WORKSPACE</span></span></a>
      <div className="top-status"><span className="pill warning">Simulation only</span><span className={'pill '+(connected&&online?'good':'muted')}><span className="dot"/>{connected&&online?'Service ready':'Disconnected'}</span></div>
      {token&&<button className="ghost" onClick={()=>reset()}>Disconnect</button>}
    </header>
    <div className="layout">
      <aside className="sidebar" aria-label="Workspace">
        <div className="section-label">WORKSPACE</div><a className="nav active" href="#workspace">Agent preview</a><a className="nav" href="#history">Task history <span>{tasks.length}</span></a>
        <div className="side-bottom"><div className="section-label">CONNECTIONS</div><div className="connection"><span className="dot"/><div>Windows device<small>Not connected</small></div></div><div className="connection"><span className="dot"/><div>AI provider<small>Disabled</small></div></div><div className="connection"><span className="dot green"/><div>Simulation<small>Local development</small></div></div></div>
      </aside>
      <main id="workspace" className="workspace">
        <div className="intro"><div className="eyebrow">AGENT PREVIEW</div><h1>What can I help you with?</h1><p>Preview a supported command, review the plan, and run it safely in an imaginary desktop.</p></div>
        {!token&&<form className="access panel" onSubmit={connect}><h2>Connect to SUNDAY</h2><p>Enter the private developer token. It stays in this tab's memory only.</p><label htmlFor="token">Development token</label><div className="input-row"><input id="token" type="password" autoComplete="off" value={inputToken} onChange={e=>setInputToken(e.target.value)} required disabled={busy}/><button className="primary" disabled={busy||!online} type="submit">{busy?'Connecting…':'Connect'}</button></div></form>}
        <section className="panel composer" aria-label="Command preview"><div className="panel-heading"><h2>New command</h2><span className="subtle">EN · HI · Hinglish</span></div><form onSubmit={preview}>
          <label className="sr-only" htmlFor="command">Command</label><textarea id="command" placeholder="e.g. focus calculator" maxLength={160} value={command} onChange={e=>setCommand(e.target.value)} disabled={!token||paused}/>
          <div className="composer-bottom"><span className="subtle">{command.length}/160 · No live chat model</span><button className="primary" type="submit" disabled={!available||paused||!command.trim()}>Create preview <span aria-hidden="true">→</span></button></div></form>
          <div className="chips">{commands.map(c=><button key={c} disabled={!token||paused||busy} onClick={()=>setCommand(c)}>{c}</button>)}</div>
        </section>
        <div className={'notice '+notice.kind} role="status" aria-live="polite">{notice.text}</div>
        <section id="history" className="history"><div className="panel-heading"><div><h2>Task history</h2><span className="subtle">{lastCheck?'Last checked '+lastCheck:'Not connected'}</span></div><button className="ghost" disabled={!token||busy||!online} onClick={getHistory}>Refresh</button></div>
          {tasks.length===0?<div className="empty panel">No task history loaded. Connect and create a preview.</div>:<div className="task-list">{tasks.map(t=><button key={t.task_id} className={'task-row '+(selected===t.task_id?'selected':'')} onClick={()=>setSelected(t.task_id)} aria-pressed={selected===t.task_id}><div className="task-icon" aria-hidden="true">{t.plan.action==='window.list'?'▤':'◎'}</div><div className="task-label">{label(t)}<small>{t.task_id.slice(0,8)}</small></div><span className={'state '+t.state}>{status(t)}</span></button>)}</div>}
        </section>
      </main>
      <aside className="inspector" aria-label="Task details">
        <div className="panel-heading"><h2>Execution plan</h2><span className="pill warning">Simulation</span></div>
        {current?<><div className="plan-card panel"><div className="section-label">SERVER-VALIDATED ACTION</div><h3>{label(current)}</h3><code>{current.plan.action}</code><p>Target: {current.plan.target??'Imaginary desktop'}</p><span className={'state '+current.state}>{status(current)}</span>
          {current.state==='preview'&&<><p className="subtle">Server expiry: {current.expires_in_seconds}s at last check. The server enforces expiry.</p><button className="primary full" disabled={!available||paused||current.expires_in_seconds===0} onClick={()=>act(current,'simulate')}>Run simulation</button><button className="ghost full" disabled={!available} onClick={()=>act(current,'cancel')}>Cancel preview</button></>}
          {current.verified&&current.result&&<div className="receipt"><strong>Verified simulation receipt</strong><p>{current.result.apps?.join(', ')??('Focused: '+current.result.focused)}</p><small>No change to your computer.</small></div>}
        </div></>:<div className="panel empty">Select a task to inspect its exact action and server receipt.</div>}
        <div className="safety panel"><h3>Control</h3><p>{pending.length} pending preview(s). No actual Windows actions are possible.</p><button className="danger full" disabled={!available} onClick={stop}>Pause &amp; cancel pending</button>{paused&&<button className="ghost full" disabled={!available} onClick={()=>setPaused(false)}>Resume new previews</button>}<small>Pauses new actions in this tab and requests cancellation of pending server previews. Cannot undo completed or guarantee cancellation of in-flight requests.</small></div>
      </aside>
    </div><footer>Development workspace · All actions and receipts are simulated · No real device access</footer>
  </div>;
}
createRoot(document.getElementById('root')!).render(<App/>);
if('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(()=>{/* Browser may disallow installation; online console still works. */});
