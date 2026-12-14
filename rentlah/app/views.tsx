'use client'
import { useState } from 'react'
import {
  ArrowLeftRight,
  Download,
  TrainFront,
  Check,
  Plus,
  X,
  Scale,
  ChevronDown,
  ChartNoAxesCombined,
  Info,
} from 'lucide-react'
import {
  money,
  num,
  period,
  flatLabel,
  params,
  sourceLink,
  type Town,
  type Report,
  type Summary,
} from '../lib/model'
import { Modal, HeartButton, Photo, Difference, pct, stops } from './parts'

const delta = (t: Town) =>
  t.previous === null
    ? 'Limited data'
    : (t.rent > t.previous ? '+' : '') + ((t.rent / t.previous - 1) * 100).toFixed(1) + '%'
const range = (t: Town, people: number) => money(t.lower / people) + ' – ' + money(t.upper / people)
const transfers = (t: Town) =>
  t.route.changes === 0 ? 'Direct' : t.route.changes + ' transfer' + (t.route.changes === 1 ? '' : 's')
const colours: Record<string, string> = {
  NS: '#c23a48',
  CC: '#b17a11',
  CE: '#b17a11',
  CG: '#008361',
  EW: '#008361',
  DT: '#2a60bb',
  TE: '#875532',
  NE: '#7e4ebd',
}
const lineNames: Record<string, string> = {
  NS: 'North South',
  CC: 'Circle',
  CE: 'Circle branch',
  CG: 'Changi branch',
  EW: 'East West',
  DT: 'Downtown',
  TE: 'Thomson-East Coast',
  NE: 'North East',
}
export function TownCard({
  t,
  report,
  saved,
  toggle,
  select,
  focus,
}: {
  t: Town
  report: Report
  saved: boolean
  toggle: (name: string) => void
  select: () => void
  focus: (s: string) => void
}) {
  return (
    <article className="towncard" onMouseEnter={() => focus(t.name)} onMouseLeave={() => focus('')}>
      <button className="townbody" onFocus={() => focus(t.name)} onBlur={() => focus('')} onClick={select}>
        <Photo index={t.image} />
        <span className="description">
          <strong>{t.name}</strong>
          <span className="location">
            {t.region}
            <i /> <TrainFront size={15} />
            {stops(t.route.stops)}
          </span>
          <span className="pricing">
            <span>
              <b>{money(t.share)}</b> /mo
            </span>
            <Difference share={t.share} budget={report.options.budget} />
          </span>
        </span>
      </button>
      <HeartButton town={t.name} saved={saved} toggle={toggle} />
    </article>
  )
}

