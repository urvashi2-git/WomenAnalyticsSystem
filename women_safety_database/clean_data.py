#!/usr/bin/env python3
"""
HerAnalytics - Database & Analytics module (Member 3)
clean_data.py : cleans the raw NCRB extract and prepares it for MySQL.

Pipeline
  1. Load raw CSV (raw_data/ncrb_crimes_against_women_2018_2021_raw.csv)
  2. Clean: trim text, standardise state names, fix OCR/typo digits, convert
     '-' placeholders to missing, coerce numeric types, drop duplicates
  3. Reshape wide -> long (one row = state + year + crime category)
  4. Validate against the official published All-India totals
  5. Write crime_data.csv, insert_data.sql and cleaning_report.txt

Usage:  python clean_data.py            (run from this folder)
"""
import re
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
RAW_FILE = BASE / "raw_data" / "ncrb_crimes_against_women_2018_2021_raw.csv"
TOTALS_FILE = BASE / "raw_data" / "official_totals_reference.csv"
OUT_CSV = BASE / "crime_data.csv"
OUT_SQL = BASE / "insert_data.sql"
OUT_REPORT = BASE / "cleaning_report.txt"

DATA_SOURCE = ("NCRB 'Crime in India' as tabulated in MHA reply to Lok Sabha "
               "Unstarred Question No. 2263 (20 Dec 2022)")

# raw column -> (category_name, ipc_section, category_group, description)
# category_group is a project-defined grouping (not an NCRB classification).
CATEGORIES = {
    "Rape (Sec 376 IPC)": ("Rape", "Sec 376 IPC", "Sexual Offences",
                           "Cases registered under rape, Section 376 IPC (women incl. girls)."),
    "Gang Rape (Sec 376D IPC)": ("Gang Rape", "Sec 376D IPC", "Sexual Offences",
                                 "Cases registered under gang rape, Section 376D IPC."),
    "Assault on Women (Sec 354 IPC)": ("Assault on Women to Outrage Modesty", "Sec 354 IPC",
                                       "Harassment & Modesty",
                                       "Assault on women with intent to outrage modesty, Section 354 IPC."),
    "Insult to Modesty (Sec 509 IPC)": ("Insult to Modesty of Women", "Sec 509 IPC",
                                        "Harassment & Modesty",
                                        "Insult to the modesty of women, Section 509 IPC."),
    "Acid Attack (Sec 326A IPC)": ("Acid Attack", "Sec 326A IPC", "Violent Crimes",
                                   "Voluntarily causing grievous hurt by acid, Section 326A IPC."),
    "Murder of Women incl. Girls": ("Murder of Women (incl. Girls)", None, "Violent Crimes",
                                    "Murder cases where the victim is a woman or girl."),
}

STATE_NAME_FIXES = {
    "Chhattisgrah": "Chhattisgarh",
    "A & N Island": "Andaman and Nicobar Islands",
    "Dadra & Nagar Haveli and Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
    "Jammu & Kashmir": "Jammu and Kashmir",
}
UNION_TERRITORIES = {
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
}
# Footnotes printed under the source tables
REMARKS = {
    ("Dadra and Nagar Haveli and Daman and Diu", 2018): "Combined data of erstwhile D&N Haveli and Daman & Diu UTs.",
    ("Dadra and Nagar Haveli and Daman and Diu", 2019): "Combined data of erstwhile D&N Haveli and Daman & Diu UTs.",
    ("Jammu and Kashmir", 2018): "Includes Ladakh (reported together in source).",
    ("Jammu and Kashmir", 2019): "Includes Ladakh (reported together in source).",
}

# Differences (cleaned sum minus printed All-India total) that remain after cleaning.
# They come from the source tables themselves: the printed State/UT subtotals in the
# annexure also disagree with the printed state/UT rows. Values are KEPT AS PRINTED
# (nothing is adjusted to force a match); any NEW difference makes the script fail.
KNOWN_SOURCE_DISCREPANCIES = {
    (2018, "Insult to Modesty (Sec 509 IPC)"): -4,
    (2018, "Murder of Women incl. Girls"): 200,
    (2020, "Rape (Sec 376 IPC)"): 3,
    (2020, "Murder of Women incl. Girls"): 20,
    (2021, "Rape (Sec 376 IPC)"): -26,
}


