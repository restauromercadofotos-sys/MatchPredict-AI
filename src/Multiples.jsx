import {Personal,PersonalResults} from './Personal'
import Compare from './Compare'
import React,{useEffect,useRef,useState} from 'react'
import {CalendarDays,Clock3,Layers,Check,Target,Info,ArrowLeftRight,BadgePercent,ListOrdered,Trash2,SlidersHorizontal,RotateCcw,ChevronLeft,ChevronRight} from 'lucide-react'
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
const short=t=>t.replace('FC Internazionale Milano','Inter de Milão').replace(/^(FC|US|SS|SV|AC|AFC|SC) | (Calcio|FC|AFC)$/g,'')
const pickText=(m,i)=>i===1?'Empate em '+short(m.home)+' × '+short(m.away):short(mask(m,i))+' vence'
const Meter=({n})=><span className="mp-meter" aria-hidden><i style={{width:n*100+'%'}}/></span>

function metrics(legs,byId){
  const each=fn=>legs.map(l=>fn(byId[l.id],l.outcome))
  const p=products(each((m,i)=>m.p[i]))
  const odds=each(getOdd)
  const odd=odds.every(Boolean)&&unique(each(m=>m.book)).length===1?products(odds):null
  return {p,odd,ev:odd?p*odd-1:null,stress:products(each(lower)),h:each(uncertainty).reduce((x,y)=>x+y,0)/legs.length}
}
function Summary({row,byId:original,fixtures,now,position,onCompare}){
  const [manual,M]=useState(false),[entries,E]=useState({})
  const byId=manual?Object.fromEntries(fixtures.map(m=>{
    const values=outcomes.map((o,i)=>entries[m.id]?.[i])
    const odds=values.map(v=>Number(v?.value.replace(',','.')))
    const valid=odds.every((q,i)=>q>1&&q<=1e6&&now-values[i].at<3600000)
    const margin=valid?odds.reduce((x,v)=>x+1/v,0):null
    return [m.id,{...m,book:'Manual',quotedAt:null,movement:null,odds:valid?odds:null,market:valid?odds.map(q=>1/q/margin):null}]
  })):original
  const [draft,setDraft]=useState(null)
  const set=legs=>{
    setDraft(legs)
    if(hero.current?.getBoundingClientRect().bottom<0)hero.current.scrollIntoView({block:'start'})
  }
  const hero=useRef(null)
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
    <section ref={hero} className="mp-hero">
      <svg className="fieldArt" viewBox="0 0 240 240" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.4">
        <path d="M12 0v227h215V0M12 60h215M50 227v-66h140v66M88 227v-26h64v26M91 161a34 34 0 0 1 58 0"/><circle cx="120" cy="60" r="35"/><circle cx="120" cy="60" r="2"/><circle cx="120" cy="177" r="2"/>
      </svg>
      <div className="donut" style={{'--slice':p*360+'deg'}} aria-hidden="true"><Target/></div>
      <div aria-live="polite"><small>{draft?'Sua simulação':'Combinação '+position} · {legs.length} jogos</small>
        <div className="chance"><strong>{pct(p)}</strong> de acertar todos</div>
        <p>{pct(1-p)} de errar pelo menos um jogo</p>
      </div>
      {draft&&<button onClick={()=>set(null)}><RotateCcw/>Restaurar</button>}
    </section>
    <button className="mobileRank" onClick={onCompare}><ListOrdered/>Ver ranking de combinações</button>
    <section className="selections">
      <div className="flex"><h2>Resultados escolhidos</h2><small><Clock3/> {locked?'Já iniciada':'Começa em '+countdown}</small></div>
      {!locked&&<p>Toque em outro resultado para recalcular a chance.</p>}
      {legs.map(({id,outcome:i},k)=>{
        const m=byId[id],q=m.p[i],price=getOdd(m,i),without=metrics(legs.filter(x=>x.id!==id),byId)
        return <div key={id} className="mp-leg">
          <div className="flex"><small>{m.time} · {m.league} {m.stale?'· Dados incompletos':''}</small>
            {q===weakness&&<small className="mp-risk">Seleção mais arriscada</small>}</div>
          <div className="flex">
            <strong>{short(m.home)} <span>×</span> {short(m.away)}</strong>
            {!locked&&<div className="actions">
              {!!unused.length&&<label title="Trocar partida"><ArrowLeftRight/>Trocar<select aria-label={'Substituir partida '+(k+1)} value={id} onChange={e=>replace(k,newPick(byId[e.target.value]))}>
                {[m,...unused].map(x=><option key={x.id} value={x.id}>{title(x)}</option>)}
              </select></label>}
              {legs.length>2&&<button aria-label={'Remover '+title(m)} onClick={()=>set(legs.filter(l=>l.id!==id))}><Trash2/></button>}
            </div>}
          </div>
          <div className="mp-outcomes">
            {m.p.map((v,j)=><button key={j} aria-label={pickText(m,j)+' '+pct(v)} disabled={locked} aria-pressed={i===j} onClick={()=>replace(k,{id,outcome:j})}>
              <span>{i===j&&<Check/>}{short(mask(m,j))}</span><b>{pct(v)}</b>
            </button>)}
          </div>
          {manual&&<div className="mp-inputs">{outcomes.map((v,j)=><label key={j}>Odd {v}
            <input disabled={locked} inputMode="decimal" aria-label={title(m)+' odd '+v} value={entries[id]?.[j]?.value||''} onChange={e=>E({...entries,[id]:{...entries[id],[j]:{value:e.target.value,at:Date.now()}}})}/>
          </label>)}</div>}
          <details><summary>O que muda sem este jogo?</summary>
            <p>Retirando este jogo, a chance passa para {pct(without.p)}{without.ev!=null&&' e o EV para '+pct(without.ev)}. A incerteza entre os três resultados é de {pct(uncertainty(m))} pela entropia normalizada.</p>
            <p>Odd justa {fmt(1/q)}{price&&<> · {manual?'Manual':'Mercado'} {fmt(price)} · Probabilidade sem margem {pct(m.market?.[i])} · EV {pct(q*price-1)}</>}</p>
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
      <details open={!!odd||manual}><summary>Odds desta combinação · Justa {fmt(1/p)}</summary>
      <p>A odd justa é o inverso da chance estimada. {odd?'A odd acumulada é '+fmt(odd)+'. Valor esperado (EV) de '+pct(ev)+'.':'Ainda faltam cotações para comparar com o mercado.'}</p>
      {!locked&&<label><input type="checkbox" checked={manual} onChange={e=>M(e.target.checked)}/> Preencher odds nos jogos acima</label>}
      {manual&&<p>Use os três preços da mesma casa. Eles valem por 60 minutos apenas nesta simulação.</p>}</details>
      <details><summary>Incerteza e detalhes estatísticos</summary>
      <p className="mp-note">Incerteza média de {pct(h)} pela entropia dos jogos. Com a menor estimativa por seleção entre modelos, exceto a frequência histórica, a chance passa a {pct(stress)}.</p>
      {draft?<small>As edições usam probabilidades exatas sob independência. A simulação original vale só para a versão publicada.</small>:<>
        {row.interval&&<p className="mp-note">Monte Carlo · {pct(row.mc)} de acertos. Intervalo de 95% da simulação de {pct(row.interval[0])} a {pct(row.interval[1])}. Mede apenas a variação dos sorteios.</p>}
        <p className="mp-note">Correlação com a líder por chance · {fmt(row.correlation)}. A seleção mais repetida aparece em {pct(row.concentration)} das múltiplas exibidas na análise.</p>
        <small className="mp-note">{row.strategies.map(s=>strategies[s]).join(' · ')}</small>
      </>}
      </details>
    </section>
  </>
}

function Round({r,data,now,feed,tab}){
  const [f,F]=useState({}),[open,O]=useState(false),[page,P]=useState(0),[picked,S]=useState(null)
  const panel=useRef(null),ranking=useRef(null)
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
  ).sort((x,y)=>Number(x.legs.some(l=>isLocked(byId[l.id],now)))-Number(y.legs.some(l=>isLocked(byId[l.id],now)))||(f.strategy?x.ranks[f.strategy]-y.ranks[f.strategy]:y.p-x.p))
  const size=8,visible=list.slice(page*size,(page+1)*size)
  const active=visible.find(x=>x.legs===picked?.legs)||visible[0]
  const choose=row=>{
    S(row)
    if(window.matchMedia('(max-width:910px)').matches||panel.current?.getBoundingClientRect().top<0) {panel.current?.focus({preventScroll:true});panel.current?.scrollIntoView({block:'start'})}
  }
  const bind=key=>({value:f[key]||'',onChange:e=>filter({[key]:e.target.value})})
  const expired=fixtures.some(m=>m.expiredQuote)
  const quotes=fixtures.filter(m=>m.odds).length
  const position=page*size+visible.indexOf(active)+1
  const filtered=Object.values(f).some(Boolean)
  const reset=()=>{F({});P(0);S(null)}
  return <>
    <div hidden={tab!=='odds'} className="oddsTab">
      <h2>Comparar com o mercado</h2>
      <p>Odds são as cotações oferecidas para cada resultado. Use um arquivo pessoal ou digite os preços da mesma casa. Os dados ficam neste navegador.</p>
      <Personal feed={feed}/>
      <PersonalResults fixtures={fixtures} feed={feed} now={now}/>
      <Compare fixtures={fixtures} now={now}/>
      <p>{quotes?quotes+' jogos com odds públicas recentes.':'Sem odds públicas recentes para esta rodada.'} {expired&&'Preços vencidos foram excluídos.'} O valor esperado (EV) compara a chance estimada com o preço oferecido. Um EV positivo não garante acerto.</p>
    </div>
    <section className="card guide" hidden={tab!=='guide'}>
      <h2>Como ler uma múltipla</h2>
      <p>Em cada partida, você escolhe uma vitória do mandante, um empate ou uma vitória do visitante. Vale o placar após os 90 minutos e acréscimos.</p>
      {active&&<><h3>De onde vêm os {pct(active.p)} da combinação {position}?</h3>
      <p>O cálculo multiplica as chances dos resultados originais, supondo que os jogos sejam independentes. Quanto mais jogos você inclui, menor fica a chance de acertar todos.</p>
      <strong>{active.legs.map(l=>pct(byId[l.id].p[l.outcome])).join(' × ')} ≈ {pct(active.p)}</strong></>}
      <h3>Como comparar as opções</h3>
      <p>O ranking começa pelas combinações ainda abertas, em ordem de chance. Você pode filtrar por estratégia, trocar um resultado ou adicionar um jogo. As edições são temporárias e não mudam a previsão registrada.</p>
      <p>Na aba Odds, compare os preços com a previsão. A odd justa vem do modelo. A cotação de mercado depende de uma fonte externa.</p>
      <h3>Sobre esta rodada</h3>
      <p>{fixtures.length} jogos · {r.evaluated.toLocaleString('pt-BR')} combinações avaliadas de {BigInt(r.possible).toLocaleString('pt-BR')} possíveis · {r.method==='exact'?'Busca completa':'Busca aproximada'} · {r.simulations.toLocaleString('pt-BR')} simulações. O ranking mostra uma seleção de cenários.</p>
    </section>
    <div className="mp-columns" hidden={tab!=='list'}>
      {active&&<div className="mp-panel editor" tabIndex={-1} ref={panel}>
        <Summary onCompare={()=>{ranking.current.focus({preventScroll:true});ranking.current.scrollIntoView()}} row={active} position={position} key={JSON.stringify(active.legs)} byId={byId} fixtures={fixtures} now={now}/>
        <button className="mobileRank" onClick={()=>ranking.current.scrollIntoView()}><ListOrdered/>Comparar outras combinações</button>
      </div>}
      <div className="mp-panel ranking" tabIndex={-1} ref={ranking}>
        <section>
          <div className="flex"><h2>Ranking de combinações</h2><button className="outline" aria-expanded={open} onClick={()=>O(!open)}><SlidersHorizontal/>Filtros{filtered?' •':''}</button></div>
          <small>{list.length} opções · {f.strategy?'Estratégia de '+strategies[f.strategy].toLowerCase():'Maior chance primeiro'}{fixtures.some(m=>isLocked(m,now))&&' · Jogos iniciados por último'}</small>
          {open&&<div className="mp-fields">
            <label>Ordenar por estratégia<select {...bind('strategy')}><option value="">Todas as estratégias</option>{Object.entries(strategies).filter(([code])=>r.ranking.some(x=>x.strategies.includes(code))&&(!['B','C','F'].includes(code)||quotes>=2)).map(([code,v])=><option value={code} key={code}>{v}</option>)}</select></label>
            <label>Jogos por combinação<select {...bind('size')}><option value="">Qualquer quantidade</option>{unique(r.ranking.map(row=>row.legs.length)).sort((a,b)=>a-b).map(n=><option key={n} value={n}>{n} jogos</option>)}</select></label>
            <label>Inclui campeonato<select {...bind('league')}><option value="">Todos</option>{unique(fixtures.map(m=>m.league)).map(l=><option key={l}>{l}</option>)}</select></label>
            {[['min','Chance mín. (%)'],['from','A partir de'],['to','Até'],...(quotes>=2?[['lo','Odd mínima'],['hi','Odd máxima'],['ev','EV mín. (%)']]:[])].map(([key,label])=><label key={key}>{label}<input type={['from','to'].includes(key)?'time':'number'} step={['from','to'].includes(key)?60:'any'} {...bind(key)}/></label>)}
          </div>}
          {filtered&&<button className="mp-reset" onClick={reset}><RotateCcw/>Limpar filtros</button>}
        </section>
        {visible.length?<>{visible.map((row,i)=><button key={i} className="mp-row" aria-pressed={row===active} onClick={()=>choose(row)}>
          <span className="rankNo">{page*size+i+1}</span>
          <span>{row.legs.slice(0,3).map(l=><b key={l.id}>{pickText(byId[l.id],l.outcome)}</b>)}
            {row.legs.length>3&&<small>+ {row.legs.length-3} jogos</small>}
            {row.legs.some(l=>isLocked(byId[l.id],now))&&<small>Já iniciada</small>}
            {row.odd&&<small>Odd {fmt(row.odd)} · EV {pct(row.ev)}</small>}</span>
          <span>{pct(row.p)}<Meter n={row.p}/></span><ChevronRight/>
        </button>)}
        {list.length>size&&<div className="mp-page"><button aria-label="Página anterior" disabled={!page} onClick={()=>{P(page-1);S(null);ranking.current.scrollIntoView()}}><ChevronLeft/></button><small>Página {page+1} de {Math.ceil(list.length/size)}</small><button aria-label="Página seguinte" disabled={(page+1)*size>=list.length} onClick={()=>{P(page+1);S(null);ranking.current.scrollIntoView()}}><ChevronRight/></button></div>}
        </>:<section>Nenhuma opção atende aos filtros. <button className="mp-reset" onClick={reset}>Mostrar todas</button></section>}
      </div>
    </div>
  </>
}

export default function Multiples({data,feed}){
  const [now,update]=useState(Date.now),[selected,D]=useState(''),[tab,T]=useState('list')
  useEffect(()=>{const tick=setInterval(()=>update(Date.now()),30000);return ()=>clearInterval(tick)},[])
  const today=new Date(now-10800000).toISOString().slice(0,10)
  const rounds=(data.rounds||[]).filter(r=>r.date>=today&&r.ranking?.length)
  const openIds=new Set(data.matches.filter(m=>!isLocked(m,now)).map(m=>m.id))
  const available=rounds.find(x=>x.ranking.some(row=>row.legs.every(l=>openIds.has(l.id))))
  const r=rounds.find(x=>x.date===selected)||available||rounds[0]
  if(!r)return <><div className="card empty">Sem múltiplas disponíveis. São necessários ao menos dois jogos com previsões válidas na mesma data.</div><Personal feed={feed}/></>
  const index=rounds.indexOf(r)
  const longDay=d=>new Date(d+'T12:00:00Z').toLocaleDateString('pt-BR',{weekday:'short',day:'numeric',month:'short',timeZone:'America/Sao_Paulo'}).replaceAll('.','').replace(/^./,c=>c.toUpperCase())
  return <div className="mp">
    <div className="roundBar">
      <div className="dateBox">
        <button aria-label="Rodada anterior" disabled={!index} onClick={()=>D(rounds[index-1].date)}><ChevronLeft/></button>
        <label><CalendarDays/>{r.date===today?'Hoje · ':''}{longDay(r.date)}<select value={r.date} onChange={e=>D(e.target.value)} aria-label="Data da análise">{rounds.map(x=><option key={x.date} value={x.date}>{day(x.date)}{x.date===today?' · Hoje':''}</option>)}</select></label>
        <button aria-label="Próxima rodada" disabled={index===rounds.length-1} onClick={()=>D(rounds[index+1].date)}><ChevronRight/></button>
      </div>
      <small>{available&&available.date!==today&&r===available?'Próxima rodada · ':''}{r.ids?.length} jogos · Horário de Brasília</small>
      <div className="switcher">{[['list','Combinações',Layers],['odds','Odds',BadgePercent],['guide','Como funciona',Info]].map(([key,name,Icon])=><button key={key} aria-pressed={tab===key} onClick={()=>T(key)}><Icon/>{name}</button>)}</div>
    </div>
    <Round tab={tab} feed={feed} key={r.date} r={r} data={data} now={now}/>
  </div>
}
