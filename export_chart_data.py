#!/usr/bin/env python3
"""
Prepares Chart.js-ready JSON files (labels + datasets) in ./chart_data/.
  python export_chart_data.py                  # from crime_data.csv (no MySQL needed)
  python export_chart_data.py --source mysql   # from the heranalytics views (needs .env)
The JSON can be served by the future Spring Boot API or loaded by the frontend as-is.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE / "chart_data"


def load(source):
    if source == "csv":
        return pd.read_csv(BASE / "crime_data.csv")
    from db_connection import get_engine
    return pd.read_sql("SELECT state_name, category_name, crime_year, cases_reported FROM vw_crime_details",
                       get_engine())


def dump(name, obj):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=2), encoding="utf-8")
    print("wrote", f"chart_data/{name}.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["csv", "mysql"], default="csv")
    df = load(ap.parse_args().source)
    df["cases_reported"] = df["cases_reported"].astype(int)

    yearly = df.groupby("crime_year")["cases_reported"].sum()
    dump("yearly_trend", {"type": "line", "labels": [int(y) for y in yearly.index],
                          "datasets": [{"label": "Total cases", "data": [int(v) for v in yearly.values]}]})

    top = df.groupby("state_name")["cases_reported"].sum().sort_values(ascending=False).head(10)
    dump("top_10_states", {"type": "bar", "labels": list(top.index),
                           "datasets": [{"label": "Total cases", "data": [int(v) for v in top.values]}]})

    cat = df.groupby("category_name")["cases_reported"].sum().sort_values(ascending=False)
    dump("category_share", {"type": "doughnut", "labels": list(cat.index),
                            "datasets": [{"label": "Total cases", "data": [int(v) for v in cat.values]}]})

    pivot = df.pivot_table(index="crime_year", columns="category_name", values="cases_reported",
                           aggfunc="sum", fill_value=0)
    dump("category_by_year", {"type": "bar-stacked", "labels": [int(y) for y in pivot.index],
                              "datasets": [{"label": c, "data": [int(v) for v in pivot[c]]} for c in pivot.columns]})

    sy = df.pivot_table(index="crime_year", columns="state_name", values="cases_reported",
                        aggfunc="sum", fill_value=0)
    dump("state_by_year", {"type": "line", "labels": [int(y) for y in sy.index],
                           "datasets": [{"label": c, "data": [int(v) for v in sy[c]]} for c in sy.columns]})


if __name__ == "__main__":
    main()
