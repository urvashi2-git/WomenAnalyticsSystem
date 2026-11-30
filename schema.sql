-- =====================================================================
-- HerAnalytics - Database & Analytics module (Member 3)
-- schema.sql : creates database "heranalytics" and its 3 tables
-- Requires   : MySQL 8.0+ (CHECK constraints and window functions)
-- Run order  : 1) schema.sql  2) insert_data.sql  3) views.sql
--              4) queries.sql (optional)  5) test_database.sql
-- WARNING    : drops and recreates the three tables (data is reloaded
--              by insert_data.sql).
-- =====================================================================

CREATE DATABASE IF NOT EXISTS heranalytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE heranalytics;

-- Views depend on the tables, so remove them first (views.sql recreates them)
DROP VIEW IF EXISTS vw_dashboard_latest_year;
DROP VIEW IF EXISTS vw_overall_summary;
DROP VIEW IF EXISTS vw_category_group_yearly;
DROP VIEW IF EXISTS vw_state_category_totals;
DROP VIEW IF EXISTS vw_state_yoy_change;
DROP VIEW IF EXISTS vw_top_10_states;
DROP VIEW IF EXISTS vw_category_ranking;
DROP VIEW IF EXISTS vw_category_yearly;
DROP VIEW IF EXISTS vw_category_totals;
DROP VIEW IF EXISTS vw_yearly_totals;
DROP VIEW IF EXISTS vw_state_yearly;
DROP VIEW IF EXISTS vw_state_totals;
DROP VIEW IF EXISTS vw_crime_details;

DROP TABLE IF EXISTS crime_statistics;
DROP TABLE IF EXISTS crime_categories;
DROP TABLE IF EXISTS states;

-- ---------------------------------------------------------------------
-- states : 28 States + 8 Union Territories
-- ---------------------------------------------------------------------
CREATE TABLE states (
    state_id    INT          NOT NULL AUTO_INCREMENT,
    state_name  VARCHAR(100) NOT NULL,
    state_type  ENUM('State', 'Union Territory') NOT NULL,
    PRIMARY KEY (state_id),
    CONSTRAINT uq_states_name UNIQUE (state_name)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- crime_categories : crime heads against women
-- category_group is a project-defined grouping used for dashboards
-- ---------------------------------------------------------------------
CREATE TABLE crime_categories (
    category_id     INT          NOT NULL AUTO_INCREMENT,
    category_name   VARCHAR(100) NOT NULL,
    ipc_section     VARCHAR(30)  NULL,
    category_group  VARCHAR(50)  NOT NULL,
    description     VARCHAR(255) NULL,
    PRIMARY KEY (category_id),
    CONSTRAINT uq_categories_name UNIQUE (category_name)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- crime_statistics : one row = cases registered for a state, a crime
-- category and a calendar year
-- ---------------------------------------------------------------------
CREATE TABLE crime_statistics (
    stat_id         INT          NOT NULL AUTO_INCREMENT,
    state_id        INT          NOT NULL,
    category_id     INT          NOT NULL,
    crime_year      SMALLINT     NOT NULL,
    cases_reported  INT          NOT NULL,
    data_source     VARCHAR(255) NOT NULL DEFAULT 'NCRB Crime in India',
    remarks         VARCHAR(255) NULL,
    PRIMARY KEY (stat_id),
    CONSTRAINT uq_state_category_year UNIQUE (state_id, category_id, crime_year),
    CONSTRAINT fk_stats_state    FOREIGN KEY (state_id)
        REFERENCES states (state_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_stats_category FOREIGN KEY (category_id)
        REFERENCES crime_categories (category_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_stats_year  CHECK (crime_year BETWEEN 2000 AND 2100),
    CONSTRAINT chk_stats_cases CHECK (cases_reported >= 0),
    INDEX idx_stats_year (crime_year),
    INDEX idx_stats_category_year (category_id, crime_year)
) ENGINE=InnoDB;
