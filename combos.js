// 1X2: índices 0, 1 e 2, respectivamente. A restrição nunca muda as probabilidades.
function probabilities({ p }) {
  if (!Array.isArray(p) || p.length !== 3 ||
      !Array.from(p).every(v => Number.isFinite(v) && v >= 0 && v <= 1) ||
      Math.abs(p[0] + p[1] + p[2] - 1) > 1e-6)
    throw new RangeError('Probabilidades 1X2 inválidas')
  return p
}

export function uncertainty(match) {
  return Math.min(1, probabilities(match).reduce(
    (h, v) => v ? h - v * Math.log(v) : h, 0) / Math.log(3))
}

function options(matches) {
  const seen = new Map()
  for (const match of matches) {
    probabilities(match)
    const id = String(match.id ?? '').trim()
    if (!id) throw new TypeError('Partida sem identificador')
    const allowed = [...new Set(match.allowed ?? [0, 1, 2])].sort()
    if (allowed.some(o => ![0, 1, 2].includes(o)))
      throw new RangeError('Resultado inválido')
    const signature = JSON.stringify([match.home, match.away, match.p, allowed])
    if (seen.has(id) && seen.get(id).signature !== signature)
      throw new Error('Dados conflitantes para a mesma partida')
    seen.set(id, { match, allowed, signature })
  }
  return [...seen.values()].filter(row => row.allowed.length)
}

export function combinations(matches, k, limit = 20) {
  if (!Number.isInteger(limit) || limit < 1 || limit > 1000)
    throw new RangeError('Limite fora de 1 a 1000')
  const rows = options(matches)
  if (!Number.isInteger(k) || k < 1 || k > rows.length)
    return { scenarios: [], method: 'exact', total: 0 }

  // Coeficiente de x^k em produto(1 + número de opções * x).
  const counts = Array(k + 1).fill(0n)
  counts[0] = 1n
  for (const { allowed } of rows) {
    for (let j = k; j > 0; --j)
      counts[j] += counts[j - 1] * BigInt(allowed.length)
  }
  const total = Number(counts[k])
  const method = total <= 4096 ? 'exact' : 'beam'
  const width = method === 'exact' ? total : limit
  const layers = Array.from({length: k + 1}, () => [])
  layers[0].push({ logP: 0, p: 1 })
  for (const [i, { match, allowed }] of rows.entries()) {
    // Ordem decrescente impede escolher a mesma partida duas vezes.
    const minNeeded = Math.max(0, k - (rows.length - i - 1))
    for (let j = Math.min(k, i + 1); j >= Math.max(1, minNeeded); --j) {
      const next = layers[j]
      for (const prev of layers[j - 1]) {
        for (const outcome of allowed) {
          const q = match.p[outcome]
          next.push({ prev, match, outcome, p: prev.p * q, logP: prev.logP + Math.log(q) })
        }
      }
      next.sort((a, b) => b.logP - a.logP)
      if (next.length > width) next.length = width
    }
    if (minNeeded) layers[minNeeded - 1] = []
  }
  const scenarios = layers[k].slice(0, limit).map(node => {
    const picks = []
    for (let it = node; it.prev; it = it.prev)
      picks.push({ match: it.match, outcome: it.outcome })
    return { picks: picks.reverse(), p: node.p, risk: 1 - node.p }
  })
  return { scenarios, method, total, totalExact: counts[k].toString() }
}
