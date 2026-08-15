-- IONITY-aligned Market & Business Intelligence portfolio queries

-- 1) Highest-priority expansion markets
SELECT opportunity_rank, country, ROUND(opportunity_score,1) AS score,
       ROUND(bev_growth_2024_2025*100,1) AS bev_growth_pct,
       ROUND(bevs_per_150plus_point,1) AS bevs_per_150kw_plus
FROM market_intelligence
ORDER BY opportunity_rank
LIMIT 10;

-- 2) Large, fast-growing markets with relatively constrained HPC supply
SELECT country, bev_stock_q1_2026,
       ROUND(bev_growth_2024_2025*100,1) AS bev_growth_pct,
       ROUND(ultrafast_150plus_per_1000_bevs,2) AS chargers_150kw_plus_per_1000_bevs
FROM market_intelligence
WHERE bev_stock_q1_2026 >= 100000
  AND bev_growth_2024_2025 >= 0.25
ORDER BY ultrafast_150plus_per_1000_bevs ASC;

-- 3) 2026 predictive demand outlook
SELECT country,
       ROUND(ml_forecast_bev_stock_end_2026,0) AS forecast_bevs_2026,
       ROUND(forecast_growth_2025_2026*100,1) AS forecast_growth_pct
FROM market_intelligence
ORDER BY ml_forecast_bev_stock_end_2026 DESC
LIMIT 10;

-- 4) Market infrastructure mix
SELECT country,
       public_points_may_2026,
       dc_points_may_2026,
       ultrafast_150plus_may_2026,
       ROUND(dc_share_of_public_points*100,1) AS dc_share_pct
FROM market_intelligence
ORDER BY public_points_may_2026 DESC;
