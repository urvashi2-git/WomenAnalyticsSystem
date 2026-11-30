#!/usr/bin/env python3
"""
verify_offline.py - checks this module WITHOUT a MySQL server.

It loads insert_data.sql, views.sql and queries.sql into an in-memory SQLite
database (SQLite >= 3.25 supports the same window functions) and cross-checks the
results against crime_data.csv with pandas.

IMPORTANT: this is an approximation of MySQL. It proves the data, joins, views and
analytical logic are correct; it does NOT replace test_database.sql, which tests
MySQL itself (information_schema, FK/CHECK enforcement, stored procedure).

Usage:  python verify_offline.py
"""
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
failures = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"   {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def strip_comments(sql):
    return "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))


def statements(sql):
    return [s.strip() for s in strip_comments(sql).split(";") if s.strip()]


# SQLite twin of schema.sql (same table and column names - verified below)
SQLITE_DDL = """
PRAGMA foreign_keys = ON;
CREATE TABLE states (
  state_id INTEGER PRIMARY KEY AUTOINCREMENT, state_name TEXT NOT NULL UNIQUE,
  state_type TEXT NOT NULL CHECK (state_type IN ('State','Union Territory')));
CREATE TABLE crime_categories (
  category_id INTEGER PRIMARY KEY AUTOINCREMENT, category_name TEXT NOT NULL UNIQUE,
  ipc_section TEXT, category_group TEXT NOT NULL, description TEXT);
CREATE TABLE crime_statistics (
  stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
  state_id INTEGER NOT NULL REFERENCES states(state_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  category_id INTEGER NOT NULL REFERENCES crime_categories(category_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  crime_year INTEGER NOT NULL CHECK (crime_year BETWEEN 2000 AND 2100),
  cases_reported INTEGER NOT NULL CHECK (cases_reported >= 0),
  data_source TEXT NOT NULL DEFAULT 'NCRB Crime in India', remarks TEXT,
  UNIQUE (state_id, category_id, crime_year));
"""


def schema_columns_from_file():
    """Parse table -> column names out of schema.sql so both versions stay in sync."""
    text = strip_comments((BASE / "schema.sql").read_text())
    out = {}
    for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\)\s*ENGINE", text, re.S):
        cols = [ln.strip().split()[0] for ln in m.group(2).splitlines()
                if ln.strip() and not re.match(r"\s*(PRIMARY|CONSTRAINT|INDEX|UNIQUE|KEY|REFERENCES|ON )", ln.strip(), re.I)]
        out[m.group(1)] = cols
    return out


