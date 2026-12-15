import {PersonalResults} from './Personal'
import Compare from './Compare'
import React,{useEffect,useRef,useState} from 'react'
import {CalendarDays,ChartNoAxesCombined,Clock3,Layers,Trash2,SlidersHorizontal,RotateCcw,ChevronLeft,ChevronRight} from 'lucide-react'
import {uncertainty} from '../combos.js'
import './multiples.css'

const strategies={A:'Maior probabilidade',B:'Valor esperado',C:'Equilíbrio risco e retorno',D:'Apenas favoritos',E:'Com empates',F:'Subestimados pelo mercado',G:'Diversificação',H:'Histórico amplo',I:'Adaptativa'}
const outcomes=['1','X','2']
const fmt=(n,d=2)=>Number.isFinite(n)?n.toLocaleString('pt-BR',{maximumFractionDigits:d,notation:Math.abs(n)>1e6?'scientific':'standard'}):'—'
const pct=n=>!Number.isFinite(n)?'—':n>0&&n<.0001?'< 0,01%':n<1&&n>.9999?'> 99,99%':fmt(n*100)+'%'
const day=s=>s.split('-').reverse().join('/')
const timestamp=z=>new Date(z).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo',dateStyle:'short',timeStyle:'short'})
const best=m=>m.p.indexOf(Math.max(...m.p))
const mask=(match,outcome)=>[match.home,'Empate',match.away][outcome]
const title=m=>m.home+' × '+m.away
const unique=a=>[...new Set(a)]
const newPick=m=>({id:m.id,outcome:best(m)})
const products=values=>values.reduce((acc,n)=>acc*n,1)
const getOdd=(m,i)=>Number.isFinite(m.odds?.[i])&&m.odds[i]>1?m.odds[i]:null
const lower=(m,i)=>Math.min(m.p[i],...Object.entries(m.models||{}).filter(([name])=>name!=="Frequência").map(([,ps])=>ps[i]))
const isLocked=(m,now)=>Date.parse(m.kickoff)<=now||!!m.result
const Meter=({n})=><span className="mp-meter" aria-hidden><i style={{width:n*100+'%'}}/></span>

