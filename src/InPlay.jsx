import React,{useEffect,useState} from 'react'

const percent=x=>x.toLocaleString('pt-BR',{style:'percent',maximumFractionDigits:1})
const time=x=>new Date(x).toLocaleTimeString('pt-BR',{timeZone:'America/Sao_Paulo',timeStyle:'short'})
const num=x=>x.toLocaleString('pt-BR',{minimumFractionDigits:3,maximumFractionDigits:3})

export default function InPlay({data}){
  const [now,tick]=useState(Date.now)
  useEffect(()=>{
    const timer=setInterval(()=>tick(Date.now()),30000)
    return ()=>clearInterval(timer)
  },[])
  const lab=data.inplay
  if(!lab)return null
  const recent=lab.states.filter(s=>{
    const age=now-Date.parse(s.at)
    return age>=0&&age<5*60000
  })
  return <details className="localCompare card" key={recent.length>0?'active':'quiet'} open={recent.length>0}>
    <summary>Durante o jogo · {recent.length?recent.length+' registros recentes':'Análise experimental'}</summary>
    <p>Estimativa no minuto do último gol informado ou no intervalo. A coleta é periódica e o placar pode ter mudado. As múltiplas continuam com a previsão pré-jogo.</p>
    {recent.map(s=>{
      const m=data.matches.find(x=>x.id===s.id)
      return m&&<div className="localItem" key={m.id}>
        <b>{m.home} {s.score.join(' × ')} {m.away} · {s.minute}′</b>
        <p>{m.home} {percent(s.p[0])} · Empate {percent(s.p[1])} · {m.away} {percent(s.p[2])}</p>
        <small><a href={s.source}>OpenLigaDB</a> · Consulta às {time(s.at)} de Brasília</small>
      </div>
    })}
    {!recent.length&&<p>Sem placar recente validado. Cobertura automática restrita à Bundesliga e à Premier League.</p>}
    {lab.sources.some(s=>s.failed)&&<small>Falha parcial na fonte. Só o retrospecto pode utilizar registros antigos.</small>}
    {!!lab.replay.length&&<>
      <strong>Teste com jogos encerrados</strong>
      <p>Comparamos o erro antes do jogo e após observar o placar. Quanto menor o Log Loss, melhor. Cada linha usa os mesmos jogos nas duas colunas.</p>
      <div className="table"><table>
        <thead><tr><th>Momento</th><th>Jogos</th><th>Antes</th><th>Com placar</th></tr></thead>
        <tbody>{lab.replay.map(r=><tr key={r.minute}>
          <td>{r.minute===45?'Intervalo':r.minute+' min'}</td><td>{r.n}</td><td>{num(r.before.loss)}</td><td>{num(r.after.loss)}</td>
        </tr>)}</tbody>
      </table></div>
      <small>O intervalo reúne ligas europeias. Os demais cortes usam cronologias da Bundesliga. O modelo reduz o tempo de gols restante proporcionalmente ao relógio. Não inclui cartões ou substituições.</small>
    </>}
  </details>
}
