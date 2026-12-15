# Shoreprint

Satellite place stories, checked against the tide.

Shoreprint turns Sentinel-2 imagery into shareable place stories — and checks
how much of the shoreline change you see is only the tide. The first story is
Ravenswood R4 pond in San Francisco Bay, where a levee was breached on
2023-12-13 and 300 acres of former salt pond reconnected to the Bay.

## The check

Pick any two overpasses. Shoreprint shows, side by side:

- the observed open-water change inside the R4 footprint (MNDWI water fraction),
- the NOAA tide height at each overpass and the gap between them,
- the same change at a nearby control marsh that was never breached,
- a clearly labelled model estimate when the tide gap is large.

The headline pair is tide-matched: Nov 20, 2023 (tide 1.14 m) to Feb 28, 2024
(tide 1.12 m). Observed R4 open water rose 23.2 percentage points; the control
marsh moved 0.1 points in the same pair. A mismatched pair (Nov 25, 2023 at
2.78 m vs Jun 27, 2024 at −0.03 m) reads as a 15.2-point fall — the product
exists so storytellers do not publish that pair by accident.

## Run it

Static site, no build step:

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

`node test.mjs` checks the shipped data and headline numbers.

## Data and method

- Sentinel-2 L2A COGs from AWS Open Data (Earth Search STAC), windowed reads.
- NOAA CO-OPS station 9414523 (Redwood City), hourly observed water level at
  19:00 UTC; overpass is about 19:04 UTC. Metres, MLLW datum.
- Water fraction: MNDWI > 0 (green 10 m / SWIR1 20 m) inside fixed AOI
  rectangles for R4 and the control marsh. Generator: `pipeline/build_data.py`.
- Event record: USFWS, levee breach Dec 13, 2023, 300 acres.

Limits, plainly: 10–20 m pixels, one usable overpass per date, seasonal
vegetation shifts the control baseline, the tide gauge is about 8 km away, and
the AOIs are rectangles, not legal boundaries. Observed numbers lead; model
estimates are labelled as estimates.

## Architecture

- Front end: single-page app (`index.html`), data versioned in `data.json` with
  scene imagery in `assets/scenes/`, hosted on AWS Amplify.
- Backend definitions: `amplify/` contains Amplify Gen 2 definitions (auth,
  data model for stories, storage for layers, scene-check Lambda). The judging
  build shares stories via URL-hash links and does not depend on backend
  warm-up; the definitions are the path to saved stories, stated as such.
- Running cost: static hosting on Amplify free tier; data pipeline runs offline
  against public datasets. No per-request third-party API cost in the demo.

## Built with

AWS Amplify (hosting + Gen 2 backend definitions), Sentinel-2 on AWS Open
Data, NOAA CO-OPS. Built for AWS Amplify Your Ideas, #personal-expression.

## Shoreprint Global (four continents)

`global.html` extends the same tide check to the Wadden Sea (Netherlands),
Ariake Sea (Japan) and Roebuck Bay (Australia), alongside Ravenswood R4.
Scenes are picked at model-tide extremes; water fraction is MNDWI > 0 from
Sentinel-2 L2A via Microsoft Planetary Computer titiler, sea level is the
Open-Meteo marine model estimate at overpass (labelled model, not a gauge).
Tide-water correlation: Wadden r=+0.77, Ariake r=+0.94, Roebuck r=+0.73
(10 scenes each). Generator: `pipeline/build_global_pc.py`; data:
`global-data.json` (also embedded in the page with imagery).
