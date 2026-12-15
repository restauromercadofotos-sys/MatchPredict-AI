import React, {useState} from 'react'
import {ChevronDown, FlaskConical} from 'lucide-react'
import './validation.css'

const number = (value, digits = 0, signed = false) => Number.isFinite(value)
  ? value.toLocaleString('pt-BR', {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      signDisplay: signed ? 'exceptZero' : 'auto',
    })
  : '—'
const percent = value => Number.isFinite(value) ? number(value * 100, 2) + '%' : '—'
const stamp = value => Number.isFinite(Date.parse(value))
  ? new Date(value).toLocaleString('pt-BR', {
      timeZone: 'America/Sao_Paulo', dateStyle: 'short', timeStyle: 'short',
    })
  : 'Sem coleta'
const signalsPt = {
  xg: 'Gols esperados', weather: 'Clima', lineups: 'Escalações',
  injuries: 'Lesões', suspensions: 'Suspensões', market: 'Mercado', context: 'Contexto',
  history: 'Histórico de jogos', leagueRest: 'Descanso na liga', restDays: 'Descanso total',
  rotation: 'Rotação', ppda: 'Pressão (PPDA)', travelKm: 'Distância da viagem',
  load14: 'Jogos em 14 dias', coachGames: 'Jogos do técnico', neutral: 'Campo neutro',
  coachTenure: 'Tempo com o técnico', shotsInBox: 'Chutes na área',
}

