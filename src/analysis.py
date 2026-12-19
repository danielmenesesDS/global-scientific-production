"""
Global Scientific Production Analysis (1996-2023)
Source: World Bank, World Development Indicators.
Indicator: IP.JRN.ARTC.SC - Scientific and technical journal articles.

Run from the repository root:
    python src/analysis.py

Optional:
    python src/analysis.py --start-year 1996 --end-year 2023
"""
from __future__ import annotations

import argparse
from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
FIGURES_DIR = ROOT / "reports" / "figures"

DATA_FILE = RAW_DIR / "world_bank_publications.csv"
COUNTRY_FILE = RAW_DIR / "metadata_country.csv"
INDICATOR_FILE = RAW_DIR / "metadata_indicator.csv"
INDICATOR_CODE = "IP.JRN.ARTC.SC"


def load_world_bank_data():
    """Load the World Bank CSV and its country/indicator metadata."""
    # World Bank bulk CSVs contain four descriptive rows before the header.
    data = pd.read_csv(DATA_FILE, skiprows=4, encoding="utf-8-sig")
    countries = pd.read_csv(COUNTRY_FILE, encoding="utf-8-sig")
    indicators = pd.read_csv(INDICATOR_FILE, encoding="utf-8-sig")

    data = data.loc[:, ~data.columns.astype(str).str.startswith("Unnamed:")]
    data = data[data["Indicator Code"].eq(INDICATOR_CODE)].copy()

    return data, countries, indicators


def prepare_data(data, countries, start_year=1996, end_year=2023):
    """Reshape the World Bank wide table into a validated country-year table."""
    years = [str(year) for year in range(start_year, end_year + 1)]
    missing_columns = [year for year in years if year not in data.columns]
    if missing_columns:
        raise ValueError(f"Missing year columns in source file: {missing_columns}")

    id_columns = ["Country Name", "Country Code", "Indicator Name", "Indicator Code"]
    long_data = data.melt(
        id_vars=id_columns,
        value_vars=years,
        var_name="year",
        value_name="scientific_articles",
    )

    long_data["year"] = pd.to_numeric(long_data["year"], errors="coerce").astype("Int64")
    long_data["scientific_articles"] = pd.to_numeric(
        long_data["scientific_articles"], errors="coerce"
    )

    metadata_cols = ["Country Code", "Region", "IncomeGroup", "TableName"]
    metadata_cols = [c for c in metadata_cols if c in countries.columns]
    long_data = long_data.merge(
        countries[metadata_cols].drop_duplicates("Country Code"),
        on="Country Code",
        how="left",
    )

    # Keep economies with an assigned World Bank region. This excludes
    # World Bank aggregates (e.g. World, income groups and regional totals).
    country_data = long_data[long_data["Region"].notna()].copy()
    country_data = country_data.rename(
        columns={"Country Name": "country", "Country Code": "country_code",
                 "Region": "world_bank_region", "IncomeGroup": "income_group"}
    )

    # Remove duplicate country-year observations if any are present.
    duplicate_count = country_data.duplicated(["country_code", "year"]).sum()
    if duplicate_count:
        warnings.warn(f"Removing {duplicate_count} duplicate country-year rows.")
        country_data = country_data.drop_duplicates(["country_code", "year"])

    return country_data.sort_values(["country", "year"]).reset_index(drop=True)


