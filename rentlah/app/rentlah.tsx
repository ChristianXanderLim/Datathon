'use client'
import { useState, useEffect, useRef } from 'react'
import {
  Heart,
  Compass,
  Scale,
  ChartNoAxesColumn,
  CircleHelp,
  ChevronDown,
  ArrowUpDown,
  X,
  Database,
  RotateCcw,
  MapIcon,
  List,
  SlidersHorizontal,
} from 'lucide-react'
import { defaults, params, period, num, flatLabel, sourceLink, type Report, type Options } from '../lib/model'
import { Controls, empty, MoreFilters, applyFilters, type Filters, useOptions } from './parts'
import { About, Details, Insights, Compare, TownCard } from './views'
import TownMap from './town-map'

const nav = [
  { name: 'Explore', icon: Compass },
  { name: 'Compare', icon: Scale },
  { name: 'Insights', icon: ChartNoAxesColumn },
]
const sorts = ['Lowest rent', 'Fewest stops', 'Most within budget', 'Most approvals']
function useList(key: string, initial: string[]) {
  const [list, set] = useState(initial)
  useEffect(() => {
    try {
      const cached = JSON.parse(localStorage.getItem(key) ?? 'null')
      if (Array.isArray(cached)) set(cached.filter((n) => typeof n === 'string'))
    } catch {}
  }, [key])
  return [
    list,
    (a: string[]) => {
      set(a)
      try {
        localStorage.setItem(key, JSON.stringify(a))
      } catch {}
    },
  ] as const
}
export default function RentLah({ initial }: { initial: Report }) {
  const [page, setPage] = useState('Explore')
  const [options, setOptions] = useOptions(initial.options)
  const [r, report] = useState(initial)
  const [error, fail] = useState(false)
  const [reload, retry] = useState(0)
  const [modal, open] = useState('')
  const [filters, filter] = useState<Filters>(empty)
  const [sort, order] = useState(sorts[0])
  const [focused, focus] = useState('')
  const [map, mobileMap] = useState(false)
  const [saved, setSaved] = useList('rentlah-saved', [])
  const [compare, setCompare] = useList('rentlah-compare', ['Bukit Panjang', 'Bedok'])
  const [selected, select] = useState('')
  const first = useRef(true)
  const busy = params(options).toString() !== params(r.options).toString()
  useEffect(() => {
    if (first.current) {
      first.current = false
      return
    }
    const ctl = new AbortController()
    fail(false)
    if (params(options).toString() !== params(r.options).toString()) {
      fetch('/api/rentals?' + params(options), { signal: ctl.signal })
        .then((res) => {
          if (!res.ok) throw Error()
          return res.json()
        })
        .then((data) => {
          if (!ctl.signal.aborted) report(data as Report)
        })
        .catch(() => {
          if (!ctl.signal.aborted) fail(true)
        })
    }
    return () => ctl.abort()
  }, [options, reload])
  function change(o: Options) {
    setOptions(o)
    focus('')
  }
  function reset() {
    change(defaults)
    filter(empty)
    order(sorts[0])
  }
  function go(s: string) {
    setPage(s)
    mobileMap(false)
    focus('')
    select('')
    window.scrollTo({ top: 0 })
  }
  function toggle(name: string) {
    setSaved(saved.includes(name) ? saved.filter((s) => s !== name) : [...saved, name])
  }
  const t = r.towns.find((t) => t.name === selected)
  const visible = applyFilters(r.towns, filters, r.options.budget)
  if (sort === sorts[1])
    visible.sort((a, b) => a.route.stops - b.route.stops || a.route.changes - b.route.changes)
  if (sort === sorts[2]) visible.sort((a, b) => b.within / b.n - a.within / a.n)
  if (sort === sorts[3]) visible.sort((a, b) => b.n - a.n)
  const count = visible.filter((t) => t.share <= r.options.budget).length
  const fastest = visible
    .filter((t) => t.share <= r.options.budget)
    .sort(
      (a, b) => a.route.stops - b.route.stops || a.route.changes - b.route.changes || a.share - b.share,
    )[0]
  const rows = page === 'Saved' ? r.towns.filter((t) => saved.includes(t.name)) : visible
  const applied = (Object.keys(empty) as (keyof Filters)[]).filter((k) => filters[k] !== empty[k])
  const dataNote = (
    <span className="source">
      <Database size={14} /> {num(r.total)} {flatLabel(r.options.flat)} approvals <i /> {period(r.start)} –{' '}
      {period(r.end)}
    </span>
  )
  function add() {
    if (t && !compare.includes(t.name))
      setCompare([...compare.filter((n) => r.towns.some((x) => x.name === n)).slice(0, 2), t.name])
    go('Compare')
  }
  return (
    <>
      <header>
        <div className="wrap headerin">
          <button className="brand" onClick={() => go('Explore')}>
            <img src="/favicon.svg" alt="" />
            Rent<span>Lah</span>
          </button>
          <nav aria-label="Main navigation">
            {nav.map(({ name, icon: Icon }) => (
              <button key={name} aria-current={page === name ? 'page' : undefined} onClick={() => go(name)}>
                <Icon size={18} />
                {name}
              </button>
            ))}
          </nav>
          <div className="usernav">
            <button className="help" aria-label="How it works" onClick={() => open('about')}>
              <CircleHelp size={19} />
              <span>How it works</span>
            </button>
            <button
              className="secondary saved"
              aria-pressed={page === 'Saved'}
              onClick={() => go(page === 'Saved' ? 'Explore' : 'Saved')}
            >
              <Heart size={18} fill={saved.length ? 'currentColor' : 'none'} /> Saved
              {saved.length > 0 && ' (' + saved.length + ')'}
            </button>
          </div>
        </div>
      </header>
      <main>
        <div className="hero">
          <div className="art" />
          <div className="wrap herotext">
            <h1>
              Find your rental <em>sweet spot</em>
            </h1>
            <p>Compare HDB rents and MRT commutes across Singapore.</p>
          </div>
        </div>
        <div className="wrap main">
          <Controls
            o={options}
            set={change}
            n={page === 'Explore' ? applied.length : 0}
            more={() => {
              open('more')
            }}
          />
          {error && (
            <div className="callout">
              Couldn’t load your rental comparison.{' '}
              <button className="link" onClick={() => retry(reload + 1)}>
                Retry
              </button>
              <button className="link" onClick={reset}>
                Reset
              </button>
            </div>
          )}
          <div aria-live="polite" className="status">
            {busy && !error ? 'Updating rents…' : ''}
          </div>
          <div className={busy ? 'pending' : ''} aria-busy={busy}>
            {page === 'Explore' && (
              <div className="mobilemode">
                <button className={!map ? 'on' : ''} onClick={() => mobileMap(false)}>
                  <List size={16} />
                  List
                </button>
                <button className={map ? 'on' : ''} onClick={() => mobileMap(true)}>
                  <MapIcon size={16} />
                  Map
                </button>
              </div>
            )}
            {page === 'Insights' ? (
              <Insights r={r} select={select} changePeople={(people) => change({ ...options, people })} />
            ) : page === 'Compare' ? (
              <Compare names={compare} setNames={setCompare} select={select} r={r} />
            ) : (
              <>
                {page === 'Explore' && applied.length > 0 && (
                  <div className="applied">
                    <SlidersHorizontal size={16} />
                    {applied.map((k) => (
                      <button key={k} className="pill" onClick={() => filter({ ...filters, [k]: empty[k] })}>
                        {
                          {
                            within: 'Within budget',
                            max: 'Up to ' + filters.max + ' stops',
                            region: filters.region,
                            search: filters.search,
                            direct: 'No transfers',
                          }[k]
                        }
                        <X size={14} />
                      </button>
                    ))}
                    <button className="link" onClick={() => filter(empty)}>
                      Clear all
                    </button>
                  </div>
                )}
                <div className={'results ' + (map ? 'mapmode ' : '') + (page === 'Saved' ? 'savedpage' : '')}>
                  <section className="resultslist">
                    <div className="listhead split">
                      <h2>
                        {page === 'Saved'
                          ? 'Saved towns'
                          : count === 1
                            ? '1 town in budget'
                            : count + ' towns in budget'}
                      </h2>
                      {page === 'Explore' ? (
                        <label className="sort">
                          <ArrowUpDown size={16} />
                          {sort}
                          <ChevronDown size={15} />
                          <select
                            aria-label="Sort towns"
                            value={sort}
                            onChange={(e) => order(e.target.value)}
                          >
                            {sorts.map((k) => (
                              <option key={k}>{k}</option>
                            ))}
                          </select>
                        </label>
                      ) : (
                        <button className="link" onClick={() => go('Explore')}>
                          Explore towns
                        </button>
                      )}
                    </div>
                    {page === 'Saved' && (
                      <p>
                        Saved on this device.{' '}
                        {saved.length - rows.length > 0
                          ? saved.length -
                            rows.length +
                            ' saved town(s) have too few approvals with these settings.'
                          : ''}
                      </p>
                    )}
                    {page === 'Explore' && !count && rows.length > 0 && (
                      <div className="callout">
                        No town’s median fits this budget. Try a smaller flat or a larger household, or
                        explore the alternatives below.
                      </div>
                    )}
                    <div className="cards">
                      {rows.map((t, i) => (
                        <div key={t.name}>
                          {page === 'Explore' && i === count && sort === sorts[0] && (
                            <h3 className="overheading">Above budget</h3>
                          )}
                          <TownCard
                            t={t}
                            report={r}
                            saved={saved.includes(t.name)}
                            toggle={toggle}
                            select={() => select(t.name)}
                            focus={focus}
                          />
                        </div>
                      ))}
                    </div>
                    {!rows.length && (
                      <div className="empty">
                        {page === 'Saved' ? (
                          <>
                            <Heart size={28} />
                            <h3>No saved towns to show</h3>
                            <p>Tap the heart on a town to keep it here.</p>
                            <button className="primary" onClick={() => go('Explore')}>
                              Explore towns
                            </button>
                          </>
                        ) : (
                          <>
                            <h3>No matching towns</h3>
                            <p>Try a different region, route or flat type.</p>
                            <button className="secondary" onClick={reset}>
                              <RotateCcw size={16} />
                              Reset filters
                            </button>
                          </>
                        )}
                      </div>
                    )}
                  </section>
                  {page === 'Explore' && (
                    <aside className="mapcol">
                      <TownMap
                        towns={visible}
                        budget={r.options.budget}
                        focus={focused}
                        onSelect={select}
                        about={() => open('about')}
                      />
                      <div className="split caption">
                        {dataNote}
                        <button className="link" onClick={() => open('about')}>
                          Methodology
                        </button>
                      </div>
                      <p className="note">
                        Median monthly share of a whole flat, split equally. Zoom for more pins.
                      </p>
                      {fastest && (
                        <button className="tip" onClick={() => select(fastest.name)}>
                          <Compass size={20} />
                          <span>
                            <b>Fewest stops within budget</b>
                            <span>
                              {fastest.name} · {fastest.route.stops} stops to {r.options.to} · S$
                              {num(fastest.share)} each
                            </span>
                          </span>
                          <ChevronDown size={18} />
                        </button>
                      )}
                    </aside>
                  )}
                </div>
              </>
            )}
          </div>
          <footer>
            <div>
              {dataNote}
              <span>Historical whole-flat rents, not available rooms. Images are illustrative.</span>
            </div>
            <div>
              <label>
                Rental period
                <select
                  aria-label="Rental period"
                  value={options.months}
                  onChange={(e) => change({ ...options, months: Number(e.target.value) })}
                >
                  {[3, 6, 12].map((m) => (
                    <option value={m} key={m}>
                      {m} months
                    </option>
                  ))}
                </select>
              </label>
              <a href={sourceLink} target="_blank" rel="noreferrer">
                HDB data
              </a>
              <button className="link" onClick={() => open('about')}>
                Methodology
              </button>
            </div>
          </footer>
        </div>
      </main>
      {modal === 'more' && (
        <MoreFilters
          filters={filters}
          change={(f) => {
            filter(f)
            if (page !== 'Explore') go('Explore')
          }}
          close={() => open('')}
          towns={r.towns}
          options={r.options}
        />
      )}
      {modal === 'about' && <About r={r} close={() => open('')} />}
      {t && (
        <Details
          t={t}
          report={r}
          close={() => select('')}
          saved={saved.includes(t.name)}
          toggle={toggle}
          compare={add}
          full={compare.filter((n) => r.towns.some((x) => x.name === n)).length >= 3}
          added={compare.includes(t.name)}
        />
      )}
    </>
  )
}
