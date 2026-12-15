import React,{useEffect,useMemo,useState} from 'react'
import {personalPrices} from './batch'
import {comparePrices} from './quoteComparison'
const stamp=t=>new Date(t).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo',dateStyle:'short',timeStyle:'short'})
const fmt=n=>n.toLocaleString('pt-BR',{maximumSignificantDigits:4})
const pct=n=>fmt(n*100)+'%'
export function usePersonal(matches,now){
  const [state,set]=useState({})
  useEffect(()=>{
    function receive(e){
      if(e.origin===location.origin&&e.source===window&&e.data?.type==='mp.personal.v1')
        set({auto:true,brazil:!!e.data.brazil,batch:e.data.batch,error:String(e.data.error||'')})
    }
    window.addEventListener('message',receive)
    window.postMessage('mp.personal.ready',location.origin)
    return ()=>window.removeEventListener('message',receive)
  },[])
  const result=useMemo(()=>personalPrices(matches,state.batch,Math.max(now,Date.now())),[matches,state.batch,now])
  async function load(file){
    if(!file)return
    try {
      if(file.size>1000000)throw Error()
      const csv=await file.text()
      set({batch:{csv,modified:file.lastModified,collected:Date.now()}})

    } catch {set({error:'Não foi possível ler o CSV.'})}
  }
  return {...state,prices:result.prices,load,error:result.error||state.error}
}
export function Personal({feed}){
  const {auto,prices,batch,error,load}=feed
  return <details className="localCompare card">
    <summary>Odds pessoais · {auto?(feed.brazil?'Automático · Brasil':'Automático · Europa'):batch?'Arquivo local':'Ativar coleta gratuita'}{batch?' · '+prices.size+' jogos futuros':''}</summary>
    <p>Football-Data · Bet365 1X2 · Inglaterra, Alemanha, Espanha e Itália ou Série A do Brasil. Para mudar a região, use o menu do coletor no Tampermonkey. O limite de duas consultas em sete dias é compartilhado. Lotes de terça e sexta, sem atualização ao vivo. Uso pessoal no navegador, fora do histórico público.</p>
    {!auto&&<p>Com o <a href="https://www.tampermonkey.net/" target="_blank" rel="noreferrer">Tampermonkey</a> ativo, <a href="./matchpredict.user.js">instale o coletor</a> e recarregue a página. Use em um só navegador. A consulta ocorre com o painel aberto.</p>}
    <label>Ou abra um <a href="https://football-data.co.uk/fixtures.csv" rel="noreferrer">CSV europeu</a> ou <a href="https://football-data.co.uk/new_league_fixtures.csv" rel="noreferrer">internacional</a> salvo no dispositivo <input type="file" accept=".csv" onChange={e=>load(e.target.files[0])}/></label>
    {batch&&<p>{auto?'Modificação na fonte':'Data local do arquivo'} · {stamp(batch.modified)} · Leitura {stamp(batch.collected)} (Brasília). Preços podem ter mudado. {prices.size?'Veja as partidas ou a comparação por tamanho abaixo.':'Nenhuma correspondência futura válida.'}</p>}
    {error&&<p role="alert">{error}</p>}
  </details>
}
export function PersonalResults({fixtures,feed,now}){
  const entries={}
  for(const m of fixtures){
    const record=feed.prices.get(m.id)
    if(record) entries[m.id]=record.odds.map(q=>({value:String(q),at:feed.batch.modified}))
  }
  const {rows,conflict}=comparePrices(fixtures,entries,Math.max(now,Date.now()),4*86400000)
  if(!Object.keys(entries).length)return null
  return <section className="localCompare card">
    <h2>Simulação pessoal · Bet365</h2>
    <p>Lote de {stamp(feed.batch.modified)} · {feed.auto?'data da fonte':'data do arquivo local'} · Pode ter mudado. Preços 1 / X / 2</p>
    {fixtures.filter(m=>entries[m.id]).map(m=><p key={m.id}>{m.home} × {m.away} · <b>{entries[m.id].map(v=>fmt(+v.value)).join(' / ')}</b></p>)}
    {conflict?<p>Equipe repetida na rodada.</p>:!rows.length?<p>São necessários dois jogos com odds.</p>:<>
      <h3>Maior EV por tamanho</h3>
      <p>Todos os resultados sob independência. Produto hipotético dos preços do lote. {rows[0].ev<=0?'Nenhum EV positivo.':''}</p>
      {rows.map(r=><details key={r.legs.length}><summary>{r.legs.length} jogos · EV {pct(r.ev)} · Chance {pct(r.p)} · Acumulada {fmt(r.odd)}</summary>
        <p>Justa {fmt(1/r.p)} · Risco {pct(1-r.p)}</p>
        {r.legs.map(({m,i,q})=><p key={m.id}>{m.home} × {m.away} · <b>{[m.home,'Empate',m.away][i]}</b> · {fmt(q)}</p>)}
      </details>)}
    </>}
  </section>
}