function Trend({ town: t, report: r }: { town?: Town; report: Report }) {
  const series = t ? [r.history, t.history] : [r.history]
  const amounts = series.flat().filter((n): n is number => n !== null)
  const low = Math.floor(Math.min(...amounts) / 100) * 100 - 100
  const high = Math.ceil(Math.max(...amounts) / 100) * 100 + 100
  const [active, set] = useState(7)
  const x = (i: number) => 6 + (i * 88) / 7,
    y = (v: number) => ((high - v) / (high - low)) * 85 + 8
  return (
    <div className="trend">
      <div className="split">
        <h3>Rent over time</h3>
        <span className="meta">3 months to {period(r.dates[active])}</span>
      </div>
      <div className="series">
        {series.map((arr, i) => (
          <span key={i}>
            <i />
            {i ? t?.name : 'Singapore'}{' '}
            <b>{arr[active] === null ? '–' : money(arr[active]! / r.options.people)}</b>
          </span>
        ))}
      </div>
      <div className="plot">
        <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          {series.map((arr, i) => (
            <path
              key={i}
              d={arr
                .map((v, j) =>
                  v === null ? '' : (j === 0 || arr[j - 1] === null ? 'M' : 'L') + x(j) + ',' + y(v),
                )
                .join(' ')}
              fill="none"
              stroke={i ? '#008474' : '#6584c1'}
              strokeWidth="2.6"
              vectorEffect="non-scaling-stroke"
            />
          ))}
        </svg>
        {r.dates.map((d, j) => (
          <button
            key={d}
            aria-label={period(d) + ' median per person'}
            className={j === active ? 'here' : ''}
            style={{ left: x(j) + '%' }}
            onMouseEnter={() => set(j)}
            onFocus={() => set(j)}
            onClick={() => set(j)}
          >
            {series.map((arr, i) =>
              arr[j] === null ? null : (
                <span key={i} style={{ top: y(arr[j]!) + '%', background: i ? '#008474' : '#6584c1' }} />
              ),
            )}
          </button>
        ))}
      </div>
      <div className="split meta">
        <span>{period(r.dates[0])}</span>
        <span>{period(r.dates[7])}</span>
      </div>
      <p className="note">
        Median monthly share in eight consecutive three-month periods. Gaps indicate fewer than 10 approvals.
      </p>
    </div>
  )
}
function Progress({ item }: { item: Summary }) {
  return (
    <div className="meter">
      <div style={{ width: pct(item) }} />
    </div>
  )
}
export function Details({
  t,
  report: r,
  close,
  toggle,
  saved,
  compare,
  added,
  full,
}: {
  t: Town
  report: Report
  close: () => void
  saved: boolean
  toggle: (s: string) => void
  compare: () => void
  added: boolean
  full: boolean
}) {
  const o = r.options
  return (
    <Modal title={t.name} close={close}>
      <div className="detailhead">
        <Photo index={t.image} />
        <div>
          <span className="meta">
            {t.region} · {flatLabel(o.flat)} HDB
          </span>
          <h2>
            {money(t.share)} <small>/ person per month</small>
          </h2>
          <Difference share={t.share} budget={o.budget} />
        </div>
        <HeartButton town={t.name} toggle={toggle} saved={saved} />
      </div>
      <p className="note">
        {money(t.rent)} median flat rent{' '}
        {o.people === 1 ? 'for one person' : 'split between ' + o.people + ' people'}. {period(r.start)} –{' '}
        {period(r.end)}.
      </p>
      <div className="section">
        <h3>How often did it fit?</h3>
        <p>
          <strong>{pct(t)}</strong> of approvals ({num(t.within)} of {num(t.n)}) were within {money(o.budget)}{' '}
          per person.
        </p>
        <Progress item={t} />
        <div className="facts">
          <div>
            <small>Middle 50% per person</small>
            <b>{range(t, o.people)}</b>
          </div>
          <div>
            <small>Median vs a year ago</small>
            <b>{delta(t)}</b>
          </div>
        </div>
      </div>
      <div className="section">
        <h3>
          <TrainFront size={18} />
          {stops(t.route.stops)} to {o.to}
          {t.route.stops > 0 ? ' · ' + transfers(t) : ''}
        </h3>
        {t.route.legs.map((l, i) => (
          <div key={i} className="leg">
            <span style={{ color: colours[l.line] }}>{lineNames[l.line]}</span>
            {l.start} to {l.end} · {stops(l.stops)}
          </div>
        ))}
        <p className="note">
          From {t.route.station} MRT, a reference point for this town. Excludes buses, walking and waiting.
        </p>
      </div>
      <div className="section">
        <Trend town={t} report={r} />
      </div>
      <div className="section">
        <h3>Streets to check first</h3>
        <p className="note">
          Up to five lowest median shares with at least 10 approvals. Historical rents only.
        </p>
        {!t.streets.length && <p>No street has enough records in this period.</p>}
        {t.streets.map((s) => (
          <div key={s.name} className="street">
            <span>
              {s.name}
              <small>
                {s.n} approvals · {pct(s)} in budget
              </small>
            </span>
            <b>{money(s.share)} /mo</b>
          </div>
        ))}
      </div>
      <div className="actions">
        <button className="link" onClick={close}>
          Back
        </button>
        <button className="primary" onClick={compare}>
          {added ? <Check size={18} /> : <Plus size={18} />}
          {added ? 'View comparison' : full ? 'Replace third town' : 'Add to compare'}
        </button>
      </div>
    </Modal>
  )
}

