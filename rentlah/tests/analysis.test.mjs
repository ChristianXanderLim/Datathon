import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { analyse, routes, quantile } from '../lib/analysis.ts'
import { defaults, parseQuery, stations, types, places } from '../lib/model.ts'
const load = (name) => JSON.parse(readFileSync(new URL('../data/' + name, import.meta.url), 'utf8'))
const meta = load('info.json')
const four = load('4-ROOM.txt')
const report = analyse(four, meta, defaults)

test('median and interpolated quartiles', () => {
  assert.equal(quantile([1, 2, 3, 4], 0.5), 2.5)
  assert.equal(quantile([100, 200, 300, 400], 0.25), 175)
  assert.equal(quantile([100, 200, 9000], 0.5), 200)
})
test('valid defaults and rejected bad inputs', () => {
  assert.deepEqual(parseQuery(new URLSearchParams()), defaults)
  for (const q of [
    'budget=-1',
    'budget=NaN',
    'people=0',
    'people=1.5',
    'flat=6-ROOM',
    'months=4',
    'to=Nowhere',
  ]) {
    assert.throws(() => parseQuery(new URLSearchParams(q)))
  }
})
test('the network is connected with valid line changes', () => {
  for (const to of stations) {
    const map = routes(to)
    assert.equal(map.size, stations.length)
    assert.equal(map.get(to).stops, 0)
    for (const r of map.values()) {
      assert.equal(
        r.stops,
        r.legs.reduce((acc, l) => acc + l.stops, 0),
      )
      if (!r.stops) continue
      assert.equal(r.legs[0].start, r.station)
      assert.equal(r.legs.at(-1).end, to)
      for (let i = 1; i < r.legs.length; i++) assert.equal(r.legs[i - 1].end, r.legs[i].start)
    }
  }
  assert.equal(routes('Changi Airport').get('Tanah Merah').stops, 2)
  assert.equal(routes('Raffles Place').get('Bedok').stops, 9)
})
test('published snapshot matches independently grouped HDB data', () => {
  assert.equal(report.total, 13627)
  assert.equal(report.national, 3300)
  assert.equal(report.within, 7015)
  assert.equal(report.towns[0].name, 'Bukit Panjang')
  assert.equal(report.towns[0].share, 1000)
  assert.equal(report.towns[0].within, 381)
  assert.equal(report.towns[0].n, 427)
  assert.equal(report.towns.length, 26)
  assert.deepEqual(
    report.scenarios.map((x) => x.count),
    [0, 0, 11, 26],
  )
  assert.equal(report.validation.n, 13621)
  assert.equal(report.validation.local.toFixed(2), '336.53')
  assert.equal(report.validation.baseline.toFixed(2), '408.12')
})
test('all supported windows and flat types produce valid rankings', () => {
  for (const flat of types)
    for (const months of [3, 6, 12]) {
      const rows = load(flat + '.txt')
      for (const name of Object.keys(rows)) assert.ok(places[name])
      const r = analyse(rows, meta, { ...defaults, months, flat })
      assert.ok(r.towns.length > 0)
      for (const [i, t] of r.towns.entries()) {
        assert.ok(t.n >= 10 && t.within <= t.n && t.lower <= t.rent && t.upper >= t.rent)
        assert.ok(t.route && t.history.length === 8 && t.streets.every((s) => s.n >= 10))
        if (i) assert.ok(t.rent >= r.towns[i - 1].rent)
      }
    }
})
test('budget uses exact shares and retains equal approvals', () => {
  const rows = {
    Bedok: Array.from({ length: 10 }, () => [23, 0, 3100]),
    Bishan: Array.from({ length: 9 }, () => [23, 1, 900]),
  }
  const r = analyse(rows, meta, { ...defaults, budget: 1033 })
  assert.equal(r.towns.length, 1)
  assert.equal(r.towns[0].within, 0)
  assert.equal(r.towns[0].previous, null)
  assert.equal(r.total, 19)
  assert.equal(r.towns[0].streets[0].n, 10)
})
test('previous-year baseline cannot learn from its test period', () => {
  const bedok = Array.from({ length: 10 }, () => [11, 0, 2000])
  const current = Array.from({ length: 10 }, () => [23, 0, 2500])
  const r = analyse({ Bedok: bedok.concat(current) }, meta, { ...defaults, months: 3 })
  assert.deepEqual(r.validation, { n: 10, local: 500, baseline: 500 })
})
