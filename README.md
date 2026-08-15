# European EV Charging Market Intelligence & Predictive Analytics

**Independent IONITY-aligned portfolio project | Python • SQL • Power BI-ready data • Machine Learning**

This project converts official European EV fleet and charging-infrastructure data into a business-development market screen for high-power charging expansion.

![Dashboard preview](outputs/dashboard_preview.png)

## Why this project

The IONITY Working Student – Market & Business Intelligence role emphasizes multi-source data collection, Power BI dashboards, Python/SQL analytics, and machine-learning-enabled predictive insights. This project mirrors that workflow using public data.

## IONITY Context

IONITY's official website currently shows **880 locations across 24 European countries**, and its network offers high-power charging **up to 600 kW**. The target role explicitly asks for data collection, Power BI dashboards, Python/SQL analytics and machine-learning-enabled market insight.

## Executive Snapshot

- **EU27 BEV stock (Q1 2026):** 8,275,482
- **Public recharging points (EAFO export through May 2026):** 1,155,861
- **150kW+ public recharging points:** 134,083
- **350kW+ public recharging points:** 27,748
- **Model backtest MAPE:** 11.4%
- **Highest-ranked independent market screen:** Denmark

## Top Expansion Signals

| Rank | Market | Score | BEV Growth 2024→2025 | BEVs per 150kW+ Point | End-2026 ML Forecast |
|---:|---|---:|---:|---:|---:|
| 1 | Denmark | 71.3 | 57.1% | 78.4 | 784,518 |
| 2 | Portugal | 70.0 | 46.3% | 138.6 | 319,665 |
| 3 | Belgium | 69.4 | 76.2% | 77.4 | 765,436 |
| 4 | Ireland | 62.3 | 31.0% | 155.2 | 125,965 |
| 5 | Germany | 61.0 | 30.3% | 55.0 | 2,725,130 |
| 6 | Netherlands | 60.9 | 22.0% | 124.6 | 850,871 |
| 7 | Hungary | 60.1 | 43.6% | 124.1 | 127,975 |
| 8 | France | 57.4 | 26.7% | 65.2 | 1,964,292 |
| 9 | Spain | 50.9 | 54.9% | 61.1 | 391,730 |
| 10 | Sweden | 49.2 | 20.8% | 44.8 | 547,766 |

## Analytical Workflow

1. **Collect** official EAFO fleet and charging datasets.
2. **Clean & harmonize** passenger-car BEV/PHEV and charging-power categories.
3. **Engineer market indicators** such as BEV growth, charging density, and BEVs per 150kW+ charger.
4. **Rank markets** using a weighted opportunity model balancing market scale, growth, adoption and infrastructure pressure.
5. **Forecast demand** with a Gradient Boosting model trained on historical country-year BEV growth.
6. **Deliver insights** through an Excel executive dashboard, Power BI-ready CSV, SQL database and reusable Python pipeline.

## Opportunity Model

Weights:
- 35% BEV market scale
- 20% BEV growth
- 10% BEV fleet share
- 20% BEVs per 150kW+ charging point
- 15% broader charging-supply gap

The scoring model includes outlier clipping and a modest scale gate so very small markets do not dominate solely because infrastructure is scarce.

## Machine Learning

A `GradientBoostingRegressor` predicts next-year BEV growth using historical:
- country
- year
- BEV stock
- current-year growth
- BEV fleet share

**2025 backtest:** {mape2:.1%} MAPE, {mae2:,.0f} BEV MAE, R² {r22:.3f}.

The forecast is an analytical demonstration and **not an IONITY or EAFO forecast**.

## Repository Structure

```text
data/
  raw/          Official EAFO XLSX downloads
  processed/    Power BI-ready CSVs + SQLite database
src/
  build_market_model.py
sql/
  market_intelligence_queries.sql
outputs/
  IONITY_EV_Market_Intelligence_Portfolio.xlsx
  dashboard_preview.png
  model_metrics.json
docs/
  POWERBI_GUIDE.md
  data_dictionary.csv
  CV_PROJECT_ENTRY.md
```

## Data Sources

- European Alternative Fuels Observatory (EAFO) – BEV/PHEV fleet size and fleet share through Q1 2026
- EAFO – public recharging points by AFIR power level through May 2026
- IONITY official website and job posting for business-context alignment

Full source URLs and reference dates are documented in the Excel workbook.

## Business Interpretation

The model is designed as a **screening tool**, not a site-selection recommendation. A real investment decision would add traffic flows, TEN-T corridor coverage, land/grid availability, competitor locations, utilization, pricing, and site economics.

## Disclaimer

Independent portfolio analysis. Not affiliated with, commissioned by, or endorsed by IONITY GmbH, EAFO, or the European Commission.