def to_number(value):
    """Convert a raw cell to a number; fix common OCR/typing slips; '-' -> NaN."""
    if pd.isna(value):
        return pd.NA
    s = str(value).strip().replace(",", "")
    if s in {"", "-", "—", "–", "NA", "N/A", "nan"}:
        return pd.NA
    # OCR slips inside otherwise-numeric strings: l/I -> 1, O -> 0
    if re.fullmatch(r"[0-9lIO]+", s):
        s = s.replace("l", "1").replace("I", "1").replace("O", "0")
    return int(s) if re.fullmatch(r"\d+", s) else pd.NA


def sql_str(value):
    return "NULL" if value is None or (isinstance(value, float) and pd.isna(value)) \
        else "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def main():
    log = []
    say = lambda m: (print(m), log.append(m))

    raw = pd.read_csv(RAW_FILE, dtype=str)
    say(f"Loaded raw file: {RAW_FILE.name}  ({len(raw)} rows, {raw.shape[1]} columns)")

    # --- cleaning -------------------------------------------------------
    raw.columns = [c.strip() for c in raw.columns]
    raw = raw.rename(columns={"State/UT": "state_name", "Year": "crime_year"})
    raw["state_name"] = (raw["state_name"].str.strip().str.replace(r"\s+", " ", regex=True)
                         .replace(STATE_NAME_FIXES))
    fixed_names = sorted(set(STATE_NAME_FIXES) & set(pd.read_csv(RAW_FILE, dtype=str)["State/UT"]))
    say(f"Standardised state names: {fixed_names}")

    before = len(raw)
    raw = raw.drop_duplicates(subset=["state_name", "crime_year"])
    say(f"Duplicate state-year rows removed: {before - len(raw)}")

    raw["crime_year"] = pd.to_numeric(raw["crime_year"], errors="raise").astype("int16")

    ocr_fixed = 0
    ocr_remarks = {}
    for col in CATEGORIES:
        original = raw[col].copy()
        raw[col] = raw[col].map(to_number)
        changed = original.notna() & original.str.contains(r"[lIO]", regex=True, na=False)
        for idx in raw.index[changed]:
            say(f"  OCR/typo fixed: {raw.at[idx, 'state_name']} {raw.at[idx, 'crime_year']} "
                f"[{col}] '{original[idx]}' -> {raw.at[idx, col]}")
            ocr_remarks[(raw.at[idx, "state_name"], int(raw.at[idx, "crime_year"]), col)] = (
                f"Source printed '{original[idx]}'; read as {raw.at[idx, col]} (OCR/typo fix).")
            ocr_fixed += 1
    say(f"Typo/OCR digit corrections: {ocr_fixed}")

    # --- wide -> long ---------------------------------------------------
    long = raw.melt(id_vars=["state_name", "crime_year"], value_vars=list(CATEGORIES),
                    var_name="raw_category", value_name="cases_reported")
    missing = long["cases_reported"].isna().sum()
    long = long.dropna(subset=["cases_reported"]).copy()
    say(f"Missing values ('-' = not reported separately) dropped: {missing} "
        "(Ladakh 2018-2019, reported inside Jammu & Kashmir)")
    long["cases_reported"] = long["cases_reported"].astype("int64")
    if (long["cases_reported"] < 0).any():
        sys.exit("ERROR: negative counts found")

    long["category_name"] = long["raw_category"].map(lambda c: CATEGORIES[c][0])
    long["ipc_section"] = long["raw_category"].map(lambda c: CATEGORIES[c][1])
    long["category_group"] = long["raw_category"].map(lambda c: CATEGORIES[c][2])
    long["state_type"] = long["state_name"].map(lambda s: "Union Territory" if s in UNION_TERRITORIES else "State")
    long["remarks"] = [ocr_remarks.get((s, y, c), REMARKS.get((s, y)))
                       for s, y, c in zip(long["state_name"], long["crime_year"], long["raw_category"])]

    if long.duplicated(["state_name", "crime_year", "category_name"]).any():
        sys.exit("ERROR: duplicate state/year/category rows")

    # --- validation vs official published totals -------------------------
    ref = pd.read_csv(TOTALS_FILE)
    calc = long.groupby(["crime_year", "raw_category"])["cases_reported"].sum().reset_index()
    chk = ref.merge(calc, left_on=["year", "category_column"], right_on=["crime_year", "raw_category"])
    chk["diff"] = chk["cases_reported"] - chk["published_all_india_total"]
    chk[["year", "category_column", "published_all_india_total", "cases_reported", "diff"]] \
        .rename(columns={"cases_reported": "sum_of_state_rows"}) \
        .to_csv(BASE / "validation_report.csv", index=False)
    actual = {(int(r.year), r.category_column): int(r.diff) for r in chk.itertuples() if r.diff != 0}
    say(f"Validation: {len(chk)} year x category sums compared with official All-India totals; "
        f"exact matches: {len(chk) - len(actual)}, differences: {len(actual)}")
    for (y, c), d in sorted(actual.items()):
        say(f"  difference {d:+d}  {y}  {c}  (source-internal inconsistency; values kept as printed)")
    if actual != KNOWN_SOURCE_DISCREPANCIES:
        print("Unexpected validation result:", actual)
        sys.exit("ERROR: totals differ from the documented, known source discrepancies")

    # --- assign deterministic IDs -----------------------------------------
    states = (long[["state_name", "state_type"]].drop_duplicates()
              .sort_values("state_name").reset_index(drop=True))
    states["state_id"] = states.index + 1
    cats = pd.DataFrame([(v[0], v[1], v[2], v[3]) for v in CATEGORIES.values()],
                        columns=["category_name", "ipc_section", "category_group", "description"])
    cats["category_id"] = cats.index + 1
    long = (long.merge(states[["state_name", "state_id"]], on="state_name")
                .merge(cats[["category_name", "category_id"]], on="category_name"))
    long = long.sort_values(["crime_year", "state_id", "category_id"]).reset_index(drop=True)

    # --- crime_data.csv (cleaned, long format) -----------------------------
    out = long[["state_name", "state_type", "crime_year", "category_name", "ipc_section",
                "category_group", "cases_reported", "remarks"]]
    out.to_csv(OUT_CSV, index=False)
    say(f"Wrote {OUT_CSV.name}: {len(out)} rows, {states.shape[0]} states/UTs, "
        f"{cats.shape[0]} categories, years {out.crime_year.min()}-{out.crime_year.max()}")

    # --- insert_data.sql ----------------------------------------------------
    lines = [
        "-- =====================================================================",
        "-- insert_data.sql  (GENERATED by clean_data.py - do not edit by hand)",
        "-- Loads cleaned NCRB data into heranalytics. Safe to re-run.",
        f"-- Source: {DATA_SOURCE}",
        "-- Run AFTER schema.sql",
        "-- =====================================================================",
        "USE heranalytics;",
        "",
        "-- The following three deletes intentionally reload the complete dataset.",
        "-- Temporarily disable Workbench safe-update mode for this session only.",
        "SET SQL_SAFE_UPDATES = 0;",
        "DELETE FROM crime_statistics;",
        "DELETE FROM crime_categories;",
        "DELETE FROM states;",
        "SET SQL_SAFE_UPDATES = 1;",
        "",
        "INSERT INTO states (state_id, state_name, state_type) VALUES",
        ",\n".join(f"  ({r.state_id}, {sql_str(r.state_name)}, {sql_str(r.state_type)})"
                   for r in states.itertuples()) + ";",
        "",
        "INSERT INTO crime_categories (category_id, category_name, ipc_section, category_group, description) VALUES",
        ",\n".join(f"  ({r.category_id}, {sql_str(r.category_name)}, {sql_str(r.ipc_section)}, "
                   f"{sql_str(r.category_group)}, {sql_str(r.description)})" for r in cats.itertuples()) + ";",
        "",
    ]
    rows = [f"  ({r.state_id}, {r.category_id}, {r.crime_year}, {r.cases_reported}, "
            f"{sql_str(DATA_SOURCE)}, {sql_str(r.remarks)})" for r in long.itertuples()]
    for i in range(0, len(rows), 100):
        lines.append("INSERT INTO crime_statistics "
                     "(state_id, category_id, crime_year, cases_reported, data_source, remarks) VALUES")
        lines.append(",\n".join(rows[i:i + 100]) + ";")
        lines.append("")
    lines.append(f"-- {len(rows)} crime_statistics rows inserted")
    OUT_SQL.write_text("\n".join(lines), encoding="utf-8")
    say(f"Wrote {OUT_SQL.name}")

    OUT_REPORT.write_text("\n".join(log) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
