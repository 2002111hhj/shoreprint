# Shoreprint data pipeline

Reproduces `../data.json` and `../assets/scenes/*.jpg` from public sources. No API keys.

1. Scene discovery: Earth Search STAC (`https://earth-search.aws.element84.com/v1/search`),
   collection `sentinel-2-l2a`, bbox around Ravenswood, cloud cover < 12%.
2. Tide at overpass: NOAA CO-OPS API, station 9414523 (Redwood City),
   product `water_level`, datum MLLW, hourly, value at 19:00 UTC (overpass ≈ 19:04 UTC).
3. Water fraction: windowed COG reads (green + SWIR1 bands) over two AOIs —
   R4 pond interior and a pre-existing tidal marsh control — MNDWI > 0 share of valid pixels.
4. Imagery: `visual` COG windowed crop, JPEG quality 82.

Requirements: Python 3.12, rasterio, numpy, pillow, requests.
Outputs are versioned in the repo so the judging build never depends on live third-party APIs.
`build_data.py` in this directory is the generator used for the shipped data.json/assets.
Amplify backend definitions (auth/data/storage + scene-check Lambda) live in `../amplify/`;
they are definitions, not a claim of a deployed backend in the judging build.
