import { parseQuery } from '../../../lib/model'
import { getReport } from '../../../lib/source'
export const dynamic = 'force-dynamic'
export async function GET(req: Request) {
  const query = new URL(req.url).searchParams
  let options
  try {
    options = parseQuery(query)
  } catch {
    return Response.json({ error: 'Invalid rental options' }, { status: 400 })
  }
  const report = getReport(options)
  if (query.get('format') === 'csv') {
    const rows = report.towns.map((t) => [
      t.name,
      t.region,
      options.flat,
      report.start,
      report.end,
      options.people,
      options.budget,
      t.n,
      t.rent,
      t.share.toFixed(2),
      t.lower,
      t.upper,
      t.within,
      t.previous,
      t.route.station,
      options.to,
      t.route.stops,
      t.route.changes,
    ])
    const header =
      'town,region,flat_type,from,to,people,budget_sgd,approvals,median_rent_sgd,share_sgd,p25_whole,p75_whole,in_budget_count,prior_year_median,station,destination,stops,transfers'
    return new Response([header, ...rows.map((row) => row.join(','))].join('\r\n'), {
      headers: {
        'Content-Type': 'text/csv;charset=utf-8',
        'Content-Disposition': 'attachment; filename="rentlah-' + options.flat + '-' + report.end + '.csv"',
      },
    })
  }
  return Response.json(report)
}
