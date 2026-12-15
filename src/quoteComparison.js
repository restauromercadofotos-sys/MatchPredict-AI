// Under independence the best joint multiplier at fixed k is the product
// of the k largest per-match maxima. Never combine prices across books.
export function comparePrices(fixtures,entries,now,ttl=3600000){
  const seen=new Set(),teams=new Set(),choices=[]
  for(const m of fixtures){
    if(seen.has(m.id)||m.stale||m.result||!(Date.parse(m.kickoff)>now))continue
    seen.add(m.id)
    const row=entries[m.id]||{}
    const values=[0,1,2].map(i=>Number(row[i]?.value?.replace(',','.')))
    if(!values.every((v,i)=>v>1&&v<=1e6&&row[i].at<=now&&now-row[i].at<ttl))continue
    for(const t of [m.home,m.away]){
      const key=t.trim().toLowerCase()
      if(teams.has(key))return {conflict:true,rows:[]}
      teams.add(key)
    }
    const scores=m.p.map((p,i)=>p*values[i])
    const i=scores.indexOf(Math.max(...scores))
    choices.push({m,i,q:values[i],factor:scores[i]})
  }
  choices.sort((a,b)=>b.factor-a.factor)
  const rows=[]
  let p=1,odd=1
  for(let k=0;k<Math.min(20,choices.length);k++){
    const {m,i,q}=choices[k]
    p*=m.p[i]
    odd*=q
    if(k>0) rows.push({p,odd,ev:p*odd-1,legs:choices.slice(0,k+1)})
  }
  return {rows:rows.sort((a,b)=>b.ev-a.ev),count:choices.length}
}
