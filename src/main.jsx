import Validation from './Validation'
import InPlay from './InPlay'
import {Personal,usePersonal} from './Personal'
import Multiples from './Multiples'
import Lab from './Lab'
import {MatchNews,Updates,Credits} from './Updates'
import React,{useState,useEffect} from 'react'
import { createRoot } from 'react-dom/client'
import { Activity,CalendarDays,ChartNoAxesCombined,Layers,ChevronLeft,ChevronRight,ChartColumn,ArrowUpRight,X,Trophy,Clock3,Info,Trash2,Plus,Check,ArrowRight } from 'lucide-react'
import '@fontsource-variable/manrope'
import './style.css'
import './dashboard.css'
import './direct.css'
import {Newspaper,FlaskConical,ChartSpline,Blend,CalendarRange} from 'lucide-react'
import { combinations, uncertainty } from '../combos.js'

const views=['Partidas','Combinações','Desempenho','Notícias','Múltiplas Inteligentes','Laboratório de Estratégias']
const sections=['Partidas','Simulador','Modelos','Notícias','Múltiplas','Estratégias']
const icons=[CalendarRange,Blend,ChartSpline,Newspaper,Layers,FlaskConical]
const intro=[
  'Clique em um jogo para analisar ou marque vários para combinar.',
  'Escolha os resultados que quer incluir e compare a chance de cada cenário.',
  'Compare os modelos que estimam o resultado de cada partida. Acurácia é a porcentagem de previsões que acertaram o resultado mais provável.',
  'Acompanhe o que mudou nas equipes. As notícias servem de contexto e não alteram as probabilidades.',
  'Uma múltipla só acerta quando todos os resultados escolhidos acontecem.',
  'Veja quantas combinações acertaram todos os jogos e compare os resultados de cada estratégia.'
]
const outcomes=['1','X','2']
const labels=['Mandante','Empate','Visitante']
const br=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',dateStyle:'short',timeStyle:'short'})
const day=d=>d.split('-').reverse().join('/')
const pct=p=>p.toLocaleString('pt-BR',{style:'percent',maximumFractionDigits:2})
const percentages=p=>{
  const scaled=p.map(x=>x*1000), q=scaled.map(Math.floor)
  const order=[0,1,2].sort((a,b)=>scaled[b]-q[b]-scaled[a]+q[a])
  for(let i=0,n=1000-q[0]-q[1]-q[2];i<n;i++) q[order[i]]++
  return q.map(n=>(n/10).toFixed(1).replace('.',',')+'%')
}
const round=x=>x.toFixed(3).replace('.',',')
const tag=m=>m.kind==='backtest'?'Retrospectiva':Date.parse(m.kickoff)<=Date.now()?'Registro':'Pré-jogo'
function Badge({team}){
  const name=team.replace(/\b(FC|CF|AC|AFC|SC|CD|FK|CA|RC|UD|de|SE|EC)\b/gi,'').trim()
  const initials=name.includes(' ')?name.split(/\s+/).map(s=>s[0]).slice(0,3).join(''):name.slice(0,3)
  const palette=['#1141a3','#056850','#7c3692','#b52d48','#2c405e','#a64d12','#086c94']
  const color=palette[[...name].reduce((n,s)=>n+s.charCodeAt(0),0)%palette.length]
  return <span className="badge" style={{backgroundColor:color}} aria-hidden>{initials.toUpperCase()}</span>
}
function Bar({p}){
  return <div className="bar">{p.map((n,i)=><span key={i} style={{width:n*100+'%'}}/>)}</div>
}
function Details({data,feed,m,selected,toggle,close}){
  const snapshot=feed.prices.get(m.id)
  const teams=[m.home,m.away], stats=m.stats
  const age=Date.now()-Date.parse(m.quotedAt)
  const priced=m.odds&&age>=0&&age<3600000&&Date.parse(m.kickoff)>Date.now()
  
  const rows=[
    ['Forma recente',s=><div className="form">{s.form.map((v,i)=><span key={i} className={v}>{v}</span>)}</div>],
    ['Jogos na base',s=>s.n],['Gols marcados',s=>s.gf],['Gols sofridos',s=>s.ga],
    ['Casa / fora (V-E-D)',s=>s.venue.join(' · ')],['Dias desde último registro',s=>s.rest??'—']
  ]
  return <aside className="card">
    <div className="pitch">
      <div className="flex"><strong>{m.league}</strong><button aria-label="Fechar" className="close" onClick={close}><X/></button></div>
      <div className="versus">{teams.map((t,i)=><React.Fragment key={t}>
        {i===1&&<div><b>{m.result||m.time||'×'}</b><small>{day(m.date).slice(0,5)}</small></div>}
        <div><Badge team={t}/>{t.replace(/ FC$| AFC$/,'')}</div></React.Fragment>)}</div>
    </div>
    <section>
      <div className="flex"><strong>{m.p.indexOf(Math.max(...m.p))===1?'Empate é o cenário mais provável': 'Maior chance · '+teams[m.p[0]>m.p[2]?0:1]}</strong></div>
      <Bar p={m.p}/>
      <div className="flex figures">{percentages(m.p).map((n,i)=><div key={i}><small>{labels[i]}</small>{n}</div>)}</div>
      {data.web?.profiles?.[m.home]&&m.kind==='live'&&Date.parse(m.kickoff)>Date.now()&&<p className="ground">{data.web.profiles[m.home].ground} · estádio habitual</p>}
      <details className="quoteDetails"><summary>Odds e comparação com o mercado</summary><div className="table individual"><table><thead><tr><th>1X2</th><th>Justa</th><th>Mercado</th><th>Sem margem</th><th>EV</th></tr></thead>
      <tbody>{m.p.map((p,i)=><tr key={i}><td>{outcomes[i]}</td><td>{round(1/p)}</td><td>{priced?round(m.odds[i]):'—'}</td><td>{priced?pct(m.market[i]):'—'}</td><td>{priced?pct(m.ev[i]):'—'}</td></tr>)}</tbody></table></div>
      <small>{priced?m.book+' · '+br.format(new Date(m.quotedAt)):'Sem cotação válida para este horário.'} Incerteza por entropia · {pct(uncertainty(m))}</small>
      {snapshot&&<section><strong>Bet365 · Lote pessoal</strong>
        <p>{feed.auto?'Arquivo na fonte':'Arquivo local'} · {br.format(new Date(feed.batch.modified))} · Pode ter mudado</p>
        {snapshot.odds.map((q,i)=><p key={i}>{outcomes[i]} · {round(q)} · Sem margem {pct(snapshot.market[i])} · EV {pct(snapshot.ev[i])}</p>)}</section>}
      </details>
      <button className={selected?'outline':'primary'} onClick={()=>toggle(m)}>{selected?<Check/>:<Plus/>}{selected?'Remover da combinação':'Adicionar à combinação'}</button>
      {uncertainty(m)>=.95&&<p title="Entropia normalizada a partir de 0,95"><Info/> Alta incerteza entre os resultados</p>}
    </section>
    <details className="drill"><summary>Forma, gols e confrontos</summary><section>
      {rows.map(([label,fn])=><div className="flex compare" key={label}><b>{fn(stats[0])}</b><small>{label}</small><b>{fn(stats[1])}</b></div>)}
      <p>Forma da mais antiga à recente. V = vitória, E = empate, D = derrota. Jogos na liga até {day(m.trainedThrough)}. Intervalo calculado a partir do último jogo conhecido no corte.</p>
      {m.windows&&<><strong>Últimos jogos · pontos e gols pró/contra</strong>
      {[5,10,20].map((n,i)=><div className="flex compare" key={n}>{[0,1].map(j=>{const w=m.windows[j][i];return <React.Fragment key={j}>{j===1&&<small>Até {n}</small>}<b>{w.n?w.points+' de '+w.n*3+' · '+w.gf+'/'+w.ga:'—'}</b></React.Fragment>})}</div>)}
      <p>Classificação calculada por pontos, saldo e gols, sem critérios oficiais adicionais. {m.standings.map((x,i)=>x?teams[i]+' '+x.rank+'º ('+x.points+' pts)':'').filter(Boolean).join(' · ')}</p></>}
      {m.weather&&<p>{m.weather.city} · Cidade do mandante, referência aproximada. {m.weather.temp} °C · Chuva {m.weather.rain}% · Vento {m.weather.wind} km/h. Previsão <a href="https://open-meteo.com/">Open-Meteo</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>}
      <strong>Confrontos diretos</strong>
      {m.h2h.length?m.h2h.map((s,i)=><p key={i}>{s}</p>):<p>Sem encontros na amostra.</p>}
    </section></details>
    <details className="drill"><summary>Elencos e notícias</summary><MatchNews m={m} data={data}/></details>
    <details className="drill"><summary>Como calculamos</summary><section>
      <strong>{tag(m)} · {data.model}</strong>
      <p>{m.recorded?'Registrada em '+br.format(new Date(m.recorded)):'Simulação histórica com treino anterior ao mês avaliado.'} Apenas os 90 minutos e acréscimos. O modelo de Poisson estima gols de cada equipe e combina os placares. Notícias são apenas informativas.</p>
    </section></details>
  </aside>
}
function Scenarios({matches,toggle,back}){
  const [allowed,set]=useState({}),[size,resize]=useState(matches.length)
  const k=Math.min(size,matches.length)
  if(!matches.length)return <section className="card empty">Selecione as partidas que deseja simular.<button className="primary" onClick={back}>Ver partidas <ArrowRight/></button></section>
  const input=matches.map(m=>({...m,allowed:allowed[m.id]||[0,1,2]}))
  const {scenarios,total,method}=combinations(input,k,20)
  return <div className="grid scenarios">
    <div className="card">
      <section><div className="flex"><strong>Resultados permitidos</strong><button className="outline" onClick={back}><Plus/> Partidas</button></div>
        <p>Cada botão ativo permite aquele resultado. Desmarque os que deseja excluir.</p>
        {matches.some(m=>m.kind==='backtest')&&<p><Info/> Inclui simulações retrospectivas.</p>}
        {input.map(m=><div key={m.id} className="pick">
          <div className="flex"><strong>{m.home} × {m.away}</strong><button aria-label="Remover partida" onClick={()=>toggle(m)}><Trash2/></button></div>
          <small>{day(m.date)} · {tag(m)} {uncertainty(m)>=.95?' · Alta incerteza':''}</small>
          <div className="flex">{outcomes.map((v,i)=>{
            const on=m.allowed.includes(i)
            return <button key={i} aria-pressed={on} disabled={on&&m.allowed.length===1} onClick={()=>set({...allowed,[m.id]:on?m.allowed.filter(x=>x!==i):[...m.allowed,i]})}>{labels[i]} · {percentages(m.p)[i]}</button>
          })}</div>
        </div>)}
      </section>
    </div>
    <div className="card"><section><div className="flex"><strong>Jogos por cenário</strong><select aria-label="Jogos por cenário" value={k} onChange={e=>resize(+e.target.value)}>{input.map((m,i)=><option key={i}>{i+1}</option>)}</select></div>
      <p>{method==='exact'?'Enumeração exata':'Busca em feixe'} · {scenarios.length} de {total.toLocaleString('pt-BR')} cenários. Hipótese de independência entre jogos. Risco indica ao menos um erro.</p>
      {scenarios.map((s,i)=><div key={i} className="pick"><div className="flex"><strong>#{i+1} · {s.p<.0001?'< 0,01%':pct(s.p)}</strong><small>Risco {s.risk>.9999?'> 99,99%':pct(s.risk)}</small></div>
        {s.picks.map(({match:m,outcome:o})=><div key={m.id}>{m.home} × {m.away} · <b>{o===1?'Empate':(o===0?m.home:m.away)+' vence'}</b></div>)}</div>)}
    </section></div>
  </div>
}
const uniq=a=>[...new Set(a)]
function Performance({data}){
  const [kind,set]=useState('backtest'),[league,L]=useState(''),[model,M]=useState(data.model)
  const rows=data.metrics.filter(r=>r.kind===kind), leagues=uniq(rows.map(r=>r.league))
  const list=rows.filter(r=>r.league===(leagues.includes(league)?league:leagues[0]))
  const row=list.find(r=>r.model===model)||list[0]
  return <>
    <div className="tools"><select aria-label="Amostra" value={kind} onChange={e=>set(e.target.value)}><option value="backtest">Simulação histórica</option><option value="live">Previsões registradas</option></select>
    {row&&<select aria-label="Campeonato" value={row.league} onChange={e=>{L(e.target.value);O(false);A(null)}}>{leagues.map(x=><option key={x}>{x}</option>)}</select>}</div>
    {row?<div className="grid"><section className="card"><strong>Comparação de modelos · v1.0</strong>
      <p>{row.n} jogos · {kind==='live'?'Previsões anteriores ao início.':'Treino expansivo com jogos anteriores ao mês do teste.'} Brier e Log Loss medem o erro das probabilidades. Quanto menores, melhor. Selecione o modelo para ver a calibração.</p>
      <div className="table"><table><thead><tr><th>Modelo</th><th>Acurácia</th><th>Brier</th><th>Log Loss</th></tr></thead>
      <tbody>{list.map(r=><tr key={r.model} className={row===r?'active':''}><td><button onClick={()=>M(r.model)}>{r.model}</button></td><td>{pct(r.accuracy)}</td><td>{round(r.brier)}</td><td>{round(r.loss)}</td></tr>)}</tbody></table></div></section>
      <section className="card"><strong>Calibração · {row.model}</strong>
      <svg className="chart" viewBox="-40 -10 260 240">{[0,50,100].map(n=><g key={n}><path stroke="#e2e7f0" d={`M0 ${200-2*n} h200 M${2*n} 0 v200`}/><text x="-8" textAnchor="end" y={204-2*n}>{n}%</text><text x={2*n} y="220" textAnchor="middle">{n}%</text></g>)}
        <path stroke="#93a4ba" strokeDasharray="5 5" d="M0 200L200 0"/>
        {row.bins.filter(x=>x.n).map((b,i)=><circle key={i} cx={200*b.p} cy={200-200*b.y} r="4" fill="#285be9"><title>{pct(b.p)} → {pct(b.y)} · n={b.n}</title></circle>)}</svg>
        <p>Previsão no eixo horizontal e frequência observada no vertical. A diagonal indica calibração ideal.</p></section></div>:<section className="card">Ainda sem resultados verificados para esta amostra.</section>}
    {kind==='live'&&data.matches.filter(m=>m.recorded).map(m=><section className="card" key={m.id}>{m.home} × {m.away} · {day(m.date)} · {m.time}<p>Registro {br.format(new Date(m.recorded))} · 1X2 {percentages(m.p).join(' / ')} · Placar {m.result||'pendente'}</p></section>)}
  </>
}
const flags={'Brasileirão Série A':'🇧🇷','Brasileirão Série B':'🇧🇷','Premier League':'🏴󠁧󠁢󠁥󠁮󠁧󠁿','La Liga':'🇪🇸','Serie A':'🇮🇹',Bundesliga:'🇩🇪'}
function App({data}){
  const [now,tick]=useState(Date.now())
  useEffect(()=>{const id=setInterval(()=>tick(Date.now()),60000);return ()=>clearInterval(id)},[])
  const feed=usePersonal(data.matches,now)
  const today=new Date(now-10800000).toISOString().slice(0,10)
  const stale=data.stale||now-Date.parse(data.updated)>21600000
  const extra=(data.agenda||[]).filter(a=>!data.matches.some(m=>m.id===a.id))
  const all=[...data.matches,...extra]
  const dates=uniq(all.map(m=>m.date)).sort()
  const [date,D]=useState(dates.includes(today)?today:dates.find(d=>d>today)||dates.at(-1)||today)
  const [league,L]=useState(''),[view,V]=useState(0),[active,A]=useState(null),[open,O]=useState(false),[selected,S]=useState([])
  const changeDate=d=>{D(d);O(false);A(null)}
  const list=data.matches.filter(m=>m.date===date&&(!league||m.league===league)).sort((a,b)=>a.time.localeCompare(b.time))
  const without=extra.filter(m=>m.date===date&&(!league||m.league===league))
  const focus=list.find(m=>m.id===active)||list[0]
  const toggle=m=>S(selected.includes(m)?selected.filter(x=>x!==m):[...selected,m])
  const available=league?uniq(all.filter(m=>m.league===league).map(m=>m.date)).sort():dates
  const prev=available.filter(d=>d<date).at(-1),next=available.find(d=>d>date)
  const total=list.length+without.length
  const upcoming=!dates.includes(today)&&date===dates.find(d=>d>today)
  const title=date===today?'Jogos de hoje':upcoming?'Próximos jogos':date<today?'Jogos anteriores':'Jogos do dia'
  useEffect(()=>{const handle=e=>{if(e.key==='Escape')O(false)};window.addEventListener('keydown',handle);return ()=>window.removeEventListener('keydown',handle)},[])
  return <>
    <header><div className="wrap"><div className="logo"><ChartNoAxesCombined/>MatchPredict <em>AI</em></div>
      <nav aria-label="Seções">{[0,4,1,3,2,5].map(i=>{
        const Icon=icons[i]
        return <button key={i} aria-pressed={i===view} onClick={()=>{O(false);V(i)}}><Icon/>{sections[i]}{i===1&&selected.length?' ('+selected.length+')':''}</button>
      })}</nav>
      <small className="status"><i className={stale?'late':''}/>{stale?'Desatualizado':'Atualizado'} · {br.format(new Date(data.updated))}</small></div></header>
    <main className="wrap"><div className="flex title"><div><h1>{view?views[view]:title}</h1><p>{!view&&upcoming?'Sem partidas hoje nas ligas acompanhadas. Exibindo '+day(date)+'.':intro[view]}</p></div>
      {!view&&selected.length>0&&<button className="primary" onClick={()=>V(1)}><Layers/>Simular ({selected.length})</button>}</div>

      {stale&&<p className="warning">Dados incompletos ou desatualizados. Última coleta em {br.format(new Date(data.updated))}. Projeções com histórico incompleto ficam fora das métricas ao vivo. Horários sujeitos a alteração.</p>}
      {!view?<>{data.inplay?.states?.length>0&&<InPlay data={data}/>}<div className="tools directTools">
        <div className="calendar"><button aria-label="Data anterior com jogos" disabled={!prev} onClick={()=>changeDate(prev)}><ChevronLeft/></button><label className="day">{day(date)}<CalendarDays/><input aria-label="Data" type="date" value={date} onChange={e=>changeDate(e.target.value||today)}/></label><button aria-label="Próxima data com jogos" disabled={!next} onClick={()=>changeDate(next)}><ChevronRight/></button></div>
        <button className="outline" onClick={()=>{D(today);L('');O(false)}}>Hoje</button>
        <select aria-label="Campeonato" value={league} onChange={e=>{L(e.target.value);O(false);A(null)}}><option value="">Todos os campeonatos</option>{uniq(all.map(m=>m.league)).sort().map(x=><option key={x}>{x}</option>)}</select>
        <small><Clock3/>{total} {total===1?'jogo':'jogos'} · Brasília</small>
      </div>
      <div className={'grid '+(open?'open':'')}>
        <div className="games">
          {without.map(m=><section key={m.id} className="card"><small>{m.league} · {m.time||'A definir'}</small><p>{m.home} {m.result||'×'} {m.away}</p><small>Sem previsão pré-jogo registrada.</small><MatchNews m={m} data={data}/></section>)}
          {!focus&&!without.length&&<section className="card empty">Nenhuma partida disponível nesta data e filtro. Use as setas para navegar entre dias com jogos.{prev&&<button className="outline" onClick={()=>changeDate(prev)}>Última data · {day(prev)}</button>}{next&&<button className="primary" onClick={()=>changeDate(next)}>Próxima data · {day(next)}</button>}</section>}
          {uniq(list.map(m=>m.league)).map(x=><div key={x} className="card league">
            <div className="line group"><strong>{flags[x]||<Trophy/>} {x} </strong><div className="odds">{labels.map((l,i)=><span key={l}>{l}</span>)}</div></div>
            {list.filter(m=>m.league===x).map(m=><div key={m.id} className={'line '+(m===focus?'active':'')}>
              <input type="checkbox" aria-label={'Combinar '+m.home+' e '+m.away} checked={selected.includes(m)} onChange={()=>toggle(m)}/>
              <button className="fixture" onClick={()=>{A(m.id);O(true)}}>
                <span className="time">{m.time}<small>{m.result||tag(m)}</small></span>
                <span className="teams">{[m.home,m.away].map(t=><span key={t}><Badge team={t}/>{t}</span>)}</span>
                <span className="chanceRow"><span className="odds">{percentages(m.p).map((n,i)=><span className={m.p[i]===Math.max(...m.p)?'leading':''} key={i}><small>{labels[i]}</small>{n}</span>)}</span></span>
                <ChevronRight/>
              </button>
            </div>)}
          </div>)}
        </div>
        {focus&&<Details feed={feed} data={data} m={focus} selected={selected.includes(focus)} toggle={toggle} close={()=>O(false)}/>}
      </div><div className="extraTools">{!data.inplay?.states?.length&&<InPlay data={data}/>}<Personal feed={feed}/></div></>:view===1?<Scenarios matches={selected} toggle={toggle} back={()=>V(0)}/>:view===2?<><Validation data={data}/><h2>Modelos individuais · histórico completo</h2><Performance data={data}/></>:view===4?<Multiples feed={feed} data={data}/>:view===5?<Lab data={data}/>:<Updates data={data}/>}
      <footer><Credits data={data}/> Coleta · {br.format(new Date(data.updated))} · Análise estatística 1X2. Placares históricos exibidos junto a simulações retrospectivas.</footer>
    </main>
  </>
}
const root=createRoot(document.getElementById('root'))
root.render(<p>Carregando partidas…</p>)
fetch('./data.json',{cache:'no-cache'}).then(r=>r.json()).then(data=>root.render(<App data={data}/>)).catch(()=>root.render(<p>Falha ao carregar os dados. <a href="./">Tentar novamente</a></p>))
