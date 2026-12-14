import { defaults } from '../lib/model'
import { getReport } from '../lib/source'
import RentLah from './rentlah'

export default function Home() {
  return <RentLah initial={getReport(defaults)} />
}
