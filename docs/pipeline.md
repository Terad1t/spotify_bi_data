# Spotify Data Pipeline

## Extraction
- Spotipy authenticates with Spotify OAuth.
- Playlists, tracks, artists, albums and audio features are collected with pagination and chunked requests.
- Raw JSON and CSV files are written to `data/raw`.

## Transformation
- Raw entities are standardized into curated records.
- Null handling, column normalization, type coercion and derived metrics are applied.
- Curated outputs are written to `data/processed`.

## Load
- PostgreSQL schemas `staging` and `warehouse` are created if missing.
- Staging tables receive the curated datasets.
- Warehouse dimensions and fact tables are rebuilt with deterministic loads.

## dbt
- Staging models expose cleaned sources.
- Mart models publish the dimensional layer and BI-ready fact table.
- Tests validate uniqueness, non-null keys and non-empty datasets.

## BI Layer
- The warehouse is designed for Power BI or Metabase.
- Main analytical views: top artists, top tracks, genres, tempo, valence, energy, danceability and trends over time.
