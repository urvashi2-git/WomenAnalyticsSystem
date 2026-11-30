-- HerAnalytics: simplified, data-aligned MySQL verification
-- Run AFTER schema.sql, insert_data.sql and views.sql.
-- This script is read-only: it does not insert, update, or delete project data.
USE heranalytics;

DROP TEMPORARY TABLE IF EXISTS test_results;
CREATE TEMPORARY TABLE test_results (
  test_no INT AUTO_INCREMENT PRIMARY KEY,
  test_name VARCHAR(150) NOT NULL,
  expected VARCHAR(80),
  actual VARCHAR(80),
  status VARCHAR(4)
) ENGINE=MEMORY;

-- A. Database structure
INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Database exists','1',COUNT(*),IF(COUNT(*)=1,'PASS','FAIL')
FROM information_schema.schemata WHERE schema_name='heranalytics';

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Required base tables','3',COUNT(*),IF(COUNT(*)=3,'PASS','FAIL')
FROM information_schema.tables WHERE table_schema='heranalytics' AND table_type='BASE TABLE'
AND table_name IN ('states','crime_categories','crime_statistics');

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Primary keys on all 3 tables','3',COUNT(*),IF(COUNT(*)=3,'PASS','FAIL')
FROM information_schema.table_constraints WHERE table_schema='heranalytics'
AND constraint_type='PRIMARY KEY' AND table_name IN ('states','crime_categories','crime_statistics');

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Foreign keys on crime_statistics','2',COUNT(*),IF(COUNT(*)=2,'PASS','FAIL')
FROM information_schema.table_constraints WHERE table_schema='heranalytics'
AND table_name='crime_statistics' AND constraint_type='FOREIGN KEY';

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Unique state/category/year key','1',COUNT(*),IF(COUNT(*)=1,'PASS','FAIL')
FROM information_schema.table_constraints WHERE table_schema='heranalytics'
AND table_name='crime_statistics' AND constraint_name='uq_state_category_year';

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Analytics views created','13',COUNT(*),IF(COUNT(*)=13,'PASS','FAIL')
FROM information_schema.views WHERE table_schema='heranalytics' AND table_name LIKE 'vw\_%';

-- B. Dataset checks (values calculated from the included 852-row CSV)
INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'States and UTs loaded','36',COUNT(*),IF(COUNT(*)=36,'PASS','FAIL') FROM states;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'States/UTs split','28/8',CONCAT(SUM(state_type='State'),'/',SUM(state_type='Union Territory')),
IF(SUM(state_type='State')=28 AND SUM(state_type='Union Territory')=8,'PASS','FAIL') FROM states;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Crime categories loaded','6',COUNT(*),IF(COUNT(*)=6,'PASS','FAIL') FROM crime_categories;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Crime statistics records','852',COUNT(*),IF(COUNT(*)=852,'PASS','FAIL') FROM crime_statistics;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Year range','2018-2021',CONCAT(MIN(crime_year),'-',MAX(crime_year)),
IF(MIN(crime_year)=2018 AND MAX(crime_year)=2021 AND COUNT(DISTINCT crime_year)=4,'PASS','FAIL')
FROM crime_statistics;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Total reported cases','548063',SUM(cases_reported),IF(SUM(cases_reported)=548063,'PASS','FAIL')
FROM crime_statistics;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'No missing or negative case counts','0',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL')
FROM crime_statistics WHERE cases_reported IS NULL OR cases_reported<0;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'No orphan foreign-key records','0',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL')
FROM crime_statistics cs LEFT JOIN states s ON cs.state_id=s.state_id
LEFT JOIN crime_categories c ON cs.category_id=c.category_id
WHERE s.state_id IS NULL OR c.category_id IS NULL;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'No duplicate state/category/year rows','0',COUNT(*),IF(COUNT(*)=0,'PASS','FAIL')
FROM (SELECT state_id,category_id,crime_year FROM crime_statistics
GROUP BY state_id,category_id,crime_year HAVING COUNT(*)>1) d;

-- C. View checks
INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Detail view rows','852',COUNT(*),IF(COUNT(*)=852,'PASS','FAIL') FROM vw_crime_details;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'State totals view rows','36',COUNT(*),IF(COUNT(*)=36,'PASS','FAIL') FROM vw_state_totals;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Year totals view rows','4',COUNT(*),IF(COUNT(*)=4,'PASS','FAIL') FROM vw_yearly_totals;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Category totals view rows','6',COUNT(*),IF(COUNT(*)=6,'PASS','FAIL') FROM vw_category_totals;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Top 10 states view rows','10',COUNT(*),IF(COUNT(*)=10,'PASS','FAIL') FROM vw_top_10_states;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Overall summary total','548063',total_cases,IF(total_cases=548063 AND states_covered=36
AND categories_covered=6 AND years_covered=4,'PASS','FAIL') FROM vw_overall_summary;

INSERT INTO test_results(test_name,expected,actual,status)
SELECT 'Latest dashboard year','2021',latest_year,IF(latest_year=2021 AND top_state IS NOT NULL,'PASS','FAIL')
FROM vw_dashboard_latest_year;

-- Source note: the source annexure has five internally inconsistent state-row sums.
-- Those discrepancies are documented in validation_report.csv and are intentionally
-- not treated as database failures. Do not force state rows to match printed subtotals.

SELECT test_no,test_name,expected,actual,status FROM test_results ORDER BY test_no;
SELECT SUM(status='PASS') AS passed, SUM(status='FAIL') AS failed, COUNT(*) AS total,
IF(SUM(status='FAIL')=0,'ALL CHECKS PASSED','CHECK FAILURES FOUND') AS overall
FROM test_results;
