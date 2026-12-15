import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import vm from 'node:vm'
import {personalPrices} from './src/batch.js'
const t=Date.parse('2026-07-01T12:00:00Z')
const m={id:1,home:'Manchester City FC',away:'Arsenal FC',league:'Premier League',kind:'live',kickoff:'2026-07-01T14:00:00Z',p:[.6,.25,.15]}
const header='\ufeffDiv,Date,Time,HomeTeam,AwayTeam,B365H,B365D,B365A\n'
const row='E0,01/07/2026,15:00,Man City,Arsenal,2,3,4'
const prices=(csv=header+row,extra={},now=t)=>personalPrices([{...m,...extra}],{csv,modified:t,collected:t},now).prices
test('London summer time, aliases, no margin, EV',()=>{
  const r=prices().get(1)
  assert.deepEqual(r.odds,[2,3,4])
  assert.ok(Math.abs(r.market.reduce((a,b)=>a+b)-1)<1e-12)
  assert.ok(Math.abs(r.ev[0]-.2)<1e-12)
})
test('reject conflicts, invalid, stale, started or mismatched events',()=>{
  for(const v of [row+',',row.replace(',4',',NaN'),row.replace('15:00','14:00'),row+'\n'+row.replace(',4',',5')])
    assert.equal(prices(header+v).size,0)
  for(const patch of [{stale:true},{result:'1-0'},{kind:'backtest'},{home:m.away,away:m.home},{league:'La Liga'}])
    assert.equal(prices(undefined,patch).size,0)
  assert.equal(prices(undefined,{},Date.parse(m.kickoff)).size,0)
  assert.equal(prices(undefined,{kickoff:'2026-07-05T14:00:00Z'},t+4*86400000).size,0)
  assert.equal(prices(undefined,{},t-1).size,0)
})
test('Brazil file accepts only Serie A and the same book',()=>{
  const csv='Country,League,Date,Time,Home,Away,B365H,B365D,B365A\nBrazil,Serie A,01/07/2026,15:00,Sao Paulo,Atletico-MG,2,3,4'
  const game={league:'Brasileirão Série A',home:'São Paulo',away:'Atlético Mineiro'}
  assert.equal(prices(csv,game).size,1)
  assert.equal(prices(csv.replace('Serie A','Serie B'),game).size,0)
})
test('userscript caches response, throttles reloads and counts failed attempts',()=>{
  let now=t,tick,calls=0,last
  const store=new Map()
  class Clock extends Date {static now(){return now}}
  const env={Date:Clock,location:{origin:'https://example.org'},window:{addEventListener(){},postMessage(d){last=d}},
    navigator:{locks:{request:(_,f)=>f()}},setInterval:f=>tick=f,GM_registerMenuCommand(){},
    GM_getValue:(k,v)=>store.get(k)??v,GM_setValue:(k,v)=>store.set(k,v),
    GM_xmlhttpRequest:r=>{
      calls++
      if(calls>1)return r.onerror()
      r.onload({status:200,responseHeaders:'Last-Modified: '+new Date(t).toUTCString(),responseText:header+row})
    }}
  const run=()=>vm.runInNewContext(readFileSync('public/matchpredict.user.js','utf8'),env)
  run();run();tick()
  assert.equal(calls,1)
  assert.equal(last.batch.csv,header+row)
  now+=3*86400000
  tick();tick()
  assert.equal(calls,2)
  assert.ok(last.error)
  now+=3*86400000
  tick()
  assert.equal(calls,2)
  now+=86400000
  tick()
  assert.equal(calls,3)
})
