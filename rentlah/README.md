# RentLah

Where can a student or new graduate afford a whole HDB flat with friends, without taking too many MRT stops to work or class?

RentLah turns historical Singapore rental approvals into per-person comparisons. Choose a monthly budget, number of people, flat type and destination MRT station. Explore the map, save towns locally, compare up to three options or open Insights for the rent–commute trade-off, the cost of sharing, a historical validation test and CSV export.

## Run locally

Use Node.js 24 with npm. In this directory run

```sh
npm ci
npm run dev
```

Open the local address printed by the dev server. The data, font, map and illustrations are bundled. No database, keys or paid map services are required. For validation and a production build run

```sh
npm test
npm run typecheck
npm run build
```

The app uses React and TypeScript with Vinext and a Cloudflare Workers backend. The project runs independently of the repository's root Python file.

## A 90-second demo

1. Start with S$1,100 each for three people sharing a four-room flat and travelling to Raffles Place. Eleven towns have a qualifying median in the August 2025 to July 2026 sample.
2. Open Bukit Panjang. A S$3,000 median rent works out to S$1,000 per person. Of 427 approvals, 381 met the limit. Look at the middle 50% and the street breakdown before treating the median as typical.
3. Compare Bukit Panjang with Bedok. Bedok costs S$100 more each month but cuts six MRT stops and avoids a change. The annual rent difference is S$1,200 per person if medians hold.
4. Change the destination to Kent Ridge, or lower the budget to S$1,000 each. See how the trade-off changes under Insights. Use the household chart to test different ways of splitting rent.
5. Show the validation panel. Last year's local medians reduced average absolute error by 17.5% against a national benchmark in this four-room sample. This is a retrospective comparison, not a forecast.

## Methods

- **Population.** Owner-declared whole-flat rental approvals from the HDB series. The source snapshot has 206,942 rows from January 2021 to July 2026. We retain the latest 24 complete months in that snapshot and five flat categories (2-room through executive), yielding 75,385 approvals. The one-room category is too sparse for this product. An approval is not a currently available property. A four-room flat does not mean four bedrooms.
- **Unit of analysis.** One approval. We retain repeated attributes because there is no unit identifier. The pipeline strips the block and indexes each street. Prices are in Singapore dollars. Rent excludes fees, utilities, deposits and travel costs. Sharing assumes equal contributions and makes no eligibility or occupancy determination.
- **Estimation.** For 3, 6 or 12 months ending in July 2026, group by flat type and town. Median and quartiles use linear interpolation at p × (n−1) after sorting. Divide by household size. Test the exact amount against the budget before display rounding. Per-town fit is the number of approvals at or below the combined budget divided by total approvals. This historical proportion is not a probability of finding a listing. Only groups with 10 or more observations appear in town, street and trend views. National figures pool individual approvals, including smaller groups.
- **Routing.** We use one station per town and 143 named MRT stations. A graph search keeps the arrival line in its state and minimises station hops plus three per transfer, then breaks ties on fewer changes. The transfer penalty is a modelling choice. The Changi and Marina Bay branches are separate services. No LRT, buses, walking or waiting. A station is a proxy and does not represent every address. Direct routes and stops refer to the selected path. The frontier highlights towns where no other town has both lower or equal rent and fewer or equal stops with at least one strict improvement.
- **Validation.** Estimate each rent with either its town median or the national median for the same flat type and months one year earlier. Include a test record only if that town had at least 10 prior approvals. No later prices enter either estimate. Compare mean absolute errors on the identical held-out records. For four-room flats the training period is August 2024 to July 2025 and the test period August 2025 to July 2026. MAE was S$336.53 locally versus S$408.12 nationally on 13,621 of 13,627 approvals. Differences in location, condition, furnishing and unit size remain unmodelled. Results can change by period and flat type.
- **Scope.** Region, text, transfers, max stops and within-budget filters affect Explore. Insights and CSV cover all qualifying towns for the selected flat type and period. Saved towns and choices use browser local storage. No account is required by the app itself.

## Project structure

- `app/` contains the server-rendered entry, interactive map, cards, filters, comparisons and charts.
- `app/api/rentals/route.ts` serves JSON or CSV. Try `/api/rentals?budget=1100&people=3&flat=4-ROOM&months=12&to=Raffles%20Place`. Append `&format=csv` for a spreadsheet. Budgets are integers from S$100 to S$10,000, people range from 1 to 4, periods are 3, 6 or 12 months, and stations are validated against the graph. Invalid input returns HTTP 400.
- `lib/analysis.ts` implements routing, aggregations, quartiles and the holdout experiment. `lib/source.ts` loads only the requested category into memory on first use.
- `tests/analysis.test.mjs` checks the fixed snapshot, route connectivity, valid periods and flat types, small samples, unrounded shares, validation and bad queries.

## Reproduce the data

Download the [pinned HDB CSV mirror](https://github.com/thealoyng/PropertyDecisionSupport/blob/4c66b0bf09a72a94845bfe2819df4b186be7bbc5/data/rental/hdb_rental_transactions.csv) or a newer CSV from the [original HDB dataset](https://data.gov.sg/datasets/d_c9f57187485a850908655db0e8cfe651/view). Run `python scripts/import-rents.py path/to/file.csv` with Python 3.10 or later. It uses only the standard library. Verify the final month is complete. The source hash is in `data/info.json`. A refreshed snapshot needs updated regression expectations and demo figures. The compact files store month index, street index and monthly rent grouped by town.

## Credits

Contains information from the Housing & Development Board (Renting Out of Flats from Jan 2021), Land Transport Authority (Road Section Line, May 2017) and Urban Redevelopment Authority (Master Plan 2019 Region and Planning Area boundaries, No Sea). These datasets are available under the [Singapore Open Data Licence v1.0](https://data.gov.sg/open-data-licence) and [LTA DataMall licence](https://datamall.lta.gov.sg/content/datamall/en/SingaporeOpenDataLicence.html). Boundaries are indicative. The project is independent and has no government endorsement.

- [Wu Tingfeng's train station coordinates](https://github.com/elliotwutingfeng/singapore_train_station_coordinates), derived from URA and LTA. The route graph is a static snapshot covering Hume and Punggol Coast, not live operations.
- [URA boundary conversion](https://github.com/joshuaadela/singapore-json-maps), [road layer mirror](https://github.com/namkyodai/2022-UrbanComputation-SUTD/tree/main/notes/sg-gis/GEOSPATIAL), [Johor outline](https://github.com/atifmustaffa/malaysia-geojson) under the included MIT notice. The rendered map is for context only.
- Park and water layers © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via [BBBike extracts](https://github.com/tinytinydev/SMT202_IntergenerationalHub_Analysis/tree/main/GIS/shapefile/BBBike), ODbL 1.0.
- DM Sans from [Google Fonts](https://github.com/google/fonts/tree/main/ofl/dmsans), SIL OFL notice in public. Lucide icons. AI-generated banner and neighbourhood imagery are illustrative, not property listings or verified photographs of each town.
