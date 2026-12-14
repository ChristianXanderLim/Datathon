import two from '../data/2-ROOM.txt?raw'
import three from '../data/3-ROOM.txt?raw'
import four from '../data/4-ROOM.txt?raw'
import five from '../data/5-ROOM.txt?raw'
import executive from '../data/EXECUTIVE.txt?raw'
import info from '../data/info.json'
import type { Options, Flat } from './model'
import { analyse, type RecordSet } from './analysis'
const raw = { '2-ROOM': two, '3-ROOM': three, '4-ROOM': four, '5-ROOM': five, EXECUTIVE: executive }
const loaded = new Map<Flat, RecordSet>()
export function getReport(o: Options) {
  if (!loaded.has(o.flat)) loaded.set(o.flat, JSON.parse(raw[o.flat]))
  return analyse(loaded.get(o.flat)!, info, o)
}
