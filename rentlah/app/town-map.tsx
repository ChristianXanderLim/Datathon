'use client'
import { useState, useEffect, useRef, useMemo } from 'react'
import { Plus, Minus, Maximize2, Minimize2, LocateFixed, Layers, ChevronDown } from 'lucide-react'
import { lines, num, type Town } from '../lib/model'
import { pct, stops } from './parts'

const coords = new Map(
  Object.values(lines)
    .flat()
    .map(([name, x, y]) => [name, [x, y]]),
)
const base = { x: 103.83, y: 1.353, z: 1 }
const priority = [
  'Bukit Panjang',
  'Woodlands',
  'Sembawang',
  'Yishun',
  'Sengkang',
  'Choa Chu Kang',
  'Hougang',
  'Punggol',
  'Bukit Batok',
  'Pasir Ris',
  'Bedok',
  'Jurong West',
  'Central',
  'Queenstown',
  'Ang Mo Kio',
  'Tampines',
  'Bishan',
  'Marine Parade',
  'Toa Payoh',
  'Clementi',
  'Jurong East',
  'Serangoon',
  'Bukit Merah',
  'Geylang',
  'Kallang / Whampoa',
  'Bukit Timah',
  'Tengah',
]
const labels: [string, number, number][] = [
  ['Changi', 103.991, 1.36],
  ['Tuas', 103.644, 1.313],
  ['Mandai', 103.793, 1.412],
  ['Seletar', 103.87, 1.414],
  ['Sentosa', 103.827, 1.251],
  ['Lim Chu Kang', 103.707, 1.435],
  ['Pulau Ubin', 103.962, 1.409],
  ['Boon Lay', 103.694, 1.315],
  ['Orchard', 103.827, 1.305],
  ['Singapore', 103.828, 1.337],
]
const clamp = (n: number, a: number, b: number) => Math.min(b, Math.max(a, n))
type View = typeof base
const modes = ['Rent per person', 'MRT stops', 'Within budget %']
export default function TownMap({
  towns,
  budget,
  focus,
  onSelect,
  about,
}: {
  towns: Town[]
  budget: number
  focus: string
  onSelect: (name: string) => void
  about: () => void
}) {
  const [view, move] = useState(base)
  const [expanded, expand] = useState(false)
  const [mode, setMode] = useState(0)
  const [size, resize] = useState({ w: 700, h: 510 })
  const [hover, highlight] = useState('')
  const ref = useRef<HTMLDivElement>(null)
  const drag = useRef<{ x: number; y: number; v: View } | null>(null)
  const active = hover || focus
  useEffect(() => {
    const el = ref.current!
    const ro = new ResizeObserver(([entry]) =>
      resize({ w: entry.contentRect.width, h: entry.contentRect.height }),
    )
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  useEffect(() => {
    if (!expanded) return
    const last = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && !document.querySelector('dialog[open]')) expand(false)
    }
    document.addEventListener('keydown', key)
    return () => {
      document.body.style.overflow = last
      document.removeEventListener('keydown', key)
    }
  }, [expanded])
  const { w, h } = size
  const scale = Math.min(Math.max(w / 0.397, Math.min((1.15 * w) / 0.397, h / 0.33)), h / 0.242) * view.z
  const px = (x: number) => w / 2 + (x - view.x) * scale
  const py = (y: number) => h / 2 + (view.y - y) * scale
  function setView(v: View) {
    move({ x: clamp(v.x, 103.6, 104.04), y: clamp(v.y, 1.21, 1.49), z: clamp(v.z, 1, 6) })
  }
  function zoom(f: number) {
    const z = clamp(view.z * f, 1, 6)
    setView(z === 1 ? base : { ...view, z })
  }
  const markers = useMemo(() => {
    const points: { t: Town; x: number; y: number; show: boolean }[] = []
    const ordered = towns.slice().sort((a, b) => priority.indexOf(a.name) - priority.indexOf(b.name))
    // Declutter only the overview. Centre the tip of each marker at its station.
    for (const t of ordered) {
      const [lon, lat] = coords.get(t.route.station)!
      const x = w / 2 + (lon - view.x) * scale,
        y = h / 2 + (view.y - lat) * scale
      const show = !points.some(
        (p) => p.show && Math.abs(p.x - x) < (mode === 1 ? 85 : 72) && Math.abs(p.y - y) < 53,
      )
      points.push({ t, x, y, show })
    }
    return points
  }, [w, h, view, towns, scale, mode])
  return (
    <div
      className={expanded ? 'mapbox expanded' : 'mapbox'}
      ref={ref}
      aria-label="Interactive Singapore rent map"
    >
      <div
        className="mapface"
        role="region"
        tabIndex={0}
        aria-label="Pan by dragging or using arrow keys"
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId)
          drag.current = { x: e.clientX, y: e.clientY, v: view }
        }}
        onPointerUp={() => (drag.current = null)}
        onLostPointerCapture={() => (drag.current = null)}
        onPointerMove={(e) => {
          const d = drag.current
          if (d)
            setView({ ...view, x: d.v.x + (d.x - e.clientX) / scale, y: d.v.y + (e.clientY - d.y) / scale })
        }}
        onKeyDown={(e) => {
          const k = e.key
          if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(k)) return
          e.preventDefault()
          setView({
            ...view,
            x: view.x + (k === 'ArrowRight' ? 60 : k === 'ArrowLeft' ? -60 : 0) / scale,
            y: view.y + (k === 'ArrowUp' ? 60 : k === 'ArrowDown' ? -60 : 0) / scale,
          })
        }}
      >
        <div
          className="base-map"
          style={{ left: px(103.55), top: py(1.53), width: scale * 0.55, height: scale * 0.34 }}
        />
        {labels.map(([label, lon, lat]) => {
          const x = px(lon),
            y = py(lat)
          if (markers.some((p) => p.show && Math.abs(p.x - x) < 70 && Math.abs(p.y - y) < 43)) return null
          return (
            <span
              key={label}
              className={'place ' + (label === 'Singapore' ? 'city' : '')}
              style={{ left: x, top: y }}
            >
              {label}
            </span>
          )
        })}
      </div>
      {markers.map(({ t, x, y, show }) => {
        const hot = active === t.name
        if ((!hot && !show) || x < 0 || x > w || y < 0 || y > h) return null
        const value = mode === 1 ? stops(t.route.stops) : mode === 2 ? pct(t) : '$' + num(t.share)
        return (
          <button
            key={t.name}
            title={t.name + ' · ' + value}
            style={{ left: x, top: y }}
            aria-label={t.name + ' ' + value}
            className={'pin ' + (t.share <= budget ? 'good ' : '') + (hot ? 'hot' : '')}
            onMouseEnter={() => highlight(t.name)}
            onMouseLeave={() => highlight('')}
            onClick={() => {
              highlight('')
              onSelect(t.name)
            }}
          >
            {value}
            <span>{t.name}</span>
          </button>
        )
      })}
      <label className="layer mapctl">
        <Layers size={17} />
        {modes[mode]}
        <ChevronDown size={15} />
        <select aria-label="Map layer" value={mode} onChange={(e) => setMode(+e.target.value)}>
          {modes.map((s, i) => (
            <option key={s} value={i}>
              {s}
            </option>
          ))}
        </select>
      </label>
      <button
        className="mapctl fullscreen"
        onClick={() => expand(!expanded)}
        aria-label={expanded ? 'Exit large map' : 'Expand map'}
      >
        {expanded ? <Minimize2 size={19} /> : <Maximize2 size={19} />}
      </button>
      <div className="maptools">
        <div className="mapctl">
          <button onClick={() => zoom(1.5)} disabled={view.z >= 6} aria-label="Zoom in">
            <Plus size={20} />
          </button>
          <button onClick={() => zoom(1 / 1.5)} disabled={view.z <= 1} aria-label="Zoom out">
            <Minus size={20} />
          </button>
        </div>
        <button className="mapctl" onClick={() => move(base)} aria-label="Reset map" title="Reset map">
          <LocateFixed size={19} />
        </button>
      </div>
      <div className="mapctl legend">
        <span>
          <i />
          Within budget
        </span>
        <span>
          <i />
          Over budget
        </span>
      </div>
      <div className="credits">
        <button onClick={about}>URA · LTA</button> ·{' '}
        <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
          © OpenStreetMap contributors
        </a>
      </div>
    </div>
  )
}