function metrics(legs,byId){
  const each=fn=>legs.map(l=>fn(byId[l.id],l.outcome))
  const p=products(each((m,i)=>m.p[i]))
  const odds=each(getOdd)
  const odd=odds.every(Boolean)&&unique(each(m=>m.book)).length===1?products(odds):null
  return {p,odd,ev:odd?p*odd-1:null,stress:products(each(lower)),h:each(uncertainty).reduce((x,y)=>x+y,0)/legs.length}
}
function Summary({row,byId:original,fixtures,now}){
  const [manual,M]=useState(false),[entries,E]=useState({})
  const byId=manual?Object.fromEntries(fixtures.map(m=>{
    const values=outcomes.map((o,i)=>entries[m.id]?.[i])
    const odds=values.map(v=>Number(v?.value.replace(',','.')))
    const valid=odds.every((q,i)=>q>1&&q<=1e6&&now-values[i].at<3600000)
    const margin=valid?odds.reduce((x,v)=>x+1/v,0):null
    return [m.id,{...m,book:'Manual',quotedAt:null,movement:null,odds:valid?odds:null,market:valid?odds.map(q=>1/q/margin):null}]
  })):original
  const [draft,set]=useState(null)
  const legs=draft||row.legs
  const {p,odd,ev,stress,h}=metrics(legs,byId)
  const starts=Math.min(...legs.map(l=>Date.parse(byId[l.id].kickoff)))
  const minutes=Math.ceil((starts-now)/60000)
  const countdown=minutes>=1440?Math.floor(minutes/1440)+' d '+Math.floor(minutes%1440/60)+' h':minutes>=60?Math.floor(minutes/60)+' h '+minutes%60+' min':minutes+' min'
  const locked=legs.some(l=>isLocked(byId[l.id],now))
  const conflict=(m,x)=>[m.home,m.away].some(t=>t===x.home||t===x.away)
  const unused=fixtures.filter(m=>!legs.some(l=>conflict(m,byId[l.id]))&&!isLocked(m,now))
  const weakness=Math.min(...legs.map(l=>byId[l.id].p[l.outcome]))
  const replace=(i,leg)=>set(legs.map((l,k)=>k===i?leg:l))
  return <>
    <section className="mp-hero">
      <div className="flex"><h2>{manual?'Cotações manuais':draft?'Simulação editada':'Detalhe da múltipla'}</h2>
        {draft&&<button onClick={()=>set(null)}><RotateCcw/>Restaurar</button>}</div>
      <p>{locked?'Início já ocorrido · registro bloqueado':countdown+' até o primeiro jogo'} · {legs.length} partidas</p>
      <div className="flex mp-note" aria-live="polite"><div><small>Chance conjunta</small><strong>{pct(p)}</strong></div><div><small>Ao menos um erro</small><b>{pct(1-p)}</b></div></div>
      <Meter n={p}/>
      <div className="mp-nums">{[['Odd justa',fmt(1/p)],['Acumulada',fmt(odd)],['EV estimado',pct(ev)]].map(([k,n])=><div key={k}><small>{k}</small><b>{n}</b></div>)}</div>
      <p>{odd==null?'Sem cotações comparáveis para todos os resultados.':ev>0?'EV estimado positivo, sujeito ao erro do modelo.':'EV não positivo nas cotações informadas.'}</p>
    </section>
    <section>
      <h3>Seleções e alternativas</h3>
      <small>1 mandante · X empate · 2 visitante</small>
      {!locked&&<details className="mp-note">
        <summary>Inserir odds manualmente</summary>
        <label><input type="checkbox" checked={manual} onChange={e=>M(e.target.checked)}/> Usar apenas minhas cotações</label>
        <p>Insira os três preços decimais atuais da mesma casa para cada partida. Válidos por 60 min. Dados locais, sem verificação, fora do histórico e do ranking.</p>
      </details>}
      {legs.map(({id,outcome:i},k)=>{
        const m=byId[id],q=m.p[i],price=getOdd(m,i),without=metrics(legs.filter(x=>x.id!==id),byId)
        return <div key={id} className="mp-leg">
          <small>{m.league} · {m.time} {m.stale?'· Dados incompletos':''}</small>
          <div className="flex">
            <select aria-label={'Substituir partida '+(k+1)} value={id} disabled={locked||!unused.length} onChange={e=>replace(k,newPick(byId[e.target.value]))}>
              {[m,...unused].map(x=><option key={x.id} value={x.id}>{title(x)}</option>)}
            </select>
            <button aria-label={'Remover '+title(m)} disabled={locked||legs.length<=2} onClick={()=>set(legs.filter(l=>l.id!==id))}><Trash2/></button>
          </div>
          <div className="mp-outcomes">
            {m.p.map((v,j)=><button key={j} aria-label={title(m)+' • '+mask(m,j)+' '+pct(v)} disabled={locked} aria-pressed={i===j} onClick={()=>replace(k,{id,outcome:j})}>{outcomes[j]} · {pct(v)}</button>)}
          </div>
          <small className={q===weakness?'mp-risk':''}>{q===weakness?'Maior risco · ':''}{mask(m,i)} · {best(m)===i?'maior chance no jogo':'alternativa ao favorito'}</small>
          {manual&&<div className="mp-inputs">{outcomes.map((v,j)=><label key={j}>Odd {v}
            <input disabled={locked} inputMode="decimal" aria-label={title(m)+' odd '+v} value={entries[id]?.[j]?.value||''} onChange={e=>E({...entries,[id]:{...entries[id],[j]:{value:e.target.value,at:Date.now()}}})}/>
          </label>)}</div>}
          <details><summary>Impacto e cotações</summary>
            <p>Retirando este jogo, a chance passa para {pct(without.p)} e o EV para {pct(without.ev)}. Incerteza do jogo por entropia normalizada de {pct(uncertainty(m))}.</p>
            <p>Odd justa {fmt(1/q)} · {manual?'Manual':'Mercado'} {fmt(price)} · Probabilidade sem margem {pct(m.market?.[i])} · EV {pct(price?q*price-1:null)}</p>
            {price&&<small>{m.book} {m.quotedAt&&timestamp(m.quotedAt)} {Number.isFinite(m.movement?.[i])&&' · Variação '+fmt(m.movement[i])}</small>}
          </details>
        </div>
      })}
      {!locked&&unused.length>0&&legs.length<20&&<select className="mp-add" value="" aria-label="Adicionar partida" onChange={e=>set([...legs,newPick(byId[e.target.value])])}>
        <option value="" disabled>＋ Adicionar partida</option>
        {unused.map(m=><option value={m.id} key={m.id}>{m.time} · {title(m)}</option>)}
      </select>}
    </section>
    <section>
      <h3>Sensibilidade e incerteza</h3>
      <p className="mp-note">Incerteza média de {pct(h)} pela entropia dos jogos. Com a menor estimativa por seleção entre modelos, exceto a frequência histórica, a chance passa a {pct(stress)}.</p>
      {draft?<small>As edições usam probabilidades exatas sob independência. A simulação original vale só para a versão publicada.</small>:<>
        {row.interval&&<p className="mp-note">Monte Carlo · {pct(row.mc)} de acertos. Intervalo de 95% da simulação de {pct(row.interval[0])} a {pct(row.interval[1])}. Mede apenas a variação dos sorteios.</p>}
        <p className="mp-note">Correlação com a líder por chance · {fmt(row.correlation)}. A seleção mais repetida aparece em {pct(row.concentration)} das múltiplas exibidas na análise.</p>
        <small className="mp-note">{row.strategies.map(s=>strategies[s]).join(' · ')}</small>
      </>}
    </section>
  </>
}

