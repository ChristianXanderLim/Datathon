import rail from '../data/rail.json' with { type: 'json' }

export const lines = rail as unknown as Record<string, [string, number, number][]>
export const stations = [
  ...new Set(
    Object.values(lines)
      .flat()
      .map((s) => s[0]),
  ),
].sort()
export const types = ['2-ROOM', '3-ROOM', '4-ROOM', '5-ROOM', 'EXECUTIVE'] as const
export type Flat = (typeof types)[number]
export type Options = { people: number; budget: number; flat: Flat; months: number; to: string }
export const defaults: Options = { people: 3, budget: 1100, flat: '4-ROOM', months: 12, to: 'Raffles Place' }
export const regions = ['North', 'North-East', 'East', 'West', 'Central']
// Region, illustration index and local MRT reference where the names differ.
export const places: Record<string, [string, number, string?]> = {
  'Ang Mo Kio': ['North-East', 23],
  Bedok: ['East', 26],
  Bishan: ['Central', 10],
  'Bukit Batok': ['West', 11],
  'Bukit Merah': ['Central', 13, 'Redhill'],
  'Bukit Panjang': ['West', 1],
  'Bukit Timah': ['Central', 21, 'Beauty World'],
  Central: ['Central', 12, 'City Hall'],
  'Choa Chu Kang': ['West', 0],
  Clementi: ['West', 20],
  Geylang: ['Central', 14, 'Aljunied'],
  Hougang: ['North-East', 6],
  'Jurong East': ['West', 15],
  'Jurong West': ['West', 16, 'Boon Lay'],
  'Kallang / Whampoa': ['Central', 17, 'Kallang'],
  'Marine Parade': ['Central', 18],
  'Pasir Ris': ['East', 19],
  Punggol: ['North-East', 5],
  Queenstown: ['Central', 9],
  Sembawang: ['North', 4],
  Sengkang: ['North-East', 8],
  Serangoon: ['North-East', 22],
  Tampines: ['East', 24],
  Tengah: ['West', 7, 'Bukit Gombak'],
  'Toa Payoh': ['Central', 25],
  Woodlands: ['North', 2],
  Yishun: ['North', 3],
}
export const sourceLink = 'https://data.gov.sg/datasets/d_c9f57187485a850908655db0e8cfe651/view'
export const num = (n: number) => Math.round(n).toLocaleString('en-SG')
export const money = (n: number) => 'S$' + num(n)
export const flatLabel = (flat: Flat) => (flat === 'EXECUTIVE' ? 'Executive' : flat[0] + '-room')
export const period = (date: string) =>
  new Date(date + '-01T00:00:00Z').toLocaleDateString('en-GB', {
    timeZone: 'UTC',
    month: 'short',
    year: 'numeric',
  })
export function params(o: Options) {
  return new URLSearchParams(Object.entries(o).map(([k, v]) => [k, String(v)]))
}
export function parseQuery(query: URLSearchParams): Options {
  const v = (k: keyof Options) => query.get(k) ?? String(defaults[k])
  const people = Number(v('people')),
    budget = Number(v('budget')),
    flat = v('flat') as Flat,
    months = Number(v('months')),
    to = v('to')
  if (
    !Number.isInteger(people) ||
    people < 1 ||
    people > 4 ||
    !Number.isInteger(budget) ||
    budget < 100 ||
    budget > 10000 ||
    !types.includes(flat) ||
    ![3, 6, 12].includes(months) ||
    !stations.includes(to)
  )
    throw new Error('Check the budget, household, flat type, period and destination.')
  return { people, budget, flat, months, to }
}
export type Leg = { line: string; start: string; end: string; stops: number }
export type Route = { station: string; stops: number; changes: number; legs: Leg[] }
export type Summary = { name: string; rent: number; n: number; share: number; within: number }
export type Town = Summary & {
  lower: number
  upper: number
  region: string
  previous: number | null
  image: number
  streets: Summary[]
  history: (number | null)[]
  route: Route
}
export type Report = {
  validation: { n: number; local: number; baseline: number }
  options: Options
  start: string
  end: string
  dates: string[]
  total: number
  national: number
  within: number
  towns: Town[]
  excluded: number
  history: (number | null)[]
  scenarios: { people: number; count: number }[]
}
