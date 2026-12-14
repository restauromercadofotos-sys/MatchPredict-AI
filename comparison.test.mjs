import {test} from 'node:test'
import assert from 'node:assert/strict'
import {comparePrices} from './src/quoteComparison.js'
const games=[0,1,2].map(id=>({id,home:'a'+id,away:'b'+id,p:[.45,.25,.3],kickoff:'2030-01-01T00:00:00Z'}))
const entries=[[2,4.5,3],[2,3,5],[2,3,2]].map(row=>row.map(x=>({value:String(x),at:0})))
test('Ótimo por tamanho e resultado alternativo',()=>{
 const {rows}=comparePrices(games,entries,1)
 assert.deepEqual(rows[0].legs.map(l=>l.i),[2,1])
 assert.ok(Math.abs(rows[0].ev-(5*.3*4.5*.25-1))<1e-10)
 assert.equal(rows[1].legs.length,3)
})
test('Excluir expiradas, duplicadas e clubes repetidos',()=>{
 assert.equal(comparePrices(games,entries,3600000).rows.length,0)
 assert.equal(comparePrices([...games,...games],entries,1).count,3)
 assert.equal(comparePrices([...games,{...games[1],id:3}],[...entries,entries[1]],1).conflict,true)
})
