#  Dashboard Global Scientific Production Analysis (1996–2023)

**Data Analytics · Exploratory Data Analysis · Business Intelligence · Data Visualization**

This project examines the evolution and geographical distribution of scientific and technical journal articles worldwide from 1996 to 2023. It combines a reproducible Python analysis with an interactive dashboard built in Google Looker Studio.

## Interactive dashboard

[**Open the Google Looker Studio dashboard**](https://datastudio.google.com/reporting/c6edb1f7-f501-42de-9446-8a0a528598cc)

![Dashboard overview](reports/figures/dashboard_overview.webp)

## Project objectives

- Analyze the global evolution of scientific and technical journal articles between 1996 and 2023.
- Compare country-level publication output in 2023.
- Explore differences across World Bank geographic regions.
- Prepare validated and reusable datasets for reporting and visualization.
- Communicate findings through Python visualizations and an interactive Looker Studio dashboard.

## Data source

World Bank, **World Development Indicators (WDI)**.

- Indicator: `IP.JRN.ARTC.SC`
- Indicator name: *Scientific and technical journal articles*
- Period analyzed: 1996–2023
- Source: [World Bank Open Data](https://data.worldbank.org/indicator/IP.JRN.ARTC.SC)
- Bulk download metadata last updated: 11 November 2026.

The source indicator note states that article counts refer to publications from a selection of conference proceedings and peer-reviewed journals from Scopus in science and engineering fields, according to the National Center for Science and Engineering Statistics (NCSES) taxonomy of disciplines.

The repository includes the original indicator CSV and the corresponding country and indicator metadata in `data/raw/`.

## Methodology

1. Load the World Bank bulk CSV and metadata files.
2. Reshape annual columns into a country-year table.
3. Convert year and publication fields to numeric types.
4. Join country metadata to add geographic region and income group.
5. Exclude World Bank aggregates from country-level comparisons by retaining records with an assigned geographic region.
6. Use the World Bank `WLD` observation for the global time series. Country observations are not summed to estimate the global total.
7. Rank countries using non-missing 2023 observations.
8. Export analysis tables and figures for reuse in reporting.

## Key findings

The reproducible analysis using the supplied World Bank download reports:

- Global publications increased from approximately **984,773 in 1996** to **3,271,296 in 2023**.
- This represents an increase of approximately **232.2%** over the period.
- **197 countries/economies** have a non-missing observation for 2023 in the country-level dataset.
- The leading countries in 2023 are China, the United States, and India.

### Top 10 countries in 2023

| Rank | Country | Publications |
|---:|---|---:|
| 1 | China | 932,711.93 |
| 2 | United States | 430,843.27 |
| 3 | India | 228,174.31 |
| 4 | Germany | 108,782.34 |
| 5 | United Kingdom | 97,535.98 |
| 6 | Japan | 96,543.44 |
| 7 | Russian Federation | 85,558.11 |
| 8 | Italy | 82,770.89 |
| 9 | Korea, Rep. | 71,724.33 |
| 10 | Canada | 63,719.90 |

Values are reproduced as provided by the World Bank dataset; decimal values are retained rather than rounded in the exported data.

## Dashboard and EDA scope

This project presents two complementary analyses of global scientific production:

- **Exploratory Data Analysis (EDA):** Examines country-level scientific publication rankings for 2023. China ranks first, followed by the United States and India.
- **Interactive Dashboard:** Presents the cumulative scientific publication output across the 1996–2023 period, allowing comparisons between countries over the full observation window.

The two rankings use different temporal scopes and aggregation approaches. Therefore, their results are complementary rather than directly comparable.

The dashboard includes:
- Cumulative scientific production by country (1996–2023).
- Geographical distribution of scientific production.
- Top 10 countries by cumulative publication output.
- Global evolution of scientific publications over time.
## Repository structure

```text
global-scientific-production/
├── data/
│   ├── raw/                 # Original World Bank CSVs and metadata
│   └── processed/           # Reproducible analysis outputs
├── notebooks/
│   └── scientific_production_analysis.ipynb
├── src/
│   └── analysis.py          # Reusable analysis pipeline
├── reports/
│   └── figures/             # Python charts and dashboard screenshot
├── README.md
├── requirements.txt
└── .gitignore
```

## How to run

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd global-scientific-production
```

### 2. Install dependencies

```bash
python -m venv .venv
```

Activate the environment, then run:

```bash
pip install -r requirements.txt
```

### 3. Run the analysis

```bash
python src/analysis.py
```

Or open `notebooks/scientific_production_analysis.ipynb` in Jupyter or Google Colab.

The script creates:

- `data/processed/country_publications_long.csv`
- `data/processed/global_publications_by_year.csv`
- `data/processed/country_ranking_2023.csv`
- `data/processed/regional_summary_2023.csv`
- `data/processed/analysis_summary.csv`
- Figures in `reports/figures/`

## Tools

- Python
- Pandas
- Matplotlib
- Jupyter Notebook
- Google Looker Studio
- World Bank World Development Indicators

## Limitations

- Publication volume does not measure research quality, citation impact, collaboration, or societal value.
- The indicator covers selected Scopus-indexed conference proceedings and peer-reviewed journals in science and engineering, not all scholarly output.
- Reporting coverage varies by country and year.
- Missing observations are treated as unavailable, not as zero.
- Regional comparisons use World Bank geographic classifications.

## Author

Daniel Fernando Meneses Correa
