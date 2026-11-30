-- =====================================================================
-- queries.sql : analytical queries for HerAnalytics (MySQL 8.0+)
-- Run AFTER schema.sql, insert_data.sql and views.sql.
-- Each query is independent; run them one at a time in Workbench
-- (Ctrl+Enter runs the statement under the cursor).
-- =====================================================================
USE heranalytics;

-- ---------------------------------------------------------------------
-- Q1. State-wise crime statistics (all years)
-- ---------------------------------------------------------------------
SELECT state_name, state_type, total_cases, pct_of_total, rank_by_cases
FROM vw_state_totals
ORDER BY total_cases DESC;

-- Q1b. State-wise statistics split by year
SELECT state_name, crime_year, total_cases
FROM vw_state_yearly
ORDER BY state_name, crime_year;

-- ---------------------------------------------------------------------
-- Q2. Year-wise crime trends (with year-over-year change)
-- ---------------------------------------------------------------------
SELECT crime_year, total_cases, prev_year_cases, yoy_change, yoy_pct
FROM vw_yearly_totals
ORDER BY crime_year;

-- Q2b. Year-wise trend for each category
SELECT category_name, crime_year, total_cases
FROM vw_category_yearly
ORDER BY category_name, crime_year;

-- ---------------------------------------------------------------------
-- Q3. Category-wise crime statistics
-- ---------------------------------------------------------------------
SELECT category_name, ipc_section, category_group, total_cases, pct_of_total
FROM vw_category_totals
ORDER BY total_cases DESC;

-- Q3b. Category-group level statistics
SELECT category_group, SUM(total_cases) AS total_cases
FROM vw_category_totals
GROUP BY category_group
ORDER BY total_cases DESC;

-- ---------------------------------------------------------------------
-- Q4. Top 10 states by reported cases (all years)
-- ---------------------------------------------------------------------
SELECT rank_by_cases, state_name, total_cases, pct_of_total
FROM vw_top_10_states
ORDER BY rank_by_cases, state_name;

-- Q4b. Top 5 states for one chosen year (change @sel_year)
SET @sel_year = 2021;
SELECT state_name, total_cases
FROM vw_state_yearly
WHERE crime_year = @sel_year
ORDER BY total_cases DESC
LIMIT 5;

-- Q4c. Top 5 states for one category (change @sel_category_id)
-- Category IDs: 1=Rape, 2=Gang Rape, 3=Assault on Women to Outrage Modesty,
-- 4=Insult to Modesty of Women, 5=Acid Attack, 6=Murder of Women (incl. Girls).
-- Using the numeric key avoids MySQL connection/table collation conflicts.
SET @sel_category_id = 1;
SELECT state_name, total_cases
FROM vw_state_category_totals
WHERE category_id = @sel_category_id
ORDER BY total_cases DESC
LIMIT 5;

-- ---------------------------------------------------------------------
-- Q5. Comparison of crime statistics across two years (change both)
-- ---------------------------------------------------------------------
SET @year_a = 2018;
SET @year_b = 2021;

-- Q5a. National comparison by category
SELECT category_name,
       SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END) AS cases_year_a,
       SUM(CASE WHEN crime_year = @year_b THEN cases_reported ELSE 0 END) AS cases_year_b,
       SUM(CASE WHEN crime_year = @year_b THEN cases_reported ELSE 0 END)
     - SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END) AS change_in_cases,
       ROUND(100.0 * (SUM(CASE WHEN crime_year = @year_b THEN cases_reported ELSE 0 END)
                    - SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END))
             / NULLIF(SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END), 0), 2) AS pct_change
FROM vw_crime_details
WHERE crime_year IN (@year_a, @year_b)
GROUP BY category_name
ORDER BY change_in_cases DESC;

