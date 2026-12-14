'use client'
import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import {
  Wallet,
  Users,
  Building2,
  TrainFront,
  SlidersHorizontal,
  ChevronDown,
  X,
  Check,
  Heart,
  Search,
} from 'lucide-react'
import { type Options, type Town, money, flatLabel, types, stations, regions, defaults } from '../lib/model'

export const pct = (t: { within: number; n: number }) => Math.round((100 * t.within) / t.n) + '%'
export const stops = (n: number) => (n === 0 ? 'Same station' : n + ' stop' + (n === 1 ? '' : 's'))
export function Photo({ index }: { index: number }) {
  const i = index < 9 ? index : index - 9,
    cols = index < 9 ? 3 : 6
  return (
    <div
      className="photo"
      aria-hidden="true"
      style={{
        backgroundImage: 'url(/' + (index < 9 ? 'towns' : 'estates') + '.webp)',
        backgroundSize: cols * 102 + '% 306%',
        backgroundPosition:
          (((i % cols) * 102 + 1) / (cols * 102 - 100)) * 100 +
          '% ' +
          ((Math.floor(i / cols) * 102 + 1) / 206) * 100 +
          '%',
      }}
    />
  )
}
export function HeartButton({
  town,
  saved,
  toggle,
}: {
  town: string
  saved: boolean
  toggle: (name: string) => void
}) {
  return (
    <button
      className={'heart icon ' + (saved ? 'liked' : '')}
      aria-label={(saved ? 'Unsave ' : 'Save ') + town}
      aria-pressed={saved}
      onClick={() => toggle(town)}
    >
      <Heart size={21} fill={saved ? 'currentColor' : 'none'} />
    </button>
  )
}
export function Difference({ share, budget }: { share: number; budget: number }) {
  const v = budget - share
  return (
    <span className={'difference ' + (v < 0 ? 'over' : '')}>
      {!v ? 'On budget' : (Math.abs(v) < 1 ? '<S$1' : money(Math.abs(v))) + (v < 0 ? ' over' : ' under')}
    </span>
  )
}
export function Modal({
  title,
  close,
  children,
  wide = false,
}: {
  title: string
  close: () => void
  children: ReactNode
  wide?: boolean
}) {
  const ref = useRef<HTMLDialogElement>(null)
  const id = useId()
  useEffect(() => {
    const d = ref.current!
    d.showModal()
    const last = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      d.close()
      document.body.style.overflow = last
    }
  }, [])
  return (
    <dialog
      className={wide ? 'wide' : ''}
      ref={ref}
      onCancel={close}
      aria-labelledby={id}
      onClick={(e) => {
        if (e.target === ref.current) close()
      }}
    >
      <div className="inside">
        <div className="dialog-top">
          <h2 id={id}>{title}</h2>
          <button className="icon" onClick={close} aria-label="Close">
            <X size={22} />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  )
}
export type Filters = { region: string; max: number; direct: boolean; within: boolean; search: string }
export const empty: Filters = { region: 'All', max: 40, direct: false, within: false, search: '' }
export function applyFilters(towns: Town[], f: Filters, budget: number) {
  return towns.filter(
    (t) =>
      (f.region === 'All' || t.region === f.region) &&
      t.route.stops <= f.max &&
      (!f.direct || !t.route.changes) &&
      (!f.within || t.share <= budget) &&
      t.name.toLowerCase().includes(f.search.trim().toLowerCase()),
  )
}
export function MoreFilters({
  filters,
  change,
  close,
  towns,
  options,
}: {
  filters: Filters
  change: (f: Filters) => void
  close: () => void
  towns: Town[]
  options: Options
}) {
  const [f, set] = useState(filters)
  const count = applyFilters(towns, f, options.budget).length
  return (
    <Modal title="Filter towns" close={close}>
      <div className="section">
        <label className="input">
          <Search size={18} />
          <input
            placeholder="Search for a town"
            aria-label="Search for a town"
            value={f.search}
            onChange={(e) => set({ ...f, search: e.target.value })}
          />
        </label>
      </div>
      <div className="section">
        <h3>Region</h3>
        <div className="chips">
          {['All', ...regions].map((region) => (
            <button
              key={region}
              aria-pressed={region === f.region}
              className="pill"
              onClick={() => set({ ...f, region })}
            >
              {region}
            </button>
          ))}
        </div>
      </div>
      <div className="section">
        <label className="split">
          <strong>MRT stops to {options.to}</strong>
          <b>{f.max === 40 ? 'Any' : 'Up to ' + f.max}</b>
        </label>
        <input
          type="range"
          min={0}
          max={40}
          value={f.max}
          aria-label="Maximum stops"
          onChange={(e) => set({ ...f, max: Number(e.target.value) })}
        />
      </div>
      <div className="checks">
        <label>
          <input type="checkbox" checked={f.direct} onChange={() => set({ ...f, direct: !f.direct })} />
          No MRT transfers
        </label>
        <label>
          <input type="checkbox" checked={f.within} onChange={() => set({ ...f, within: !f.within })} />
          Only towns within my budget
        </label>
      </div>
      <div className="actions">
        <button className="link" onClick={() => set(empty)}>
          Clear filters
        </button>
        <button
          className="primary"
          onClick={() => {
            change(f)
            close()
          }}
        >
          Show {count} {count === 1 ? 'town' : 'towns'}
        </button>
      </div>
    </Modal>
  )
}
function Budget({ value, save }: { value: number; save: (amount: number) => void }) {
  const [s, set] = useState(String(value))
  return (
    <form
      className="budget"
      onSubmit={(e) => {
        e.preventDefault()
        save(Number(s))
      }}
    >
      <label htmlFor="amount">Monthly rent per person</label>
      <div className="input">
        <b>S$</b>
        <input
          id="amount"
          type="number"
          min="100"
          max="10000"
          required
          autoFocus
          value={s}
          onChange={(e) => set(e.target.value)}
        />
      </div>
      <input
        type="range"
        min="400"
        max="5000"
        step="50"
        aria-label="Budget slider"
        value={Number(s)}
        onChange={(e) => set(e.target.value)}
      />
      <div className="split meta">
        <span>S$400</span>
        <span>S$5,000</span>
      </div>
      <button className="primary">Apply budget</button>
    </form>
  )
}
function Destination({ value, save }: { value: string; save: (to: string) => void }) {
  const [s, set] = useState('')
  const popular = ['Raffles Place', 'Kent Ridge', 'Boon Lay', 'Bras Basah', 'one-north', 'Punggol Coast']
  const results = (s ? stations : [...popular, ...stations.filter((x) => !popular.includes(x))]).filter((t) =>
    t.toLowerCase().includes(s.toLowerCase().trim()),
  )
  return (
    <>
      <label className="input search">
        <Search size={17} />
        <input
          type="search"
          autoFocus
          aria-label="Search MRT stations"
          placeholder="Search MRT stations"
          value={s}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      <div className="stationlist">
        {!s && <small>Popular destinations</small>}
        {!results.length && <p>No station found</p>}
        {results.map((t, i) => (
          <div key={t}>
            {!s && i === popular.length && <small>Other stations</small>}
            <button className="option" onClick={() => save(t)}>
              {t}
              {t === value && <Check size={17} />}
            </button>
          </div>
        ))}
      </div>
    </>
  )
}
export function Controls({
  o,
  set,
  more,
  n,
}: {
  o: Options
  set: (value: Options) => void
  more: () => void
  n: number
}) {
  const [open, toggle] = useState('')
  const bar = useRef<HTMLDivElement>(null)
  useEffect(() => {
    function outside(e: PointerEvent) {
      if (!bar.current?.contains(e.target as Node)) toggle('')
    }
    function escape(e: KeyboardEvent) {
      if (e.key === 'Escape') toggle('')
    }
    document.addEventListener('pointerdown', outside)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', outside)
      document.removeEventListener('keydown', escape)
    }
  }, [])
  const choose = (opts: Partial<Options>) => {
    set({ ...o, ...opts })
    toggle('')
  }
  const fields = [
    {
      label: 'Monthly budget',
      val: money(o.budget),
      unit: '/ person',
      ico: Wallet,
      pop: <Budget value={o.budget} save={(budget) => choose({ budget })} />,
    },
    {
      label: 'Household size',
      val: o.people === 1 ? 'Just me' : o.people + ' people',
      ico: Users,
      pop: (
        <>
          {[1, 2, 3, 4].map((people) => (
            <button className="option" key={people} onClick={() => choose({ people })}>
              {people === 1 ? 'Just me' : people + ' people'}
              {people === o.people && <Check size={17} />}
            </button>
          ))}
          <p className="meta">Include yourself. Rent is split equally.</p>
        </>
      ),
    },
    {
      label: 'Flat type',
      val: flatLabel(o.flat) + ' HDB',
      ico: Building2,
      pop: (
        <>
          {types.map((flat) => (
            <button className="option" key={flat} onClick={() => choose({ flat })}>
              {flatLabel(flat)} HDB{flat === o.flat && <Check size={17} />}
            </button>
          ))}
          <p className="meta">The HDB room count includes the living room.</p>
        </>
      ),
    },
    {
      label: 'Commute to',
      val: o.to,
      ico: TrainFront,
      pop: <Destination value={o.to} save={(to) => choose({ to })} />,
    },
  ]
  return (
    <div className="controls" ref={bar}>
      {fields.map(({ label, val, unit, ico: Icon, pop }) => (
        <div className="field" key={label}>
          <button
            className="fieldbtn"
            aria-expanded={open === label}
            onClick={() => toggle(open === label ? '' : label)}
          >
            <Icon className="fieldicon" size={23} />
            <span>
              <span className="fieldlabel">{label}</span>
              <span className="fieldvalue">
                {val} {unit && <small>{unit}</small>}
              </span>
            </span>
            <ChevronDown size={17} className="chev" />
          </button>
          {open === label && <div className="popup">{pop}</div>}
        </div>
      ))}
      <button
        className="primary filters"
        onClick={() => {
          toggle('')
          more()
        }}
      >
        <SlidersHorizontal size={19} />
        Filters{n > 0 ? ' (' + n + ')' : ''}
      </button>
    </div>
  )
}
export function useOptions(initial: Options) {
  const [o, setO] = useState(initial)
  useEffect(() => {
    try {
      const value = localStorage.getItem('rentlah-options')
      if (value) setO({ ...defaults, ...JSON.parse(value) })
    } catch {}
  }, [])
  return [
    o,
    (next: Options) => {
      setO(next)
      try {
        localStorage.setItem('rentlah-options', JSON.stringify(next))
      } catch {}
    },
  ] as const
}
