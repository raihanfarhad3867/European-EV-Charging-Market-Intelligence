# Power BI Quick Start

Use `data/processed/powerbi_market_intelligence.csv` as the primary Power BI table.

Recommended visuals:
1. KPI cards: EU27 BEV stock, public charging points, 150kW+ points, top opportunity market.
2. Ranked bar chart: Country vs Expansion Opportunity Score.
3. Scatter: BEV Stock Q1 2026 vs 150kW+ / 1,000 BEVs; bubble size = 2026 ML forecast.
4. Table: Rank, Country, BEV growth, BEVs per 150kW+ point, forecast.
5. Slicers: Priority Tier and Country.

Suggested DAX measures:
- Total BEVs = SUM('Market'[BEV Stock Q1 2026])
- Total Public Points = SUM('Market'[Public Points May 2026])
- Total 150kW+ Points = SUM('Market'[150kW+ Points May 2026])
- Avg Opportunity Score = AVERAGE('Market'[Opportunity Score])

This repository intentionally includes a Power BI-ready dataset instead of a generated .pbix file, because .pbix authoring should be completed in Power BI Desktop.