function Comparison({row}) {
  const reference = row.model === 'Poisson'
  const interval = Number.isFinite(row.lo) && Number.isFinite(row.hi)
  const bias = Array.isArray(row.bias) && row.bias.length === 3 && row.bias.every(Number.isFinite)
  return <details className="val-model">
    <summary>
      <span><ChevronDown aria-hidden="true"/>{row.model}</span>
      <b>{number(row.loss, 5)}</b>
      <span>{reference ? 'Referência' : number(row.delta, 5, true)}</span>
    </summary>
    <div className="val-explain">
      <dl>
        {[['Jogos', number(row.n)], ['Acerto', percent(row.accuracy)],
          ['Brier', number(row.brier, 5)], ['RPS', number(row.rps, 5)],
          ['Erro de calibração', percent(row.ece)]].map(([k, v]) =>
          <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
      </dl>
      {!reference && <p>
        {interval ? <>Intervalo de 95% da diferença de {number(row.lo, 5, true)} a {number(row.hi, 5, true)}. {
          row.hi < 0 ? 'O erro foi menor nesta amostra.'
          : row.lo > 0 ? 'O erro foi maior nesta amostra.'
          : 'A diferença é inconclusiva.'}</> : 'Ainda não há intervalo para comparar os erros.'}
        {row.months > 0 && Number.isFinite(row.wins) && <> O erro ficou abaixo do Poisson em {row.wins} de {row.months} meses.</>}
      </p>}
      {bias && <p>Diferença entre frequência real e prevista em pontos percentuais. {
        ['Mandante', 'empate', 'visitante'].map((key, i) =>
          key + ' ' + number(row.bias[i] * 100, 2, true)).join(' · ')
      }. Valores negativos indicam previsão acima do observado.</p>}
    </div>
  </details>
}

function Calibration({shadow, league}) {
  const [model, setModel] = useState('Poisson')
  const [outcome, setOutcome] = useState(0)
  const goals = shadow?.goals?.find(x => x.league === league)
  const models = shadow?.reliability?.filter(x => x.league === league) || []
  const active = models.find(x => x.model === model) || models[0]
  if (!active && !goals) return null
  return <details className="val-more">
    <summary>Calibração por resultado e gols previstos</summary>
    {active && <>
      <p>Em cada faixa de 10 pontos percentuais, compare a chance média com a frequência observada. Faixas com poucos jogos são mais instáveis.</p>
      <div className="val-filters">
        <select aria-label="Modelo de calibração" value={active.model} onChange={e => setModel(e.target.value)}>
          {models.map(x => <option key={x.model}>{x.model}</option>)}
        </select>
        <select aria-label="Resultado para calibração" value={outcome} onChange={e => setOutcome(Number(e.target.value))}>
          {['Vitória do mandante','Empate','Vitória do visitante'].map((label, i) =>
            <option value={i} key={label}>{label}</option>)}
        </select>
      </div>
      <div className="table">
        <table aria-label="Calibração por faixa">
          <thead><tr><th>Jogos</th><th>Previsão média</th><th>Observado</th></tr></thead>
          <tbody>{active.classes[outcome].map((x, i) => <tr key={i}>
            <td>{number(x.n)}</td><td>{percent(x.p)}</td><td>{percent(x.y)}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </>}
    {goals && <p>Nos {number(goals.n)} jogos, o Poisson estimou {number(goals.expected, 2)} gols por partida. A média real foi {number(goals.observed, 2)} e o erro absoluto médio foi de {number(goals.mae, 2)} gols.</p>}
  </details>
}

function Collection({integrity, signals}) {
  const leagues = integrity?.leagues || []
  const alerts = leagues.filter(x => x.stale || x.missingScores || x.missingTime || x.provisional)
  return <>
    {leagues.length > 0 && <details className="val-more">
      <summary>Qualidade dos dados por campeonato {alerts.length > 0 &&
        <span> · {alerts.length === 1 ? '1 liga com pendências' : alerts.length + ' ligas com pendências'}</span>}
      </summary>
      <p>Coleta mais antiga entre as fontes ativas de cada liga, em horário de Brasília. {Number.isFinite(integrity.revisions) &&
        <>O histórico inclui {number(integrity.revisions)} revisões.</>}</p>
      <ul>{leagues.map(x =>
        <li key={x.league}>
          <strong>{x.league}</strong> · {stamp(x.lastCollected)} {x.stale && <em>· Dados desatualizados</em>}
          <small>Sem placar {number(x.missingScores)} · Sem horário {number(x.missingTime)} · Provisórios {number(x.provisional)}</small>
        </li>)}</ul>
    </details>}
    {signals && <details className="val-more">
      <summary>Cobertura de informações pré-jogo</summary>
      <p>Jogos com informação disponível entre {number(signals.eligible)} partidas elegíveis. Esses sinais são avaliados separadamente.</p>
      {signals.sourceStatus === 'disabled' && <p>O fornecedor opcional de dados avançados está desativado. Zero indica falta de cobertura.</p>}
      {signals.sourceStatus === 'failed' && <p>A última consulta ao fornecedor opcional falhou.</p>}
      <dl>{Object.entries(signals.coverage || {}).map(([key, n]) =>
        <div key={key}><dt>{signalsPt[key] || key}</dt><dd>{number(n)}</dd></div>)}</dl>
      <p>O arquivo contém {number(signals.archived)} registros e {number(signals.settled)} verificações.</p>
      {signals.metrics?.length > 0 ? <ul>{signals.metrics.map(x =>
        <li key={x.signal + x.horizon}>
          <strong>{signalsPt[x.signal] || x.signal}</strong> · {x.horizon} · {number(x.n)} jogos
          <small>Log Loss {number(x.loss, 5)} · Referência {number(x.baselineLoss, 5)} · Diferença {number(x.delta, 5, true)}</small>
          <small>Brier {number(x.brier, 5)} · RPS {number(x.rps, 5)} · Acerto {percent(x.accuracy)}</small>
        </li>)}</ul> : <p>Ainda faltam resultados comparáveis para estimar o efeito de cada informação.</p>}
    </details>}
  </>
}

export default function Validation({data}) {
  const [mode, setMode] = useState('shadow')
  const [horizon, setHorizon] = useState('early')
  const [league, setLeague] = useState('Todas')
  const [season, setSeason] = useState('')
  const [entrant, setEntrant] = useState(false)
  const [marketOnly, setMarketOnly] = useState(false)
  if (!data.shadow && !data.prospective && !data.signals && !data.integrity) return null
  const actual = mode === 'prospective'
  const counts = data.prospective?.counts?.[horizon]
  const paired = actual && marketOnly && !entrant
  const sample = (data[mode]?.[paired ? 'market' : entrant ? 'entrantMetrics' : 'metrics'] || []).filter(r => !actual || r.horizon === horizon)
  const leagues = [...new Set(sample.map(r => r.league))]
  const selected = leagues.includes(league) ? league : leagues[0]
  const detail = entrant ? data.shadow?.entrantDetail : data.shadow
  const seasons = actual ? [] : (detail?.seasonMetrics || []).filter(r => r.league === selected)
  const rows = season && seasons.length ? seasons.filter(r => String(r.season) === season)
    : sample.filter(r => r.league === selected)
  const reference = rows.find(r => r.model === 'Poisson')
  const others = rows.filter(r => r !== reference).sort((a,b) => a.loss - b.loss)
  return <section className="validation card">
    <div className="val-head">
      <h2><FlaskConical aria-hidden="true"/> Testes em paralelo</h2>
      <div role="group" aria-label="Origem dos testes" className="val-toggle">
        <button aria-pressed={!actual} onClick={() => setMode('shadow')}>Simulação histórica</button>
        <button aria-pressed={actual} onClick={() => setMode('prospective')}>Registros reais</button>
      </div>
    </div>
    <p>O Poisson continua gerando as previsões. Os demais modelos são testados sem mudar as escolhas do painel.</p>
    <div className="val-filters">
      {actual && <select aria-label="Antecedência da previsão" value={horizon} onChange={e => setHorizon(e.target.value)}>
        <option value="early">Primeira previsão · 26 h ou mais</option>
        <option value="24h">De 24 até menos de 26 h</option>
        <option value="1h">De 1 até menos de 3 h</option>
      </select>}
      <label className="val-market"><input type="checkbox" checked={entrant} onChange={e => {setEntrant(e.target.checked);setSeason('');setLeague('Todas')}}/> Só jogos com novos clubes na divisão</label>
      {actual && !entrant && <label className="val-market"><input type="checkbox" checked={marketOnly} onChange={e => {setMarketOnly(e.target.checked); setLeague('Todas')}}/> Comparar com odds sem margem</label>}
      {leagues.length > 1 && <select aria-label="Campeonato dos testes em paralelo" value={selected} onChange={e => {setLeague(e.target.value);setSeason('')}}>
        {leagues.map(l => <option key={l} value={l}>{l === 'Todas' ? 'Todos os campeonatos' : l}</option>)}
      </select>}
      {seasons.length > 0 && <select aria-label="Temporada dos testes" value={season} onChange={e => setSeason(e.target.value)}>
        <option value="">Todas as temporadas</option>
        {[...new Set(seasons.map(r => r.season))].map(year => <option key={year} value={year}>
          {selected.startsWith('Brasileirão') ? year : year + '/' + String(Number(year) + 1).slice(-2)}
        </option>)}
      </select>}
      <small role="status">{actual
        ? counts ? 'Total da janela, sem filtros de liga, clube ou odds • '+number(counts.settled)+' de '+number(counts.recorded)+' registros conferidos.' : 'Aguardando a próxima coleta.'
        : 'Cada mês usa apenas informações de meses anteriores para o ajuste.'}</small>
    </div>
    {entrant && <p>Clubes ausentes da edição anterior com calendário completo. O filtro inclui retornos e pode sofrer com mudanças de nome.</p>}
    {actual && data.prospective?.protocol && <details><summary>Quando um candidato poderá substituir o Poisson?</summary><p>O teste principal compara Histórico curto com Poisson na janela de 1 a 3 horas. Dois períodos de oito meses começam em janeiro e setembro de 2027. Os resultados de cada bloco só entram na decisão depois do fechamento. A troca exige revisão humana.</p><p>{data.prospective.protocol.review ? 'Critérios atingidos para revisão.' : 'Sem aprovação para troca.'}</p></details>}
    {paired && <p>Este recorte usa apenas partidas com cotações registradas no mesmo momento da previsão.</p>}
    {reference && reference.n > 0 ? <>
      <p><strong>{number(reference.n)} jogos na referência.</strong> Quanto menor o Log Loss, melhor. Abra o nome do modelo para ver a incerteza e os demais indicadores.</p>
      <div className="val-labels"><span>Modelo</span><span>Log Loss</span><span>Diferença</span></div>
      <div key={[mode,selected,horizon,season,paired].join('/')}>
        {[reference, ...others].map(row => <Comparison key={row.model} row={row}/>)}
      </div>
    </> : <p className="val-empty">{paired ? 'Ainda não há cotações e resultados confirmados na mesma janela.' : actual
      ? 'A comparação aparecerá quando houver previsões registradas nessa janela com resultados confirmados.'
      : 'Ainda não há histórico suficiente para comparar os modelos neste recorte.'}</p>}
    <details className="val-more">
      <summary>Como interpretar os resultados</summary>
      <p>Na simulação histórica, os jogos são reconstruídos após o período inicial de treinamento. Em registros reais, as probabilidades são salvas antes da partida e conferidas depois do resultado. As amostras podem diferir do histórico completo abaixo.</p>
      <p>O Log Loss penaliza erros cometidos com muita confiança. Uma diferença negativa indica um erro médio menor que o do Poisson. Se o intervalo inclui zero, os dados ainda permitem tanto uma melhora quanto uma piora.</p>
      <p>O Brier mede o erro das três probabilidades. O RPS considera também a ordem entre vitória da casa, empate e vitória de fora. O erro de calibração mede o desvio por faixa de probabilidade. Quanto menores, melhor.</p>
    </details>
    {!actual && !season && <Calibration shadow={detail} league={selected}/>}
    <Collection integrity={data.integrity} signals={data.signals}/>
  </section>
}
