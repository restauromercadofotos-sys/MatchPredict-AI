import React,{useState} from 'react'

const number=(x,d=2)=>x==null?'—':x.toLocaleString('pt-BR',{maximumFractionDigits:d})
const pct=x=>x==null?'—':x>0&&x<.0001?'< 0,01%':number(100*x)+'%'
const points=x=>x==null?'—':number(x*100)+' p.p.'
const interval=r=>r.lo==null?'Amostra insuficiente':number(r.lo*100)+' a '+points(r.hi)

export default function MultipleChecks({data,sample='backtest'}){
  const [size,select]=useState(2)
  const report=data.multipleChecks, rows=report?.[sample]
  if(!rows?.length)return null
  const row=rows.find(r=>r.size===size)||rows[0]
  const a=row.adaptive
  return <section className="card">
    <div className="flex">
      <strong>As chances das múltiplas se confirmam?</strong>
      <select aria-label="Jogos por múltipla na calibração" value={row.size} onChange={e=>select(+e.target.value)}>
        {rows.map(r=><option key={r.size} value={r.size}>{r.size} jogos</option>)}
      </select>
    </div>
    <p>{sample==='backtest'?'Simulação histórica':'Registros pré-jogo'} · {number(row.n)} combinações distintas em {number(row.days)} datas, com {number(row.hits)} acertos.</p>
    <b>{pct(row.predicted)} de chance média prevista · {pct(row.observed)} de acerto observado</b>
    <p>Diferença entre acerto e previsão de {points(row.mean)}. {row.lo==null?'Amostra insuficiente para estimar o intervalo.':'Intervalo de 95% de '+interval(row)+'.'} Reagrupamos as combinações por data porque várias usam os mesmos jogos.</p>
    <details>
      <summary>Conferir por faixa de probabilidade</summary>
      <div className="table"><table><thead><tr><th>Chance média prevista</th><th>Acerto</th><th>Amostra</th></tr></thead>
        <tbody>{row.bins.map((r,i)=><tr key={i}><td>{pct(r.p)}</td><td>{pct(r.y)}</td><td>{number(r.n)}</td></tr>)}</tbody>
      </table></div>
      <p>Erro absoluto médio entre faixas, ponderado pelo número de combinações, de {points(row.ece)}. Faixas de dez pontos percentuais, agrupadas pela previsão.</p>
      {row.spread!=null&&<p>A diferença média entre o modelo mais otimista e o mais cauteloso para as mesmas escolhas foi de {points(row.spread)}. É uma medida de divergência entre modelos. O intervalo de Monte Carlo na múltipla mede apenas variação dos sorteios.</p>}
    </details>
    {a&&<details>
      <summary>Estratégias e jogos compartilhados</summary>
      <p>As estratégias “Maior probabilidade” e “Favoritos” escolheram a mesma múltipla em {a.duplicate} de {a.paired} comparações. Opções idênticas contam uma vez no total.</p>
      <p>{a.delta.n?'No teste paralelo por tamanho, a regra adaptativa mudou a escolha em '+a.changed+' de '+a.delta.n+' datas após o aquecimento.':'Ainda não há datas suficientes para comparar a estratégia adaptativa com a de maior probabilidade.'} {a.changed>0&&<>Diferença na taxa de acerto de {points(a.delta.mean)}. {a.delta.lo!=null&&<>Intervalo de 95% de {interval(a.delta)}.</>}</>}</p>
      <p>O diagnóstico abaixo usa todos os pares de partidas sem times compartilhados no mesmo dia. Valores positivos indicam que os resultados dos favoritos tendem a ficar juntos acima ou abaixo do previsto. Um valor próximo de zero não comprova independência.</p>
      <div className="table"><table><thead><tr><th>Campeonatos</th><th>Pares</th><th>Produto médio dos erros</th><th>Intervalo de 95%</th></tr></thead>
        <tbody>{Object.entries(report.dependence).map(([k,v])=><tr key={k}><td>{k==='same'?'Mesmo':'Diferentes'}</td><td>{number(v.n)}</td><td>{number(v.mean,5)}</td><td>{v.lo==null?'—':number(v.lo,5)+' a '+number(v.hi,5)}</td></tr>)}</tbody>
      </table></div>
      <small>Testes exploratórios com {number(report.draws)} reamostragens por data. O ranking original permanece inalterado.</small>
    </details>}
  </section>
}