function Round({r,data,now,feed}){
  const [f,F]=useState({}),[open,O]=useState(false),[page,P]=useState(0),[picked,S]=useState(null)
  const panel=useRef(null)
  const byId=Object.fromEntries(data.matches.map(m=>{
    const age=now-Date.parse(m.quotedAt)
    return [m.id,m.odds&&!(age>=0&&age<3600000&&!isLocked(m,now))?{...m,odds:null,market:null,expiredQuote:true}:m]
  }))
  const fixtures=(r.ids||unique(r.ranking.flatMap(row=>row.legs.map(l=>l.id)))).map(id=>byId[id]).filter(Boolean)
  const filter=(change)=>{F({...f,...change});P(0);S(null)}
  const leagueMatches=leg=>{
    const m=byId[leg.id]
    return m&&(!f.from||m.time>=f.from)&&(!f.to||m.time<=f.to)
  }
  const list=r.ranking.map(row=>row.odd&&row.legs.some(l=>!byId[l.id]?.odds)?{...row,odd:null,ev:null,strategies:row.strategies.filter(s=>!['B','C','F'].includes(s))}:row).filter(row=>
    (!f.strategy||row.strategies.includes(f.strategy))&&(!f.size||row.legs.length===+f.size)&&
    (!f.min||row.p*100>=+f.min)&&(!f.ev||row.ev!=null&&row.ev*100>=+f.ev)&&
    (!f.lo||row.odd!=null&&row.odd>=+f.lo)&&(!f.hi||row.odd!=null&&row.odd<=+f.hi)&&
    row.legs.every(leagueMatches)&&(!f.league||row.legs.some(l=>byId[l.id].league===f.league))
  ).sort((x,y)=>f.strategy?x.ranks[f.strategy]-y.ranks[f.strategy]:y.p-x.p)
  const size=8,visible=list.slice(page*size,(page+1)*size)
  const active=visible.find(x=>x.legs===picked?.legs)||visible[0]
  const choose=row=>{
    S(row)
    if(window.matchMedia('(max-width:910px)').matches) {panel.current?.focus({preventScroll:true});panel.current?.scrollIntoView({block:'start'})}
  }
  const bind=key=>({value:f[key]||'',onChange:e=>filter({[key]:e.target.value})})
  const expired=fixtures.some(m=>m.expiredQuote)
  const quotes=fixtures.filter(m=>m.odds).length
  return <>
    <div className="mp-stats">
      {[[CalendarDays,'Jogos analisados',fixtures.length],[Layers,'Múltiplas avaliadas',r.evaluated],[ChartNoAxesCombined,'Simulações',r.simulations],[Clock3,'Última coleta · Brasília',timestamp(data.updated)]].map(([Icon,label,value])=><div key={label}><small><Icon/>{label}</small><strong>{value.toLocaleString('pt-BR')}</strong></div>)}
    </div>
    <div className="mp-controls">
      <select aria-label="Estratégia" {...bind('strategy')}><option value="">Todas as estratégias</option>{Object.entries(strategies).map(([code,v])=><option key={code} value={code}>{code} · {v}</option>)}</select>
      <select aria-label="Quantidade de jogos" {...bind('size')}><option value="">Todos os tamanhos</option>{Array.from({length:Math.max(0,Math.min(20,fixtures.length)-1)},(_,i)=><option key={i} value={i+2}>{i+2} jogos</option>)}</select>
      <select aria-label="Inclui campeonato" {...bind('league')}><option value="">Todos os campeonatos</option>{unique(fixtures.map(m=>m.league)).map(l=><option key={l}>{l}</option>)}</select>
      <button className="outline" aria-expanded={open} onClick={()=>O(!open)}><SlidersHorizontal/>Mais filtros</button>
    </div>
    {open&&<div className="mp-fields">{[['min','Chance mín. (%)'],['lo','Odd mínima'],['hi','Odd máxima'],['ev','EV mín. (%)'],['from','A partir de'],['to','Até']].map(([key,label],i)=><label key={key}>{label}<input type={i>=4?'time':'number'} step={i>=4?60:'any'} {...bind(key)}/></label>)}</div>}
    <PersonalResults fixtures={fixtures} feed={feed} now={now}/>
    <Compare fixtures={fixtures} now={now}/>
    <div className="mp-columns">
      <div className="mp-panel">
        <section>
          <div className="flex"><h2>Ranking de múltiplas</h2><button className="mp-reset" onClick={()=>{F({});P(0);S(null)}}><RotateCcw/>Limpar filtros</button></div>
          <p className="mp-note">{r.method==='exact'?'Busca exaustiva':'Busca aproximada'} · {BigInt(r.possible).toLocaleString('pt-BR')} possíveis. {list.length} no ranking filtrado{f.strategy?' por '+strategies[f.strategy].toLowerCase():' por chance'}.</p>
          <small>{quotes?quotes+' jogos com odds na coleta.':'Sem odds públicas recentes. O ranking público de valor está indisponível.'} {expired&&'Cotações históricas ou vencidas foram excluídas. '}Probabilidades sob independência entre jogos.</small>
        </section>
        {visible.length?<><div className="mp-labels"><span>#</span><span>Resultados</span><span>Chance</span><span>Justa</span><span>Mercado</span><span>EV</span></div>
          {visible.map((row,i)=><button key={i} className="mp-row" aria-pressed={row===active} onClick={()=>choose(row)}>
            <span>{page*size+i+1}</span>
            <span><b>{row.legs.slice(0,3).map(l=>mask(byId[l.id],l.outcome)).join(' · ')}{row.legs.length>3?' +'+(row.legs.length-3):''}</b>
              <small>{row.legs.length} jogos · {row.legs.map(l=>outcomes[l.outcome]).join(' / ')}</small></span>
            <span>{pct(row.p)}<Meter n={row.p}/></span><span>{fmt(1/row.p)}</span><span>{fmt(row.odd)}</span><span className={row.ev>0?'mp-good':''}>{pct(row.ev)}</span>
          </button>)}
          {list.length>size&&<div className="mp-page"><button aria-label="Página anterior" disabled={!page} onClick={()=>P(page-1)}><ChevronLeft/></button><small>{page+1} de {Math.ceil(list.length/size)}</small><button aria-label="Página seguinte" disabled={(page+1)*size>=list.length} onClick={()=>P(page+1)}><ChevronRight/></button></div>}
        </>:<section>Nenhuma múltipla atende a esta seleção. Verifique os filtros ou tente outra estratégia.</section>}
      </div>
      {active&&<div className="mp-panel" tabIndex={-1} ref={panel}>
        <Summary row={active} key={JSON.stringify(active.legs)} byId={byId} fixtures={fixtures} now={now}/>
      </div>}
    </div>
  </>
}

