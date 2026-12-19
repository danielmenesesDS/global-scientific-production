# Data

The `raw/` directory contains the original World Bank bulk download and metadata files used in this project.

- `world_bank_publications.csv`: indicator `IP.JRN.ARTC.SC`.
- `metadata_country.csv`: country names, geographic regions, and income groups.
- `metadata_indicator.csv`: indicator definition and source note.

The source CSV is retained in its original wide format. The analysis script reshapes it into a country-year table and writes derived outputs to `processed/`.

Do not interpret missing values as zero. World Bank aggregate rows (such as World Bank regions and income groups) are excluded from country-level rankings. The official `WLD` row is used separately for the global time series.
