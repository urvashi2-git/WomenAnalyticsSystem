-- =====================================================================
-- views.sql : reusable analytics views for HerAnalytics (MySQL 8.0+)
-- Run AFTER schema.sql and insert_data.sql
-- Views are listed in dependency order.
-- =====================================================================
USE heranalytics;

-- 1. Fully joined, denormalised detail view (base for most other views)
CREATE OR REPLACE VIEW vw_crime_details AS
SELECT cs.stat_id,
       s.state_id,
       s.state_name,
       s.state_type,
       c.category_id,
       c.category_name,
       c.ipc_section,
       c.category_group,
       cs.crime_year,
       cs.cases_reported,
       cs.remarks
FROM crime_statistics cs
JOIN states s           ON s.state_id = cs.state_id
JOIN crime_categories c ON c.category_id = cs.category_id;

-- 2. State-wise totals with share and rank (all years)
CREATE OR REPLACE VIEW vw_state_totals AS
SELECT state_id,
       state_name,
       state_type,
       SUM(cases_reported) AS total_cases,
       ROUND(100.0 * SUM(cases_reported) / (SELECT SUM(cases_reported) FROM crime_statistics), 2) AS pct_of_total,
       RANK() OVER (ORDER BY SUM(cases_reported) DESC) AS rank_by_cases
FROM vw_crime_details
GROUP BY state_id, state_name, state_type;

-- 3. State x year totals
CREATE OR REPLACE VIEW vw_state_yearly AS
SELECT state_id,
       state_name,
       crime_year,
       SUM(cases_reported) AS total_cases
FROM vw_crime_details
GROUP BY state_id, state_name, crime_year;

-- 4. Year-wise national totals with year-over-year change
CREATE OR REPLACE VIEW vw_yearly_totals AS
SELECT crime_year,
       total_cases,
       LAG(total_cases) OVER (ORDER BY crime_year) AS prev_year_cases,
       total_cases - LAG(total_cases) OVER (ORDER BY crime_year) AS yoy_change,
       ROUND(100.0 * (total_cases - LAG(total_cases) OVER (ORDER BY crime_year))
             / NULLIF(LAG(total_cases) OVER (ORDER BY crime_year), 0), 2) AS yoy_pct
FROM (SELECT crime_year, SUM(cases_reported) AS total_cases
      FROM crime_statistics
      GROUP BY crime_year) t;

-- 5. Category-wise totals with share
CREATE OR REPLACE VIEW vw_category_totals AS
SELECT category_id,
       category_name,
       ipc_section,
       category_group,
       SUM(cases_reported) AS total_cases,
       ROUND(100.0 * SUM(cases_reported) / (SELECT SUM(cases_reported) FROM crime_statistics), 2) AS pct_of_total
FROM vw_crime_details
GROUP BY category_id, category_name, ipc_section, category_group;

-- 6. Category x year totals (stacked / multi-line charts)
CREATE OR REPLACE VIEW vw_category_yearly AS
SELECT category_id,
       category_name,
       crime_year,
       SUM(cases_reported) AS total_cases
FROM vw_crime_details
GROUP BY category_id, category_name, crime_year;

-- 7. Highest / lowest reported categories (rank 1 in either direction)
CREATE OR REPLACE VIEW vw_category_ranking AS
SELECT category_id,
       category_name,
       total_cases,
       RANK() OVER (ORDER BY total_cases DESC) AS rank_highest,
       RANK() OVER (ORDER BY total_cases ASC)  AS rank_lowest
FROM vw_category_totals;

-- 8. Top 10 states by reported cases
CREATE OR REPLACE VIEW vw_top_10_states AS
SELECT state_id, state_name, state_type, total_cases, pct_of_total, rank_by_cases
FROM vw_state_totals
WHERE rank_by_cases <= 10;

-- 9. State-wise year-over-year change
CREATE OR REPLACE VIEW vw_state_yoy_change AS
SELECT state_id,
       state_name,
       crime_year,
       total_cases,
       LAG(total_cases) OVER (PARTITION BY state_id ORDER BY crime_year) AS prev_year_cases,
       total_cases - LAG(total_cases) OVER (PARTITION BY state_id ORDER BY crime_year) AS yoy_change,
       ROUND(100.0 * (total_cases - LAG(total_cases) OVER (PARTITION BY state_id ORDER BY crime_year))
             / NULLIF(LAG(total_cases) OVER (PARTITION BY state_id ORDER BY crime_year), 0), 2) AS yoy_pct
FROM vw_state_yearly;

-- 10. State x category totals (heat-map / grouped bar data)
CREATE OR REPLACE VIEW vw_state_category_totals AS
SELECT state_id,
       state_name,
       category_id,
       category_name,
       SUM(cases_reported) AS total_cases
FROM vw_crime_details
GROUP BY state_id, state_name, category_id, category_name;

-- 11. Category-group x year totals
CREATE OR REPLACE VIEW vw_category_group_yearly AS
SELECT category_group,
       crime_year,
       SUM(cases_reported) AS total_cases
FROM vw_crime_details
GROUP BY category_group, crime_year;

-- 12. Overall summary (single row) for dashboard summary cards
CREATE OR REPLACE VIEW vw_overall_summary AS
SELECT COUNT(DISTINCT state_id)                      AS states_covered,
       COUNT(DISTINCT category_id)                   AS categories_covered,
       MIN(crime_year)                               AS first_year,
       MAX(crime_year)                               AS last_year,
       COUNT(DISTINCT crime_year)                    AS years_covered,
       COUNT(*)                                      AS record_count,
       SUM(cases_reported)                           AS total_cases,
       ROUND(SUM(cases_reported) / COUNT(DISTINCT crime_year), 0) AS avg_cases_per_year,
       (SELECT state_name FROM vw_state_totals WHERE rank_by_cases = 1 LIMIT 1)      AS top_state,
       (SELECT category_name FROM vw_category_ranking WHERE rank_highest = 1 LIMIT 1) AS highest_category,
       (SELECT category_name FROM vw_category_ranking WHERE rank_lowest = 1 LIMIT 1)  AS lowest_category
FROM crime_statistics;

-- 13. Latest-year KPI row for dashboard
CREATE OR REPLACE VIEW vw_dashboard_latest_year AS
SELECT y.crime_year AS latest_year,
       y.total_cases,
       y.prev_year_cases,
       y.yoy_change,
       y.yoy_pct,
       (SELECT sy.state_name FROM vw_state_yearly sy
         WHERE sy.crime_year = y.crime_year
         ORDER BY sy.total_cases DESC LIMIT 1) AS top_state,
       (SELECT cy.category_name FROM vw_category_yearly cy
         WHERE cy.crime_year = y.crime_year
         ORDER BY cy.total_cases DESC LIMIT 1) AS top_category
FROM vw_yearly_totals y
WHERE y.crime_year = (SELECT MAX(crime_year) FROM crime_statistics);
