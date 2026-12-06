# Kenya Health Facility Landscape Analysis

A Streamlit dashboard and data pipeline that turns Social Health Authority (SHA) facility lists into county-level insight on how health facilities are distributed across Kenya's 47 counties. It was built as an undergraduate research project at The Co-operative University of Kenya (BSc Data Science).

## What it does

- Extracts facility lists and payment tables from SHA PDFs and cleans them into CSVs.
- Geocodes facilities (OpenStreetMap Nominatim / ArcGIS via `geopy`) so they can be mapped.
- Joins facilities to KNBS county population to compute facilities per 10,000 people.
- Lets you explore, map, compare and rank counties in an interactive dashboard.

## Data

| Dataset | Facilities |
|---|---|
| County government | 2,916 |
| Private | 2,939 |
| Faith-based (FBOs) | 389 |
| Community hospitals | 12 |
| NGOs | 11 |
| Rehabilitation | 5 |
| Institutional | 5 |
| Government of Kenya | 3 |
| **Total** | **6,280** |

Also included: SHA facility payment analysis (453 vendors) and KNBS county population (47 counties).

**Scope note:** these are facilities *contracted by SHA*, not the full Kenya Master Health Facility List (KMHFL). County counts reflect contracting, not total facility supply.

## Repository layout

```
APP/            Streamlit app (app.py + pages/), the CSVs the app reads, assets
  county_utils.py   shared county-name normaliser used for joins
DATA/
  SOURCE DATA/      original SHA PDFs and extracted text
  CLEANED DATA (CSV)/  ETL output (+ GEOCODED/)
  DATABASE/         SQLite copy of the cleaned tables (SQLITE3.py builds it)
ETL/            pdf_to_txt.py, pdf_to_csv.py
DOCUMENTATION/  proposal, final report, presentation
SCREENSHOTS/    dashboard screenshots
```

## Run the dashboard

Run from the repository root (the app uses root-relative paths):

```bash
pip install -r APP/requirements.txt
streamlit run APP/app.py
```

Pages: data exploration, geocoder, charts and metrics (map, county drilldown, comparison), and county performance. The performance page reads data loaded by the metrics page, so open that one first.

## Rebuild the data (optional)

```bash
pip install -r ETL/requirements.txt
python ETL/pdf_to_txt.py     # PDFs -> text
python ETL/pdf_to_csv.py     # text -> cleaned CSVs in DATA/CLEANED DATA (CSV)/
python DATA/DATABASE/SQLITE3.py   # optional: load CSVs into SQLite
```

The app reads from `APP/CLEANED DATA (CSV)/`, so copy refreshed CSVs there. Geocoding is done in the app's Geocoder page, which offers the result as a download; place the downloaded CSVs in `APP/CLEANED DATA (CSV)/GEOCODED/`, which is where the metrics page reads them.

## Known limitations

- **Geocoding is unvalidated.** Every facility is marked "Success", but there is no check that a point falls inside its stated county, and some points are county-level fallbacks.
- **Population** comes from census estimates and may lag current demographics.
- **Presence, not capacity.** Counts show that facilities exist, not their size, staffing or quality.
- **County scores** on the performance page are a simple heuristic with adjustable weights, not a validated index.
- County names differ between sources (e.g. `MURANGA` vs `MURANG'A`); joins use `APP/county_utils.normalize_county`.

## Citation and data acknowledgement

Kelvin Mutuku Muthama. (2026). *Kenya Health Facility Landscape Analysis Dashboard.* The Co-operative University of Kenya.

Data provided by the Social Health Authority (SHA) Kenya. The Authority bears no responsibility for the analyses, interpretations or conclusions derived from these data.
