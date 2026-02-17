#!/usr/bin/env python3
"""
Analyze Typenbezeichnung column to identify all unique values and patterns.
This will help create a normalization mapping.
"""

import pandas as pd
from pathlib import Path
from collections import Counter

# Load data
INPUT_FILE = Path("mastr_data_cleaned/EinheitenWind.csv")

print("=" * 80)
print("Typenbezeichnung Analysis")
print("=" * 80)

df = pd.read_csv(INPUT_FILE)

# Get all unique Typenbezeichnung values
typ_column = df['Typenbezeichnung'].dropna()
unique_types = typ_column.value_counts()

print(f"\nTotal records: {len(df):,}")
print(f"Records with Typenbezeichnung: {len(typ_column):,}")
print(f"Unique Typenbezeichnung values: {len(unique_types):,}")

# Show top 50 most common types
print("\n" + "=" * 80)
print("Top 50 Most Common Typenbezeichnung (with counts):")
print("=" * 80)
for i, (typ, count) in enumerate(unique_types.head(50).items(), 1):
    print(f"{i:3d}. {typ:<50} ({count:>5,} turbines)")

# Save all unique types to a file for review
output_file = Path("typenbezeichnung_unique.txt")
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("All Unique Typenbezeichnung Values (sorted by frequency)\n")
    f.write("=" * 80 + "\n\n")
    for typ, count in unique_types.items():
        f.write(f"{typ} | Count: {count}\n")

print(f"\n[OK] Full list saved to: {output_file}")

# Analyze patterns - look for common prefixes/models
print("\n" + "=" * 80)
print("Pattern Analysis - Detecting model families:")
print("=" * 80)

# Extract potential model numbers (e.g., V126, E-115, etc.)
def extract_model_pattern(s):
    """Extract base model pattern from type designation."""
    if pd.isna(s):
        return None
    s = str(s).upper().strip()
    # Simple pattern extraction - first word/code
    import re
    # Look for patterns like V126, E-115, AN 500, etc.
    match = re.match(r'^([A-Z]+[-\s]?\d+)', s)
    if match:
        return match.group(1).replace(' ', '-')
    return None

df['ModelPattern'] = df['Typenbezeichnung'].apply(extract_model_pattern)
model_patterns = df['ModelPattern'].value_counts().head(30)

print("Top 30 extracted model patterns:")
for i, (pattern, count) in enumerate(model_patterns.items(), 1):
    print(f"{i:3d}. {pattern:<20} ({count:>5,} turbines)")

print("\n" + "=" * 80)
print("Examples of variations for same model:")
print("=" * 80)

# Show examples of V126 variations
v126_examples = typ_column[typ_column.str.contains('126', case=False, na=False)].unique()[:15]
print("\nV126-like variations (showing first 15):")
for ex in v126_examples:
    print(f"  - {ex}")

# Show examples of E-115 variations
e115_examples = typ_column[typ_column.str.contains('115', case=False, na=False)].unique()[:15]
print("\nE-115-like variations (showing first 15):")
for ex in e115_examples:
    print(f"  - {ex}")

print("\n" + "=" * 80)