def build_outputs(country_data, source_data, start_year, end_year):
    """Create reproducible tables and figures."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # The World Bank 'WLD' row is the official global series; do not sum
    # country observations to estimate the world total.
    years = [str(y) for y in range(start_year, end_year + 1)]
    world_row = source_data.loc[source_data["Country Code"].eq("WLD")]
    if world_row.empty:
        raise ValueError("The source file does not contain the World (WLD) series.")

    global_series = pd.DataFrame({
        "year": range(start_year, end_year + 1),
        "scientific_articles": [
            pd.to_numeric(world_row.iloc[0][str(y)], errors="coerce")
            for y in range(start_year, end_year + 1)
        ],
    })
    global_series.to_csv(PROCESSED_DIR / "global_publications_by_year.csv", index=False)

    country_data.to_csv(PROCESSED_DIR / "country_publications_long.csv", index=False)

    latest = country_data[country_data["year"].eq(end_year)].dropna(
        subset=["scientific_articles"]
    )
    latest = latest.sort_values("scientific_articles", ascending=False)
    latest.to_csv(PROCESSED_DIR / f"country_ranking_{end_year}.csv", index=False)

    regional = (
        latest.groupby("world_bank_region", as_index=False)["scientific_articles"]
        .agg(["sum", "mean", "count"])
        .reset_index()
        .rename(columns={"sum": "total_publications", "mean": "mean_publications",
                         "count": "countries_with_data"})
        .sort_values("total_publications", ascending=False)
    )
    regional.to_csv(PROCESSED_DIR / f"regional_summary_{end_year}.csv", index=False)

    # Figure 1: official global time series.
    plt.figure(figsize=(10, 5.5))
    plt.plot(global_series["year"], global_series["scientific_articles"], linewidth=2)
    plt.title(f"Global scientific and technical journal articles ({start_year}-{end_year})")
    plt.xlabel("Year")
    plt.ylabel("Number of articles")
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "global_publications_trend.png", dpi=180)
    plt.close()

    # Figure 2: top ten countries in the selected end year.
    top10 = latest.head(10).sort_values("scientific_articles")
    plt.figure(figsize=(10, 6))
    plt.barh(top10["country"], top10["scientific_articles"])
    plt.title(f"Top 10 countries by scientific publications ({end_year})")
    plt.xlabel("Number of articles")
    plt.ylabel("Country")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / f"top_10_countries_{end_year}.png", dpi=180)
    plt.close()

    # Figure 3: regional totals for the selected end year.
    region_plot = regional.sort_values("total_publications")
    plt.figure(figsize=(10, 6))
    plt.barh(region_plot["world_bank_region"], region_plot["total_publications"])
    plt.title(f"Scientific publications by World Bank region ({end_year})")
    plt.xlabel("Number of articles")
    plt.ylabel("World Bank region")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / f"regional_publications_{end_year}.png", dpi=180)
    plt.close()

    # Summary metrics for reproducibility.
    available_countries = latest["country_code"].nunique()
    mean_per_country = latest["scientific_articles"].mean()
    total_country_values = latest["scientific_articles"].sum()
    world_start = global_series.loc[global_series["year"].eq(start_year),
                                    "scientific_articles"].iloc[0]
    world_end = global_series.loc[global_series["year"].eq(end_year),
                                  "scientific_articles"].iloc[0]
    growth_pct = ((world_end / world_start) - 1) * 100 if world_start else float("nan")

    summary = pd.DataFrame([{
        "start_year": start_year,
        "end_year": end_year,
        "world_publications_start_year": world_start,
        "world_publications_end_year": world_end,
        "world_growth_percent": growth_pct,
        "countries_with_data_end_year": available_countries,
        "mean_publications_per_country_end_year": mean_per_country,
        "sum_of_country_values_end_year": total_country_values,
    }])
    summary.to_csv(PROCESSED_DIR / "analysis_summary.csv", index=False)

    return global_series, latest, regional, summary


def main():
    parser = argparse.ArgumentParser(description="Analyze global scientific publications.")
    parser.add_argument("--start-year", type=int, default=1996)
    parser.add_argument("--end-year", type=int, default=2023)
    args = parser.parse_args()

    if args.start_year > args.end_year:
        raise ValueError("start-year must be less than or equal to end-year")

    data, countries, indicators = load_world_bank_data()
    country_data = prepare_data(data, countries, args.start_year, args.end_year)
    global_series, latest, regional, summary = build_outputs(
        country_data, data, args.start_year, args.end_year
    )

    print("\nANALYSIS COMPLETED")
    print(summary.to_string(index=False))
    print("\nTop 10 countries:")
    print(latest.head(10)[["country", "country_code", "scientific_articles"]].to_string(index=False))
    print(f"\nOutputs saved to: {PROCESSED_DIR}")
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
