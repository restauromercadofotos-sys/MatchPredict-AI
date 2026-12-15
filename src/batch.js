const leagues = {E0:'Premier League',D1:'Bundesliga',I1:'Serie A',SP1:'La Liga'}
const aliases = {
  'atletico mg':'atletico mineiro','athletico pr':'athletico paranaense','atletico pr':'athletico paranaense',
  'red bull bragantino':'bragantino',vasco:'vasco da gama','vitoria ba':'vitoria',
  'man city':'manchester city','man united':'manchester united','nott m forest':'nottingham forest',
  'newcastle united':'newcastle','brighton hove albion':'brighton','tottenham hotspur':'tottenham',
  hull:'hull city',leeds:'leeds united',ipswich:'ipswich town',coventry:'coventry city',
  hamburg:'hamburger sv',dortmund:'borussia dortmund','bayern munchen':'bayern munich',
  'm gladbach':'borussia monchengladbach','ein frankfurt':'eintracht frankfurt',
  '1 fc koln':'koln','1 fc union berlin':'union berlin','1 fsv mainz 05':'mainz',
  'tsg 1899 hoffenheim':'hoffenheim','bayer 04 leverkusen':'leverkusen','sv werder bremen':'werder bremen',
  'sv 07 elversberg':'elversberg','paderborn 07':'paderborn','vfb stuttgart':'stuttgart',
  'udinese calcio':'udinese','frosinone calcio':'frosinone','cagliari calcio':'cagliari',
  'us lecce':'lecce','us sassuolo calcio':'sassuolo','como 1907':'como','bologna fc 1909':'bologna',
  'ss lazio':'lazio','as roma':'roma','internazionale milano':'inter','parma calcio 1913':'parma',
  'acf fiorentina':'fiorentina','ssc napoli':'napoli','atalanta bc':'atalanta','genoa cfc':'genoa',
  'levante ud':'levante','deportivo alaves':'alaves','rayo vallecano de madrid':'vallecano',
  'real betis balompie':'betis','real racing club de santander':'santander','club atletico de madrid':'ath madrid',
  'rc deportivo la coruna':'la coruna','athletic club':'ath bilbao','real sociedad de futbol':'sociedad',
  'ca osasuna':'osasuna','rcd espanyol de barcelona':'espanol','rcd espanyol':'espanol','rc celta de vigo':'celta'
}
function team(s){
  const key=s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()
    .replace(/^(fc|afc|sc|ac|cf) | (fc|afc|cf|sc)$/g,'')
  return aliases[key]??key
}
const clock=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',dateStyle:'short',timeStyle:'short',hourCycle:'h23'})
const key=(league,date,home,away)=>JSON.stringify([league,date,team(home),team(away)])
export function personalPrices(matches,batch,now){
  const prices=new Map()
  if(!batch)return {prices}
  const {modified,collected,csv}=batch
  if(typeof csv!=='string'||csv.length>1000000||![modified,collected].every(Number.isFinite)||
      !(modified<=collected&&collected<=now&&now-modified<4*86400000))
    return {prices,error:'Arquivo vencido ou sem data válida.'}
  const [header,...rows]=csv.trim().split(/\r?\n/)
  const cols=header.split(',')
  const brazil=cols[0]==='Country'
  const fields=[...(brazil?['Country','Date','Time','Home','Away','League']:['Div','Date','Time','HomeTeam','AwayTeam']),'B365H','B365D','B365A']
  if(fields.some(n=>cols.indexOf(n)<0||cols.indexOf(n)!==cols.lastIndexOf(n)))
    return {prices,error:'Use o CSV original de próximas partidas.'}
  const index=new Map()
  for(const line of rows){
    const values=line.split(',')
    if(values.length!==cols.length||line.includes('"'))continue
    const [div,date,time,h,a,...raw]=fields.map(n=>values[cols.indexOf(n)])
    if(brazil&&(div!=='Brazil'||team(raw.shift())!=='serie a'))continue
    const odds=raw.map(Number)
    if((!brazil&&!Object.hasOwn(leagues,div))||!h||!a||!raw.every(v=>/^\d+(\.\d+)?$/.test(v))||
      !odds.every(v=>v>1&&v<=10000))continue
    const id=key(brazil?'Brasileirão Série A':leagues[div],date+', '+time,h,a)
    index.set(id,index.has(id)&&String(index.get(id))!==String(odds)?null:odds)
  }
  if(!index.size)return {prices,error:'Nenhuma linha 1X2 completa nas ligas selecionadas.'}
  for(const m of matches){
    const t=Date.parse(m.kickoff)
    if(m.kind!=='live'||m.stale||m.result||!(t>now))continue
    const odds=index.get(key(m.league,clock.format(t),m.home,m.away))
    if(!odds)continue
    const total=odds.reduce((s,q)=>s+1/q,0)
    prices.set(m.id,{odds,market:odds.map(q=>1/q/total),ev:odds.map((q,i)=>q*m.p[i]-1)})
  }
  return {prices}
}
