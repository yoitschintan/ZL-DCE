#!/usr/bin/env python3
"""
Sort wind turbine data by German federal state (Bundesland).

Reads EinheitenWind_normalized.csv and splits it into separate CSV files
per state, stored in mastr_data_by_state/.

Bundesland codes (from MaStR registry) are mapped to state names.
Coordinates (Laengengrad/Breitengrad) are preserved in the output.
"""

import csv
from pathlib import Path

# Input/output paths
INPUT_CSV = Path("mastr_data_cleaned") / "EinheitenWind_normalized.csv"
OUTPUT_DIR = Path("mastr_data_by_state")

# MaStR Bundesland code -> (State name, safe filename)
BUNDESLAND_MAP = {
    1400: ("Brandenburg", "Brandenburg"),
    1401: ("Berlin", "Berlin"),
    1402: ("Baden-Württemberg", "Baden-Wuerttemberg"),
    1403: ("Bayern", "Bayern"),
    1404: ("Bremen", "Bremen"),
    1405: ("Hessen", "Hessen"),
    1406: ("Hamburg", "Hamburg"),
    1407: ("Mecklenburg-Vorpommern", "Mecklenburg-Vorpommern"),
    1408: ("Niedersachsen", "Niedersachsen"),
    1409: ("Nordrhein-Westfalen", "Nordrhein-Westfalen"),
    1410: ("Rheinland-Pfalz", "Rheinland-Pfalz"),
    1411: ("Schleswig-Holstein", "Schleswig-Holstein"),
    1412: ("Saarland", "Saarland"),
    1413: ("Sachsen", "Sachsen"),
    1414: ("Sachsen-Anhalt", "Sachsen-Anhalt"),
    1415: ("Thüringen", "Thueringen"),
    1416: ("Offshore", "Offshore"),
}


def sort_by_state():
    """Read the CSV and split into per-state files."""
    if not INPUT_CSV.exists():
        print(f"✗ Input file not found: {INPUT_CSV}")
        return

    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Read all rows
    print(f"Reading {INPUT_CSV}...")
    with open(INPUT_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows_by_state = {}

        for row in reader:
            try:
                code = int(row["Bundesland"])
            except (ValueError, KeyError):
                code = None

            if code in BUNDESLAND_MAP:
                state_name, safe_name = BUNDESLAND_MAP[code]
            else:
                state_name = "Unknown"
                safe_name = "Unknown"

            if safe_name not in rows_by_state:
                rows_by_state[safe_name] = {
                    "display_name": state_name,
                    "rows": [],
                }
            rows_by_state[safe_name]["rows"].append(row)

    # Write per-state CSVs
    print(f"\n{'State':<30} {'Records':>8}")
    print("-" * 40)

    total = 0
    for safe_name in sorted(rows_by_state.keys()):
        info = rows_by_state[safe_name]
        state_rows = info["rows"]
        display_name = info["display_name"]
        count = len(state_rows)
        total += count

        out_path = OUTPUT_DIR / f"{safe_name}.csv"
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(state_rows)

        print(f"  {display_name:<28} {count:>8}")

    print("-" * 40)
    print(f"  {'TOTAL':<28} {total:>8}")
    print(f"\n[OK] Written {len(rows_by_state)} state files to {OUTPUT_DIR}/")


if __name__ == "__main__":
    sort_by_state()
