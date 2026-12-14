import { lines, places } from './model.ts'
import type { Options, Summary, Leg, Report, Town, Route } from './model.ts'

export type RecordSet = Record<string, [number, number, number][]>
type Step = { name: string; line: string }
const graph = new Map<string, Step[]>()
function connect(a: string, b: string, line: string) {
  const links = graph.get(a) ?? []
  links.push({ name: b, line })
  graph.set(a, links)
}
for (const [code, entries] of Object.entries(lines)) {
  const names = entries.map((row) => row[0])
  if (code === 'CE') names.unshift('Promenade')
  if (code === 'CG') names.unshift('Tanah Merah')
  for (let i = 1; i < names.length; i++) {
    connect(names[i - 1], names[i], code)
    connect(names[i], names[i - 1], code)
  }
}

// Route backwards once. A state includes the line arrived on, so an
// interchange is only counted when changing lines. Each transfer costs three extra stops.
export function routes(to: string) {
  type Path = { name: string; line: string; stops: number; legs: Leg[] }
  const q: Path[] = [{ name: to, line: '', stops: 0, legs: [] }]
  const seen = new Set<string>()
  const result = new Map<string, Route>()
  while (q.length) {
    q.sort((a, b) => b.stops - a.stops + 3 * (b.legs.length - a.legs.length) || b.legs.length - a.legs.length)
    const p = q.pop()!
    const key = p.name + '|' + p.line
    if (seen.has(key)) continue
    seen.add(key)
    if (!result.has(p.name))
      result.set(p.name, {
        station: p.name,
        stops: p.stops,
        changes: Math.max(0, p.legs.length - 1),
        legs: p.legs,
      })
    for (const { name, line } of graph.get(p.name) ?? []) {
      if (seen.has(name + '|' + line)) continue
      const legs = p.legs.slice()
      if (p.line === line) legs[0] = { ...legs[0], start: name, stops: legs[0].stops + 1 }
      else legs.unshift({ start: name, end: p.name, line, stops: 1 })
      q.push({ name, line, stops: p.stops + 1, legs })
    }
  }
  return result
}

export function quantile(sorted: number[], p: number) {
  const i = (sorted.length - 1) * p,
    j = Math.floor(i)
  return sorted[j] + (i - j) * (sorted[Math.ceil(i)] - sorted[j])
}
const asc = (a: number, b: number) => a - b
const reliableMedian = (xs: number[]) => (xs.length >= 10 ? quantile(xs.sort(asc), 0.5) : null)
function reportFor(name: string, values: number[], o: Options): Summary {
  const rent = quantile(values.sort(asc), 0.5)
  const within = values.filter((r) => r <= o.budget * o.people).length
  return { name, rent, share: rent / o.people, n: values.length, within }
}
export function analyse(
  data: RecordSet,
  meta: { months: string[]; streets: string[] },
  options: Options,
): Report {
  const rail = routes(options.to)
  const towns: Town[] = []
  const all: number[] = [],
    allPrior: number[] = []
  // Compare two last-year baselines on exactly the same later records.
  // Never use a target-period rent to fit either estimate.
  const test: { rents: number[]; estimate: number }[] = []
  const dates = meta.months.filter((_, i) => i % 3 === 2)
  const nationalBuckets: number[][] = dates.map(() => [])
  const first = 24 - options.months
  for (const [name, rows] of Object.entries(data)) {
    const values: number[] = [],
      prior: number[] = []
    const groups = new Map<number, number[]>()
    const buckets: number[][] = dates.map(() => [])
    for (const [m, street, r] of rows) {
      const idx = Math.floor(m / 3)
      buckets[idx].push(r)
      nationalBuckets[idx].push(r)
      if (m >= first) {
        values.push(r)
        all.push(r)
        if (!groups.has(street)) groups.set(street, [])
        groups.get(street)!.push(r)
      } else if (m >= first - 12 && m < 12) {
        prior.push(r)
        allPrior.push(r)
      }
    }
    const previous = reliableMedian(prior)
    if (previous !== null && values.length) test.push({ rents: values, estimate: previous })
    if (values.length < 10) continue
    const [region, image, ref] = places[name]
    const summary = reportFor(name, values, options)
    const streets = [...groups]
      .filter(([, list]) => list.length >= 10)
      .map(([i, list]) =>
        reportFor(
          meta.streets[i].toLowerCase().replace(/\b[a-z]/g, (c) => c.toUpperCase()),
          list,
          options,
        ),
      )
      .sort((a, b) => a.rent - b.rent || b.n - a.n)
      .slice(0, 5)
    towns.push({
      ...summary,
      region,
      image,
      lower: quantile(values, 0.25),
      upper: quantile(values, 0.75),
      previous,
      streets,
      history: buckets.map(reliableMedian),
      route: rail.get(ref ?? name)!,
    })
  }
  towns.sort((a, b) => a.rent - b.rent || b.within / b.n - a.within / a.n || b.n - a.n)
  const national = reportFor('Singapore', all, options)
  const reference = quantile(allPrior.sort(asc), 0.5)
  let n = 0,
    local = 0,
    baseline = 0
  for (const { rents, estimate } of test)
    for (const rent of rents) {
      n++
      local += Math.abs(rent - estimate)
      baseline += Math.abs(rent - reference)
    }
  return {
    validation: { n, local: n ? local / n : 0, baseline: n ? baseline / n : 0 },
    options,
    towns,
    dates,
    total: all.length,
    national: national.rent,
    within: national.within,
    start: meta.months[first],
    end: meta.months[23],
    history: nationalBuckets.map(reliableMedian),
    excluded: Object.keys(places).length - towns.length,
    scenarios: [1, 2, 3, 4].map((people) => ({
      people,
      count: towns.filter((t) => t.rent <= people * options.budget).length,
    })),
  }
}