export function Compare({
  r,
  names,
  setNames,
  select,
}: {
  r: Report
  names: string[]
  setNames: (next: string[]) => void
  select: (name: string) => void
}) {
  const o = r.options
  const items = names.map((n) => r.towns.find((t) => t.name === n)).filter((a): a is Town => !!a)
  const rows: [string, (t: Town) => string][] = [
    ['Median share / month', (t) => money(t.share)],
    ['Whole flat', (t) => money(t.rent)],
    ['Within budget', (t) => pct(t)],
    ['Middle 50% / person', (t) => range(t, o.people)],
    ['Rental approvals', (t) => num(t.n)],
    ['Year-on-year change', delta],
    ['Starting station', (t) => t.route.station],
    ['MRT stops to ' + o.to, (t) => String(t.route.stops)],
    ['Transfers', transfers],
  ]
  const cheapest = [...items].sort((a, b) => a.share - b.share)[0]
  const costliest = [...items].sort((a, b) => b.share - a.share)[0]
  const gap = items.length > 1 ? (costliest.share - cheapest.share) * 12 : 0
  return (
    <section className="page">
      <div className="split">
        <h2>Compare towns</h2>
        <button className="link" onClick={() => setNames([])}>
          Clear all
        </button>
      </div>
      <p>Pick up to three towns to compare monthly costs and train routes.</p>
      <div className="selectors">
        {[0, 1, 2].map((i) => {
          const town = items[i]
          return (
            <div className="pick" key={i}>
              {town ? <Photo index={town.image} /> : <Plus size={20} />}
              <label>
                {town?.name || 'Add a town'} <ChevronDown size={16} />
                <select
                  value={town?.name || ''}
                  aria-label={'Choose town ' + (i + 1)}
                  onChange={(e) => {
                    const next = items.map((t) => t.name)
                    next[i] = e.target.value
                    setNames(next.filter(Boolean))
                  }}
                >
                  <option value="" disabled>
                    Choose a town
                  </option>
                  {[...r.towns]
                    .sort((a, b) => a.name.localeCompare(b.name))
                    .map((t) => (
                      <option disabled={items.includes(t) && town !== t} key={t.name}>
                        {t.name}
                      </option>
                    ))}
                </select>
              </label>
              {town && (
                <button
                  aria-label={'Remove ' + town.name}
                  className="icon"
                  onClick={() => setNames(items.filter((x) => x !== town).map((t) => t.name))}
                >
                  <X size={18} />
                </button>
              )}
            </div>
          )
        })}
      </div>
      {items.length > 1 && (
        <div className="callout">
          <Scale size={22} />
          <div>
            {gap > 0 ? (
              <>
                <b>{money(gap)} less per person over 12 months</b> in {cheapest.name} than {costliest.name},
                assuming rents stay at these medians. The routes to {o.to} have {cheapest.route.stops} and{' '}
                {costliest.route.stops} stops respectively.
              </>
            ) : (
              'These towns have the same median rent. Compare the range and transfers below.'
            )}
          </div>
        </div>
      )}
      {!!items.length && (
        <div className="tablewrap">
          <table>
            <thead>
              <tr>
                <th>{flatLabel(o.flat)} HDB</th>
                {items.map((t) => (
                  <th key={t.name}>
                    <button className="link" onClick={() => select(t.name)}>
                      {t.name}
                    </button>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(([label, fn]) => (
                <tr key={label}>
                  <th>{label}</th>
                  {items.map((t) => (
                    <td key={t.name}>
                      {fn(t)}
                      {label === 'Within budget' && <Progress item={t} />}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}

export function Insights({
  r,
  select,
  changePeople,
}: {
  r: Report
  select: (n: string) => void
  changePeople: (n: number) => void
}) {
  const o = r.options
  const [chosen, choose] = useState('')
  // Pareto frontier: keep the lowest rent for a given stop count only
  // if there is no cheaper or equal option with fewer stops.
  const frontier = r.towns.filter(
    (t) =>
      !r.towns.some(
        (b) =>
          b.share <= t.share &&
          b.route.stops <= t.route.stops &&
          (b.share < t.share || b.route.stops < t.route.stops),
      ),
  )
  const active = r.towns.find((t) => t.name === chosen) ?? r.towns[0]
  const min = Math.floor(Math.min(...r.towns.map((t) => t.share)) / 50) * 50 - 50,
    max = Math.ceil(Math.max(...r.towns.map((t) => t.share)) / 50) * 50 + 50
  const last = Math.max(...r.towns.map((t) => t.route.stops)) + 1
  const x = (t: Town) => (100 * (t.route.stops + 0.5)) / (last + 1)
  const y = (v: number) => (100 * (max - v)) / (max - min)
  const national = r.national / o.people
  return (
    <section className="page">
      <div className="split">
        <h2>Rental insights</h2>
        <a className="secondary" href={'/api/rentals?' + params(o) + '&format=csv'} download>
          <Download size={17} />
          Export CSV
        </a>
      </div>
      <p>
        Across {num(r.total)} Singapore {flatLabel(o.flat)} approvals,{' '}
        <b>{Math.round((r.within / r.total) * 100)}%</b> met your budget. The national median share was{' '}
        <b>{money(national)}</b> per month.
      </p>
      <div className="panels">
        <div className="panel large">
          <h3>
            <ArrowLeftRight size={19} />
            Rent vs commute
          </h3>
          <p>Each dot is a town. Along the teal line, paying less means travelling more stops.</p>
          <div className="scatter">
            <div className="axis">
              <span>{money(max)}</span>
              <span>{money((max + min) / 2)}</span>
              <span>{money(min)}</span>
            </div>
            {o.budget >= min && o.budget <= max && (
              <div className="cutoff" style={{ top: y(o.budget) + '%' }}>
                <small>Budget</small>
              </div>
            )}
            <svg
              width="100%"
              height="100%"
              viewBox="0 0 100 100"
              preserveAspectRatio="none"
              aria-hidden="true"
            >
              <polyline
                points={frontier.map((t) => x(t) + ',' + y(t.share)).join(' ')}
                fill="none"
                stroke="#008474"
                strokeWidth="2"
                vectorEffect="non-scaling-stroke"
              />
            </svg>
            {r.towns.map((t) => (
              <button
                key={t.name}
                className={
                  'point ' + (frontier.includes(t) ? 'efficient ' : '') + (active === t ? 'chosen' : '')
                }
                style={{ left: x(t) + '%', top: y(t.share) + '%' }}
                onMouseEnter={() => choose(t.name)}
                aria-label={t.name + ' ' + money(t.share) + ' ' + stops(t.route.stops)}
                onFocus={() => choose(t.name)}
                onClick={() => choose(t.name)}
              />
            ))}
            <div className="axisx">
              <span>0</span>
              <span>MRT stops to {o.to}</span>
              <span>{last}</span>
            </div>
          </div>
          <div className="split selection">
            <label>
              {active.name}
              <ChevronDown size={15} />
              <select
                aria-label="Explore a town"
                value={active.name}
                onChange={(e) => choose(e.target.value)}
              >
                {r.towns.map((t) => (
                  <option key={t.name}>{t.name}</option>
                ))}
              </select>
            </label>
            <button className="link" onClick={() => select(active.name)}>
              Town details
            </button>
          </div>
          <p>
            {money(active.share)} each · {stops(active.route.stops)} · {transfers(active)}.{' '}
            {frontier.includes(active)
              ? 'No town beats this combination of rent and stops.'
              : 'You could save money or stops without giving up the other benefit.'}
          </p>
          <small className="note">
            Transfers are shown separately. Some dots overlap. Use the town menu to see all of them.
          </small>
        </div>
        <div className="panel">
          <h3>
            <ChartNoAxesCombined size={20} />
            What if you shared?
          </h3>
          <p>Towns with a median at or below {money(o.budget)} each, keeping the same flat type.</p>
          {r.scenarios.map((s) => (
            <button
              className={'scenario ' + (s.people === o.people ? 'current' : '')}
              key={s.people}
              onClick={() => changePeople(s.people)}
            >
              <span>{s.people === 1 ? 'Solo' : s.people + ' people'}</span>
              <span className="meter">
                <span style={{ width: (100 * s.count) / r.towns.length + '%' }} />
              </span>
              <b>{s.count}</b>
            </button>
          ))}
          <p className="note">
            Choose a row to update the household. The calculation assumes an equal split and does not check
            occupancy rules.
          </p>
          <div className="section">
            <Trend report={r} />
          </div>
        </div>
      </div>
      {r.validation.n > 0 && (
        <div className="panel validation">
          <div>
            <h3>Does the town make a difference?</h3>
            <p>
              We used the same months a year earlier to estimate {num(r.validation.n)} later whole-flat rents.
              Using each town’s median instead of one Singapore-wide median{' '}
              {r.validation.local <= r.validation.baseline ? 'reduced' : 'increased'} the average absolute
              error by <b>{(Math.abs(r.validation.local / r.validation.baseline - 1) * 100).toFixed(1)}%</b>.
            </p>
            <p className="note">
              Both estimates use the same flat type. We tested towns with at least 10 earlier approvals. This
              checks past accuracy, not future rents.
            </p>
          </div>
          <div>
            <h3>Average error per flat</h3>
            {[
              ['Town', r.validation.local],
              ['Singapore', r.validation.baseline],
            ].map(([name, err]) => (
              <div className="errbar" key={name}>
                <span>{name}</span>
                <div className="meter">
                  <div
                    style={{
                      width: (100 * Number(err)) / Math.max(r.validation.local, r.validation.baseline) + '%',
                    }}
                  />
                </div>
                <b>{money(Number(err))}</b>
              </div>
            ))}
          </div>
        </div>
      )}
      <div className="panel">
        <h3>Where did the budget go furthest?</h3>
        <p>Highest share of past approvals within budget. Small samples can vary widely.</p>
        {[...r.towns]
          .sort((a, b) => b.within / b.n - a.within / a.n || b.n - a.n)
          .slice(0, 5)
          .map((t) => (
            <button className="rowstat" key={t.name} onClick={() => select(t.name)}>
              <b>{t.name}</b>
              <Progress item={t} />
              <b>{pct(t)}</b>
              <span>
                {num(t.within)} of {num(t.n)}
              </span>
            </button>
          ))}
      </div>
    </section>
  )
}

export function About({ r, close }: { r: Report; close: () => void }) {
  return (
    <Modal title="How RentLah works" close={close}>
      <div className="prose">
        <h3>Compare whole flats on one budget</h3>
        <p>
          Set your monthly rent limit per person, including yourself in the household. We divide each HDB
          whole-flat rent equally. The result is a planning estimate, not a bedroom listing. Utilities,
          deposits, fees and transport are extra.
        </p>
        <p>
          For your selection, the Singapore median of {money(r.national)} works out to{' '}
          {money(r.national / r.options.people)} each. Prices are in Singapore dollars and rounded for
          display. Budget checks use exact amounts.
        </p>
        <h3>Where the numbers come from</h3>
        <p>
          <a target="_blank" rel="noreferrer" href={sourceLink}>
            HDB rental approvals on data.gov.sg
          </a>{' '}
          are owner-declared and indicative. We use a fixed snapshot through {period(r.end)}, not live
          listings. Results cover {period(r.start)} to {period(r.end)}. The national median uses all{' '}
          {num(r.total)} relevant approvals, not an average of town medians.
        </p>
        <p>
          We require 10 approvals per town or street. That excludes {r.excluded} of 27 towns from these
          rankings. We keep repeated records because separate units can have identical rents. The middle 50%
          runs from the 25th to 75th percentile. Changes compare the same months one year earlier.
        </p>
        <h3>What counts as affordable?</h3>
        <p>
          A town qualifies if its median share fits your limit. The within-budget percentage counts actual
          approvals at or below your combined limit. It does not predict availability. Check{' '}
          <a
            target="_blank"
            rel="noreferrer"
            href="https://www.hdb.gov.sg/managing-my-home/home-ownership/renting-out-a-flat-or-bedrooms/renting-out-a-flat/eligibility"
          >
            HDB eligibility
          </a>{' '}
          and occupancy requirements before making plans.
        </p>
        <h3>Getting around</h3>
        <p>
          Each marker uses a reference MRT station, not a specific flat. Zoom to separate overlapping markers.
          We minimise stops plus three stop-equivalents per line change, breaking ties with fewer changes. The
          diagram uses a fixed{' '}
          <a
            href="https://github.com/elliotwutingfeng/singapore_train_station_coordinates"
            target="_blank"
            rel="noreferrer"
          >
            rail snapshot
          </a>{' '}
          through Hume and Punggol Coast. No buses, walking, service updates or schedules are included.
        </p>
        <h3>
          <Info size={17} />
          Sources and credits
        </h3>
        <p>
          Illustrations and neighbourhood images are AI-generated examples. They do not depict available
          flats. Contains information from HDB, LTA and URA, including Master Plan 2019 Region and Planning
          Area boundaries (No Sea), accessed via data.gov.sg and LTA DataMall under the{' '}
          <a href="https://data.gov.sg/open-data-licence" target="_blank" rel="noreferrer">
            Singapore Open Data Licence v1.0
          </a>
          . Boundaries are indicative. No government endorsement is implied.
        </p>
        <p>
          Greenery and water ©{' '}
          <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
            OpenStreetMap contributors
          </a>
          . Johor outline by{' '}
          <a href="/Johor-LICENSE.txt" target="_blank" rel="noreferrer">
            Atif Mustaffa
          </a>
          . This map is for area comparison only. Preferences and saved towns stay in this browser.
        </p>
      </div>
    </Modal>
  )
}
