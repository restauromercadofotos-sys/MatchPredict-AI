import React,{useState} from 'react'

const date=x=>x.slice(0,10).split('-').reverse().join('/')
const groups=['Notícias','Desfalques','Escalações']
const group=e=>/escalação|titular/i.test(e.type)?2:/lesão|desfalque|suspens|retorno|ausência/i.test(e.type)?1:0

function Story({e}){
  return <article className="story">
    <small>{e.team} · {e.editorial?"Revisado em ":""}{date(e.date)} {e.stale?'· Cache desatualizado':''}</small>
    <b>{e.type}{e.player?' · '+e.player:''}</b>
    <span>{e.status} · {e.detail}</span>
    {/^https:\/\//i.test(e.source)&&<a href={e.source} target="_blank" rel="noreferrer">Abrir fonte ↗</a>}
  </article>
}
export function MatchNews({m,data}){
  if(m.kind==='backtest')return null
  const items=Object.values(data.details?.[m.id]||{}).flat()
  const articles=[m.home,m.away].flatMap(team=>data.events?.[team]||[])
  return <section><strong>Informações da partida</strong>
    {[1,2].map(k=><div className="squad" key={k}><b>{groups[k]}</b>
      {items.some(e=>group(e)===k)?items.filter(e=>group(e)===k).map((e,i)=><Story key={i} e={e}/>):<p>Sem informação verificada para este jogo.</p>}</div>)}
    <strong>Publicações dos clubes</strong>
    <p>Os links podem se referir a outros jogos. Não alteram as probabilidades.</p>
    {articles.length?articles.map((e,i)=><Story e={e} key={i}/>):<small>Nenhuma publicação recente coletada.</small>}
  </section>
}
export function Updates({data}){
  const [team,T]=useState(''),[kind,K]=useState('')
  const feed=[...Object.values(data.events).flat(),...Object.values(data.details||{}).flatMap(d=>Object.values(d).flat())].sort((a,b)=>b.date.localeCompare(a.date))
  const show=feed.filter(e=>(!team||e.team===team)&&(!kind||kind===groups[group(e)]))
  return <><div className="tools">
    <select aria-label="Equipe" value={team} onChange={e=>T(e.target.value)}><option value="">Todas as equipes</option>{[...new Set(feed.map(e=>e.team))].sort().map(t=><option key={t}>{t}</option>)}</select>
    <select aria-label="Tipo" value={kind} onChange={e=>K(e.target.value)}><option value="">Todos os temas</option>{groups.map(t=><option key={t}>{t}</option>)}</select>
    <small>{show.length} registros</small>
  </div><p>Links recentes e informações disponíveis por equipe. A classificação automática por tema não confirma ausências nem titulares.</p>
  <div className="updates">{show.map((e,i)=><section className="card" key={i}><Story e={e}/></section>)}</div>
  {!show.length&&<section className="card">Nenhum registro disponível para este filtro.</section>}</>
}
export function Credits({data}){
  const wiki=Object.values(data.sources).filter(v=>v.url?.includes('wikipedia.org'))
  return <details className="credits"><summary>Fontes e licenças dos jogos</summary>
  <p><a href="https://github.com/openfootball/football.json">OpenFootball · CC0</a> · Dados adaptados de <a href="https://www.openligadb.de/">OpenLigaDB</a> sob <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>.</p>
  <p>Dados adaptados dos colaboradores da Wikipédia sob <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.</p>
  {wiki.map(({url,collected},i)=><p key={i}><a href={url}>{decodeURIComponent(url.split('/').pop()).replaceAll('_',' ')}</a> · {date(collected)}</p>)}
  <a href="https://github.com/restauromercadofotos-sys/MatchPredict-AI/tree/main/data">Bases e histórico de alterações</a></details>
}
