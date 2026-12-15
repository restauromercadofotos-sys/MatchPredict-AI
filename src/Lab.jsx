import MultipleChecks from './MultipleChecks'
import React,{useState} from 'react'
import './lab.css'

const num=(n,d=0)=>n==null?'—':n.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d})
const pct=n=>n==null?'—':num(n*100,2)+'%'
const names={A:'Maior probabilidade',B:'Valor esperado',C:'Equilíbrio',D:'Favoritos',E:'Com empate',F:'Subestimados',G:'Diversificação',H:'Dados robustos',I:'Adaptativa'}
const dimensions={strategy:'Estratégia',size:'Quantidade de jogos',models:'Modelo',league:'Campeonato',band:'Faixa de odds'}
function label(field,value){
  return field==='strategy'?names[value]||value:field==='size'?value+' jogos':value
}

function Plot({item}){
  return <div className="labPlot">
    <strong>Calibração · {item.title}</strong>
    <svg viewBox="0 0 260 205" aria-label="Probabilidade prevista e taxa de acerto observada">
      {[0,25,50,75,100].map(n=><g key={n}><path d={'M44 '+(174-1.6*n)+'h190 M'+(44+1.9*n)+' 14v160'} stroke="#e3eaf4"/><text x="39" y={178-1.6*n} textAnchor="end">{n}%</text><text x={44+1.9*n} y="193" textAnchor="middle">{n}%</text></g>)}
      <path d="M44 174L234 14" stroke="#829ac0" strokeDasharray="4 3"/>
      {item.bins.map((b,i)=><circle key={i} cx={44+190*b.p} cy={174-160*b.y} r="4.5" fill="#2859db"><title>{pct(b.p)} previstos · {pct(b.y)} observados · n = {b.n}</title></circle>)}
    </svg>
    <small>Previsão no eixo horizontal, acerto observado no vertical. Os pontos agrupam previsões por décimo. A diagonal indica a calibração ideal.</small>
  </div>
}
function Challengers({items}){
  const [league,L]=useState('Todas')
  if(!items?.length)return null
  return <section className="card">
    <div className="flex"><strong>Modelos de partida · validação mensal 1X2</strong>
      <select aria-label="Liga dos modelos" value={league} onChange={e=>L(e.target.value)}>{[...new Set(items.map(i=>i.league))].map(x=><option key={x}>{x}</option>)}</select></div>
    <p>Mesma amostra de partidas por modelo. O Brier de três resultados tem escala diferente da avaliação binária de múltiplas.</p>
    <div className="table"><table><thead><tr><th>Modelo</th><th>Jogos</th><th>Meses</th><th>Acurácia</th><th>Brier</th><th>Log Loss</th></tr></thead>
      <tbody>{items.filter(x=>x.league===league).map(x=><tr key={x.model}><td>{x.model}</td><td>{num(x.n)}</td><td>{x.months}</td><td>{pct(x.accuracy)}</td><td>{num(x.brier,4)}</td><td>{num(x.loss,4)}</td></tr>)}</tbody></table></div>
  </section>
}
export function Lab({data}){
  const [sample,S]=useState('backtest'),[field,F]=useState('strategy'),[row,R]=useState(null)
  const lab=data.lab,report=lab?.[sample],s=report?.summary
  if(!lab)return <section className="card">Aguardando a primeira análise.</section>
  const current=report[field].find(d=>d.key===row)
  const dates=report.date.slice(-30)
  return <div className="lab">
    <div className="tools">
      <select aria-label="Histórico de múltiplas" value={sample} onChange={e=>{S(e.target.value);R(null)}}><option value="backtest">Simulação histórica</option><option value="live">Registradas antes dos jogos</option></select>
      <select aria-label="Agrupar por" value={field} onChange={e=>{F(e.target.value);R(null)}}>{Object.entries(dimensions).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select>
      <small>{num(lab.recorded)} registros pré-jogo · {num(lab.settled)} conferidos</small>
    </div>
    <MultipleChecks data={data} sample={sample}/>
    {s?<><div className="labStats">
      {[['Múltiplas distintas',num(s.n)],['Acertos',num(s.hits)+' · '+pct(s.accuracy)],['Erro de Brier',num(s.brier,4)],['Log Loss',num(s.loss,4)],...(s.priced?[['ROI hipotético',pct(s.roi)],['Queda máxima',s.drawdown==null?'—':num(s.drawdown,2)+' un.']]:[])].map(([l,v])=><div key={l}><small>{l}</small><b>{v}</b></div>)}
    </div>
    <p>{sample==='backtest'?'Simulações com resultados históricos e previsões calculadas apenas com meses anteriores. Sem cotações históricas.':'A primeira seleção de cada estratégia e tamanho por dia é avaliada quando todos os placares chegam.'} Uma mesma múltipla pode pertencer a várias estratégias. O total elimina repetições. {s.priced>0&&<>Há {s.priced} com cotação real. Retorno e queda usam uma unidade fixa por múltipla com preço.</>}</p>
    <div className="labSplit">
    <section className="card"><strong>Comparação por {dimensions[field].toLowerCase()}</strong>
      <p>Selecione uma linha para explorar a calibração. Menor Brier e Log Loss indicam menor erro. Amostras e dificuldades podem diferir.</p>
      <div className="table"><table><thead><tr><th>{dimensions[field]}</th><th>Amostra</th><th>Acerto</th><th>Brier</th><th>Log Loss</th>{s.priced>0&&field!=='models'&&<><th>ROI</th><th>Queda (un.)</th></>}</tr></thead>
      <tbody>{report[field].map(x=><tr key={x.key} className={x===current?'active':''}><td><button aria-pressed={current===x} onClick={()=>R(x===current?null:x.key)}>{label(field,x.key)}</button></td><td>{num(x.n)}</td><td>{pct(x.accuracy)}</td><td>{num(x.brier,4)}</td><td>{num(x.loss,4)}</td>{s.priced>0&&field!=='models'&&<><td>{pct(x.roi)}</td><td>{num(x.drawdown,2)}</td></>}</tr>)}</tbody></table></div>
      {field==='models'&&<p>Probabilidades de cada modelo para as mesmas escolhas. A taxa de acerto depende das escolhas, enquanto os erros medem a qualidade das probabilidades.</p>}
    </section>
    <section className="card"><Plot item={{...(current||s),title:current?label(field,current.key):'geral'}}/></section>
    </div>
    <section className="card"><strong>Taxa de acerto · últimas {dates.length} datas com amostra</strong>
      <div className="labBars" aria-label="Taxa de acerto por data">{dates.map(d=><div key={d.key} title={d.key+' · '+pct(d.accuracy)+' · n = '+d.n}><i style={{height:d.accuracy*100+'%'}}/></div>)}</div>
      <div className="flex"><small>{dates[0]?.key.split('-').reverse().join('/')}</small><small>Escala de 0 a 100%</small><small>{dates.at(-1)?.key.split('-').reverse().join('/')}</small></div>
    </section></>:<section className="card">Sem múltiplas encerradas para esta amostra. A conferência exige todos os placares e o horário de início registrado.</section>}
    <p>{lab.adaptive?'Referência adaptativa atual · '+names[lab.adaptive]:'Sem melhoria consistente para ativar a estratégia adaptativa.'} Não há promoção automática de modelo. <a href="https://github.com/restauromercadofotos-sys/MatchPredict-AI/blob/main/JOURNAL.md">Entenda os critérios</a></p>
    <Challengers items={data.challengers?.metrics}/>
  </div>
}
export default Lab
