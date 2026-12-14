import React,{useState} from 'react'
import {comparePrices} from './quoteComparison'
const percentage=n=>n.toLocaleString('pt-BR',{style:'percent',maximumSignificantDigits:4})
export default function Compare({fixtures,now}){
  const [entries,set]=useState({})
  const {rows,conflict,count}=comparePrices(fixtures,entries,Math.max(now,Date.now()))
  const open=fixtures.filter(m=>Date.parse(m.kickoff)>now&&!m.result)
  if(open.length<2)return null
  return <details className="localCompare card">
    <summary>Comparar o EV com minhas cotações</summary>
    <p>Informe os três preços decimais da mesma casa por jogo. Válidos por 60 minutos, apenas neste dispositivo e nesta tela. A comparação assume independência e usa os três resultados de todos os jogos preenchidos.</p>
    {open.map(m=><div key={m.id} className="localLine"><b>{m.time} · {m.home} × {m.away}</b>
      {['1','X','2'].map((label,i)=><label key={i}>{label}<input aria-label={m.home+' preço '+label} inputMode="decimal" value={entries[m.id]?.[i]?.value??''} onChange={e=>set({...entries,[m.id]:{...entries[m.id],[i]:{value:e.target.value,at:Date.now()}}})}/></label>)}
    </div>)}
    <button className="outline" onClick={()=>set({})}>Limpar cotações</button>
    {conflict?<p>Equipe repetida. Remova os preços de uma das partidas.</p>:count<2?<p>Preencha pelo menos dois jogos para iniciar.</p>:<>
      <h3>Maior EV estimado por tamanho · {count} jogos com preço</h3>
      <p>{rows[0].ev<=0?'Nenhuma combinação com EV positivo. ':' '}Uma seleção por jogo, até 20 partidas. O maior EV pode ter uma chance de acerto muito baixa. As cotações manuais não entram no histórico.</p>
      {rows.map(r=><div className="localItem" key={r.legs.length}>
        <strong>{r.legs.length} jogos · EV {percentage(r.ev)} · Acerto {percentage(r.p)} · Risco {percentage(1-r.p)}</strong>
        <small>Acumulada {r.odd.toLocaleString('pt-BR')} · Justa {(1/r.p).toLocaleString('pt-BR')}</small>
        {r.legs.map(({m,i,q})=><small key={m.id}>{m.home} × {m.away} · {[m.home,'Empate',m.away][i]} · {q.toLocaleString('pt-BR')}</small>)}
      </div>)}
    </>}
  </details>
}
