import React,{useEffect,useMemo,useState} from 'react';
import {Activity,BrainCircuit,FileText,GitCompareArrows,ShieldCheck,Upload,Download,Search,MessageSquare,RefreshCw,AlertTriangle,CheckCircle2,Clock3,ChevronRight,PanelLeftClose} from 'lucide-react';

const API=(import.meta.env.VITE_API_URL||'http://127.0.0.1:8000').replace(/\/$/,'');
const money=n=>Number(n||0).toFixed(0);
function Badge({children,kind='neutral'}){return <span className={'badge '+kind}>{children}</span>}
function App(){
 const [health,setHealth]=useState('checking'),[dashboard,setDashboard]=useState(null),[history,setHistory]=useState([]);
 const [oldFile,setOldFile]=useState(null),[newFile,setNewFile]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const [comparison,setComparison]=useState(null),[filter,setFilter]=useState('all'),[selected,setSelected]=useState(null),[question,setQuestion]=useState(''),[answer,setAnswer]=useState(null),[asking,setAsking]=useState(false);
 async function refresh(){try{let [h,d,l]=await Promise.all([fetch(API+'/api/health'),fetch(API+'/api/dashboard'),fetch(API+'/api/comparisons')]);if(!h.ok)throw Error();setHealth('online');setDashboard(await d.json());setHistory(await l.json())}catch{setHealth('offline')}}
 useEffect(()=>{refresh()},[]);
 async function analyze(e){e.preventDefault();setError('');if(!oldFile||!newFile){setError('Select both old and new policy files.');return}setBusy(true);setComparison(null);setSelected(null);setAnswer(null);
 try{let fd=new FormData();fd.append('old_file',oldFile);fd.append('new_file',newFile);let r=await fetch(API+'/api/comparisons',{method:'POST',body:fd});let data=await r.json();if(!r.ok)throw Error(data.detail||'Analysis failed');setComparison(data);setFilter('all');await refresh()}catch(err){setError(err.message)}finally{setBusy(false)}}
 async function openHistory(id){try{let r=await fetch(API+'/api/comparisons/'+id);let d=await r.json();setComparison(d);setSelected(null);setAnswer(null)}catch{setError('Could not load comparison')}}
 async function ask(e){e.preventDefault();if(!question.trim()||!comparison)return;setAsking(true);try{let r=await fetch(`${API}/api/comparisons/${comparison.id}/ask`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});setAnswer(await r.json())}catch{setError('Question answering failed')}finally{setAsking(false)}}
 const findings=comparison?.findings||[];
 const visible=useMemo(()=>findings.filter(f=>filter==='all'?f.type!=='unchanged':f.type===filter),[findings,filter]);
 const stats=comparison?.counts||{};
 function download(){window.open(`${API}/api/comparisons/${comparison.id}/report`,'_blank')}
 return <div className="app">
  <aside className="sidebar"><div className="brand"><div className="brand-icon"><BrainCircuit/></div><div><b>PolicyPulse AI</b><small>Policy intelligence</small></div></div>
   <div className="nav-label">WORKSPACE</div><a className="nav active"><Activity size={17}/> Overview</a><a className="nav"><GitCompareArrows size={17}/> Compare policies</a><a className="nav"><ShieldCheck size={17}/> Risk intelligence</a><a className="nav"><MessageSquare size={17}/> Policy assistant</a>
   <div className="side-bottom"><span className={'dot '+health}></span><span>{health==='online'?'Backend connected':'Backend unavailable'}</span><button onClick={refresh} title="Refresh"><RefreshCw size={14}/></button></div>
  </aside>
  <main className="main">
   <header className="topbar"><div><span className="eyebrow">DOCUMENT INTELLIGENCE PLATFORM</span><h1>Policy analysis workspace</h1></div><div className="top-right"><Badge kind={health==='online'?'success':'warning'}>{health==='online'?'LOCAL SYSTEM ONLINE':'CHECK BACKEND'}</Badge><div className="avatar">JK</div></div></header>
   <section className="hero"><div><div className="hero-tag"><span className="pulse"></span> INTELLIGENT POLICY CHANGE DETECTION</div><h2>Understand every policy change.<br/><em>Know its impact.</em></h2><p>Compare policy versions, detect semantic changes, identify affected stakeholders and generate evidence-linked insights — all on your local machine.</p></div><div className="hero-art"><div className="doc doc-a"><FileText/><i/><i/><i/></div><div className="orb"><BrainCircuit/></div><div className="doc doc-b"><FileText/><i/><i/><i/></div></div></section>
   <section className="metrics">
    <Metric icon={<FileText/>} label="Comparisons saved" value={dashboard?.comparisons??'—'} color="blue"/>
    <Metric icon={<GitCompareArrows/>} label="Changes detected" value={dashboard?.total_changes??'—'} color="purple"/>
    <Metric icon={<AlertTriangle/>} label="High-risk findings" value={dashboard?.high_risk??'—'} color="red"/>
    <Metric icon={<Activity/>} label="System status" value={health==='online'?'Online':'Offline'} color="green"/>
   </section>
   <section className="grid-main">
    <div className="panel upload-panel"><div className="panel-head"><div><span className="eyebrow">START ANALYSIS</span><h3>Compare policy versions</h3><p>Upload the previous and revised documents.</p></div><div className="icon-box"><GitCompareArrows/></div></div>
     <form onSubmit={analyze}><div className="file-grid"><FilePicker label="OLD POLICY" file={oldFile} setFile={setOldFile} hint="Previous version"/><FilePicker label="NEW POLICY" file={newFile} setFile={setNewFile} hint="Revised version"/></div>
      {error&&<div className="error">{error}</div>}<button className="primary" disabled={busy||health!=='online'}>{busy?<><RefreshCw className="spin" size={17}/> Analyzing clauses…</>:<><GitCompareArrows size={17}/> Analyze policy changes</>}</button>
      <div className="privacy"><ShieldCheck size={15}/> Documents are processed locally by your backend.</div>
     </form>
    </div>
    <div className="panel process-panel"><div className="eyebrow">ANALYSIS PIPELINE</div><h3>From documents to decisions</h3><div className="pipeline">{[['01','PDF extraction','Page-aware text'],['02','Clause alignment','Semantic matching'],['03','Change detection','Added · Deleted · Modified'],['04','Impact intelligence','Risk · Stakeholders'],['05','Evidence & reports','Citations · PDF export']].map(x=><div className="pipe-row" key={x[0]}><span>{x[0]}</span><div><b>{x[1]}</b><small>{x[2]}</small></div><ChevronRight size={16}/></div>)}</div></div>
   </section>
   {comparison&&<section className="panel results"><div className="results-head"><div><span className="eyebrow">COMPLETED ANALYSIS · #{comparison.id}</span><h3>{comparison.title}</h3><p>{comparison.old_filename} <span className="muted">vs</span> {comparison.new_filename}</p></div><button className="secondary" onClick={download}><Download size={16}/> Export PDF report</button></div>
    <div className="count-grid">{['added','deleted','modified','moved','unchanged'].map(k=><button className={'count '+k+(filter===k?' chosen':'')} onClick={()=>setFilter(filter===k?'all':k)}><b>{stats[k]||0}</b><span>{k}</span></button>)}</div>
    <div className="comparison-layout"><div className="finding-list"><div className="list-head"><h4>Detected clause changes</h4><span>{visible.length} results</span></div><div className="filter-row"><button className={filter==='all'?'selected':''} onClick={()=>setFilter('all')}>All changes</button>{['modified','added','deleted','moved'].map(k=><button className={filter===k?'selected':''} onClick={()=>setFilter(k)}>{k}</button>)}</div>
     {visible.map(f=><button className={'finding '+(selected?.id===f.id?'active':'')} onClick={()=>setSelected(f)} key={f.id}><div className="finding-top"><Badge kind={f.type}>{f.type}</Badge><Badge kind={f.risk_level.toLowerCase()}>{f.risk_level} risk</Badge></div><b>{f.old_clause_id||f.new_clause_id||'Unnumbered clause'}</b><p>{(f.new_text||f.old_text).slice(0,135)}{(f.new_text||f.old_text).length>135?'…':''}</p><small>Similarity {(f.similarity*100).toFixed(0)}% · {f.old_text?'Old p.'+f.old_page:'New p.'+f.new_page}</small></button>)}
     {!visible.length&&<div className="empty">No findings in this filter.</div>}
    </div>
    <div className="detail-panel">{selected?<><div className="detail-head"><div><span className="eyebrow">CLAUSE EVIDENCE</span><h4>Change details</h4></div><Badge kind={selected.risk_level.toLowerCase()}>{selected.risk_level} · {selected.risk_score}/100</Badge></div>
      <div className="evidence-grid"><Evidence title="OLD POLICY" page={selected.old_page} text={selected.old_text} other={selected.new_text} side="old"/><Evidence title="NEW POLICY" page={selected.new_page} text={selected.new_text} other={selected.old_text} side="new"/></div>
      <div className="analysis-box"><b>Impact analysis</b><p>{selected.impact}</p><b>Affected stakeholders</b><div className="chips">{selected.affected_groups.map(g=><span>{g}</span>)}</div><b>Why this risk score?</b><ul>{selected.reasons.map(r=><li>{r}</li>)}</ul><b>Recommended action</b><p>{selected.recommendation}</p></div>
     </>:<div className="empty detail-empty"><GitCompareArrows size={30}/><b>Select a finding</b><span>Inspect original and revised clauses side by side, including page evidence and risk rationale.</span></div>}</div></div>
    <div className="qa-box"><div><div className="eyebrow">EVIDENCE-BASED POLICY ASSISTANT</div><h4>Ask your policy documents</h4><p>Answers are retrieved from the analyzed clauses, with source references.</p></div><form onSubmit={ask}><input value={question} onChange={e=>setQuestion(e.target.value)} placeholder="e.g. What changed in the reimbursement deadline?"/><button className="primary" disabled={asking}>{asking?'Searching…':'Ask'}</button></form>{answer&&<div className="answer"><b>Retrieved answer</b><p>{answer.answer}</p><div className="sources">{(answer.sources||[]).map(s=><div><Badge>{s.version} policy</Badge> {s.clause_id||'Clause'} · Page {s.page} · {s.text}</div>)}</div><small>{answer.notice}</small></div>}</div>
   </section>}
   <section className="panel history"><div className="panel-head"><div><span className="eyebrow">YOUR WORKSPACE</span><h3>Recent comparisons</h3></div><button className="secondary" onClick={refresh}><RefreshCw size={15}/> Refresh</button></div>{history.length?<div className="history-list">{history.map(h=><button onClick={()=>openHistory(h.id)}><div className="history-icon"><FileText/></div><div><b>{h.title}</b><small>{new Date(h.created_at).toLocaleString()}</small></div><span>{h.counts.modified+h.counts.added+h.counts.deleted} changes</span><ChevronRight/></button>)}</div>:<div className="empty">Your saved comparisons will appear here.</div>}</section>
   <footer>PolicyPulse AI · IGNITE 2026 · Decision-support prototype — not legal advice.</footer>
  </main>
 </div>
}
function Metric({icon,label,value,color}){return <div className="metric"><div className={'metric-icon '+color}>{icon}</div><div><small>{label}</small><b>{value}</b></div></div>}
function FilePicker({label,file,setFile,hint}){return <label className="file-picker"><span>{label}</span><div className="drop"><Upload/><b>{file?file.name:'Choose a PDF or TXT file'}</b><small>{file?'Ready to analyze':hint+' · Maximum 25 MB'}</small><input type="file" accept=".pdf,.txt,application/pdf,text/plain" onChange={e=>setFile(e.target.files?.[0]||null)}/></div></label>}
function Evidence({title,page,text,other,side}){if(!text)return <div className="evidence"><b>{title}</b><small>Clause not present</small><div className="evidence-text empty-text">No corresponding provision.</div></div>;let tokens=text.split(/(\s+)/);let old=other||'';return <div className="evidence"><b>{title}</b><small>Page {page}</small><div className="evidence-text">{tokens.map((t,i)=>{let changed=!old.toLowerCase().includes(t.toLowerCase())&&t.trim().length>1;return <span key={i} className={changed?(side==='old'?'removed':'added-text'):''}>{t}</span>})}</div></div>}
export default App;