-- Q5b. State-wise comparison (largest increases first)
SELECT state_name,
       SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END) AS cases_year_a,
       SUM(CASE WHEN crime_year = @year_b THEN cases_reported ELSE 0 END) AS cases_year_b,
       SUM(CASE WHEN crime_year = @year_b THEN cases_reported ELSE 0 END)
     - SUM(CASE WHEN crime_year = @year_a THEN cases_reported ELSE 0 END) AS change_in_cases
FROM vw_crime_details
WHERE crime_year IN (@year_a, @year_b)
GROUP BY state_name
ORDER BY change_in_cases DESC;

-- Q5c. State-wise year-over-year change (all consecutive years)
SELECT state_name, crime_year, total_cases, prev_year_cases, yoy_change, yoy_pct
FROM vw_state_yoy_change
ORDER BY state_name, crime_year;

-- ---------------------------------------------------------------------
-- Q6. Highest and lowest reported crime categories
-- ---------------------------------------------------------------------
SELECT category_name, total_cases,
       CASE WHEN rank_highest = 1 THEN 'HIGHEST' ELSE 'LOWEST' END AS position
FROM vw_category_ranking
WHERE rank_highest = 1 OR rank_lowest = 1
ORDER BY total_cases DESC;

-- Q6b. Highest and lowest category in each year
SELECT crime_year, category_name, total_cases, position
FROM (
    SELECT crime_year, category_name, total_cases,
           CASE WHEN total_cases = MAX(total_cases) OVER (PARTITION BY crime_year) THEN 'HIGHEST'
                WHEN total_cases = MIN(total_cases) OVER (PARTITION BY crime_year) THEN 'LOWEST'
           END AS position
    FROM vw_category_yearly
) x
WHERE position IS NOT NULL
ORDER BY crime_year, total_cases DESC;

-- Q6c. States with the highest and lowest total cases
SELECT state_name, total_cases,
       CASE WHEN rank_by_cases = 1 THEN 'HIGHEST' ELSE 'LOWEST' END AS position
FROM vw_state_totals
WHERE rank_by_cases = 1
   OR total_cases = (SELECT MIN(total_cases) FROM vw_state_totals)
ORDER BY total_cases DESC;

-- ---------------------------------------------------------------------
-- Q7. Overall crime statistics and summary figures
-- ---------------------------------------------------------------------
SELECT * FROM vw_overall_summary;

-- Q7b. Average, minimum and maximum cases per state-year
SELECT ROUND(AVG(total_cases), 1) AS avg_cases_per_state_year,
       MIN(total_cases)           AS min_cases_per_state_year,
       MAX(total_cases)           AS max_cases_per_state_year
FROM vw_state_yearly;

-- Q7c. States vs Union Territories
SELECT state_type, COUNT(DISTINCT state_id) AS regions, SUM(cases_reported) AS total_cases
FROM vw_crime_details
GROUP BY state_type;

-- ---------------------------------------------------------------------
-- Q8. Dashboard / Chart.js ready data
-- ---------------------------------------------------------------------
-- 8a. KPI cards
SELECT * FROM vw_dashboard_latest_year;

-- 8b. Line chart: labels = crime_year, data = total_cases
SELECT crime_year AS label, total_cases AS value FROM vw_yearly_totals ORDER BY crime_year;

-- 8c. Bar chart: top 10 states
SELECT state_name AS label, total_cases AS value FROM vw_top_10_states ORDER BY total_cases DESC;

-- 8d. Pie / doughnut chart: category share
SELECT category_name AS label, total_cases AS value, pct_of_total FROM vw_category_totals ORDER BY total_cases DESC;

-- 8e. Multi-line / stacked bar: category x year
SELECT category_name, crime_year, total_cases FROM vw_category_yearly ORDER BY category_name, crime_year;

-- 8f. Heat-map style table: state x category
SELECT state_name, category_name, total_cases FROM vw_state_category_totals ORDER BY state_name, category_name;

-- 8g. Category-group trend
SELECT category_group, crime_year, total_cases FROM vw_category_group_yearly ORDER BY category_group, crime_year;