export default function Multiples({data,feed}){
  const [now,update]=useState(Date.now),[selected,D]=useState('')
  useEffect(()=>{const tick=setInterval(()=>update(Date.now()),30000);return ()=>clearInterval(tick)},[])
  const today=new Date(now-10800000).toISOString().slice(0,10)
  const rounds=(data.rounds||[]).filter(r=>r.date>=today&&r.ranking?.length)
  const openIds=new Set(data.matches.filter(m=>!isLocked(m,now)).map(m=>m.id))
  const available=rounds.find(x=>x.ranking.some(row=>row.legs.every(l=>openIds.has(l.id))))
  const r=rounds.find(x=>x.date===selected)||available||rounds[0]
  if(!r)return <div className="card empty">Sem múltiplas disponíveis. São necessários ao menos dois jogos com previsões válidas na mesma data.</div>
  return <div className="mp">
    <div className="mp-controls">
      <select value={r.date} onChange={e=>D(e.target.value)} aria-label="Data da análise">{rounds.map(x=><option key={x.date} value={x.date}>{day(x.date)}{x.date===today?' · Hoje':''}</option>)}</select>
      {available?.date!==today&&<small>Sem múltiplas pendentes hoje. {available&&'Próxima rodada em '+day(available.date)+'.'}</small>}
    </div>
    <Round feed={feed} key={r.date} r={r} data={data} now={now}/>
  </div>
}