def main():
    con = sqlite3.connect(":memory:")
    con.executescript(SQLITE_DDL)

    # 1. schema.sql and SQLite twin use identical table/column names
    file_cols = schema_columns_from_file()
    for t, cols in file_cols.items():
        lite = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
        check(f"schema.sql columns match for table {t}", cols == lite, f"{cols} vs {lite}")

    # 2. insert_data.sql
    ins = re.sub(r"^USE .*?;$", "", (BASE / "insert_data.sql").read_text(), flags=re.M)
    # MySQL session setting; not needed by the SQLite verification twin.
    ins = re.sub(r"^SET SQL_SAFE_UPDATES\s*=\s*[01];$", "", ins, flags=re.M | re.I)
    con.executescript(ins)
    n = lambda q: con.execute(q).fetchone()[0]
    check("states = 36", n("SELECT COUNT(*) FROM states") == 36)
    check("crime_categories = 6", n("SELECT COUNT(*) FROM crime_categories") == 6)
    check("crime_statistics = 852", n("SELECT COUNT(*) FROM crime_statistics") == 852)
    check("PRAGMA foreign_key_check is clean", con.execute("PRAGMA foreign_key_check").fetchall() == [])

    # 3. SQL data == crime_data.csv
    df = pd.read_csv(BASE / "crime_data.csv")
    check("crime_data.csv row count = DB rows", len(df) == n("SELECT COUNT(*) FROM crime_statistics"))
    check("grand total matches CSV", n("SELECT SUM(cases_reported) FROM crime_statistics") == df.cases_reported.sum())
    check("grand total = 548063 (value hardcoded in test_database.sql)", df.cases_reported.sum() == 548063)

    # 4. constraints (SQLite enforcement)
    def fails(sql):
        try:
            con.execute(sql); con.rollback(); return False
        except sqlite3.IntegrityError:
            return True
    check("FK rejects unknown state", fails("INSERT INTO crime_statistics (state_id,category_id,crime_year,cases_reported) VALUES (999,1,2018,1)"))
    check("FK rejects unknown category", fails("INSERT INTO crime_statistics (state_id,category_id,crime_year,cases_reported) VALUES (1,999,2018,1)"))
    check("UNIQUE rejects duplicate", fails("INSERT INTO crime_statistics (state_id,category_id,crime_year,cases_reported) VALUES (1,1,2018,1)"))
    check("CHECK rejects negative cases", fails("INSERT INTO crime_statistics (state_id,category_id,crime_year,cases_reported) VALUES (1,1,2030,-1)"))
    check("CHECK rejects year 1500", fails("INSERT INTO crime_statistics (state_id,category_id,crime_year,cases_reported) VALUES (1,1,1500,1)"))
    check("RESTRICT blocks deleting referenced state", fails("DELETE FROM states WHERE state_id = 1"))

    # 5. views.sql  (CREATE OR REPLACE VIEW is MySQL syntax -> DROP + CREATE for SQLite)
    views = strip_comments(re.sub(r"^USE .*?;$", "", (BASE / "views.sql").read_text(), flags=re.M))
    views = re.sub(r"CREATE OR REPLACE VIEW (\w+) AS", r"DROP VIEW IF EXISTS \1;\nCREATE VIEW \1 AS", views)
    con.executescript(views)
    nviews = n("SELECT COUNT(*) FROM sqlite_master WHERE type='view'")
    check("13 views created", nviews == 13, str(nviews))

    # 6. view results vs pandas
    st = dict(con.execute("SELECT state_name, total_cases FROM vw_state_totals"))
    check("vw_state_totals == pandas", st == df.groupby("state_name").cases_reported.sum().to_dict())
    yr = dict(con.execute("SELECT crime_year, total_cases FROM vw_yearly_totals"))
    check("vw_yearly_totals == pandas", yr == df.groupby("crime_year").cases_reported.sum().to_dict())
    check("YoY 2019 = -2121", n("SELECT yoy_change FROM vw_yearly_totals WHERE crime_year=2019") == -2121)
    check("YoY 2018 is NULL", n("SELECT yoy_change FROM vw_yearly_totals WHERE crime_year=2018") is None)
    cat = dict(con.execute("SELECT category_name, total_cases FROM vw_category_totals"))
    check("vw_category_totals == pandas", cat == df.groupby("category_name").cases_reported.sum().to_dict())
    check("top state = Uttar Pradesh 62178", con.execute("SELECT state_name,total_cases FROM vw_state_totals WHERE rank_by_cases=1").fetchall() == [("Uttar Pradesh", 62178)])
    check("highest category = Assault (351948)", con.execute("SELECT category_name,total_cases FROM vw_category_ranking WHERE rank_highest=1").fetchall() == [("Assault on Women to Outrage Modesty", 351948)])
    check("lowest category = Acid Attack (488)", con.execute("SELECT category_name,total_cases FROM vw_category_ranking WHERE rank_lowest=1").fetchall() == [("Acid Attack", 488)])
    check("vw_top_10_states = 10 rows", n("SELECT COUNT(*) FROM vw_top_10_states") == 10)
    check("category share sums to ~100", round(n("SELECT SUM(pct_of_total) FROM vw_category_totals")) == 100)
    check("vw_overall_summary", con.execute("SELECT states_covered,categories_covered,years_covered,total_cases FROM vw_overall_summary").fetchone() == (36, 6, 4, 548063))
    check("vw_dashboard_latest_year = 2021", n("SELECT latest_year FROM vw_dashboard_latest_year") == 2021)
    # published All-India figures that must reconcile exactly
    pub = {("Rape", 2018): 33356, ("Rape", 2019): 32032, ("Assault on Women to Outrage Modesty", 2021): 89200,
           ("Acid Attack", 2019): 150, ("Gang Rape", 2021): 2200}
    for (c, y), v in pub.items():
        got = n(f"SELECT total_cases FROM vw_category_yearly WHERE category_name='{c}' AND crime_year={y}")
        check(f"published All-India {c} {y} = {v}", got == v, str(got))

    # 7. queries.sql - every statement must run and return rows (SET @var handled here)
    qtext = re.sub(r"^USE .*?;$", "", (BASE / "queries.sql").read_text(), flags=re.M)
    variables, ran = {}, 0
    for stmt in statements(qtext):
        m = re.match(r"SET\s+@(\w+)\s*=\s*(.+)$", stmt, re.S)
        if m:
            variables[m.group(1)] = m.group(2).strip(); continue
        for k, v in variables.items():
            stmt = stmt.replace("@" + k, v)
        try:
            rows = con.execute(stmt).fetchall()
            ok = len(rows) > 0
        except sqlite3.Error as e:
            ok, rows = False, [str(e)]
        ran += 1
        check(f"queries.sql statement #{ran} runs and returns rows", ok, stmt[:70].replace("\n", " ") + " -> " + str(rows[:1]))

    print("\n" + ("ALL OFFLINE CHECKS PASSED" if not failures else f"{len(failures)} CHECK(S) FAILED"))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
