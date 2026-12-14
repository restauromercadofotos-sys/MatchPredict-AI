import test from 'node:test'
import assert from 'node:assert/strict'
import { combinations, uncertainty } from './combos.js'

const games = Array.from({length: 60}, (_, i) => ({
  id: i, home: 'H' + i, away: 'A' + i, p: [.5 + i/200, .2, .3 - i/200]
}))

test('9 combinações exclusivas, massa 1 e risco complementar', () => {
  const { scenarios, total, method } = combinations(games.slice(0,2), 2)
  assert.equal(method, 'exact')
  assert.equal(total, 9)
  assert.equal(scenarios.length, 9)
  assert.ok(Math.abs(scenarios.reduce((s, x) => s + x.p, 0) - 1) < 1e-12)
  assert.equal(scenarios[0].p, .5 * .505)
  for (const x of scenarios) assert.equal(x.risk, 1 - x.p)
})

test('deduplicação, restrição sem renormalizar e entradas incompatíveis', () => {
  const a = {...games[0], allowed:[2,2]}
  assert.equal(combinations([a,a], 1).scenarios[0].p, .3)
  assert.equal(combinations([a,a], 2).total, 0)
  assert.throws(() => combinations([a,games[0]], 1))
  assert.throws(() => combinations([{...a,p:[1,1,0]}],1))
  assert.throws(() => combinations([{...a,allowed:[3]}],1))
  assert.equal(combinations([{...a,allowed:[]}],1).total,0)
})

test('beam por cardinalidade reproduz top 25 independente por força bruta', () => {
  const rows = games.slice(0,9)
  const expected = []
  function walk(i, n, p) {
    if (!n) return expected.push(p)
    if (i === rows.length) return
    walk(i+1,n,p)
    for (const q of rows[i].p) walk(i+1,n-1,p*q)
  }
  walk(0,5,1)
  expected.sort((a,b) => b-a)
  const {method, scenarios, total} = combinations(rows,5,25)
  assert.equal(method,'beam')
  assert.equal(total,expected.length)
  assert.equal(scenarios.length,25)
  scenarios.forEach(({p,picks}, i) => {
    assert.ok(Math.abs(p - expected[i]) < 1e-12)
    assert.equal(new Set(picks.map(x=>x.match.id)).size,5)
  })
  assert.equal(new Set(scenarios.map(s=>JSON.stringify(s.picks))).size,25)
})

test('contagem além do limite de inteiros exatos de Number e entropia', () => {
  assert.equal(combinations(games,60).totalExact,(3n ** 60n).toString())
  assert.equal(uncertainty({p:[1,0,0]}),0)
  assert.ok(uncertainty({p:[1/3,1/3,1/3]}) > .99999)
})
