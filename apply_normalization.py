#!/usr/bin/env python3
"""
Apply normalization to the dataset and save a new cleaned version.
"""

import pandas as pd
from pathlib import Path
from normalize_typenbezeichnung import normalize_typenbezeichnung

# Paths
INPUT_FILE = Path("mastr_data_cleaned/EinheitenWind.csv")
OUTPUT_FILE = Path("mastr_data_cleaned/EinheitenWind_normalized.csv")

print("=" * 80)
print("Applying Typenbezeichnung Normalization to Dataset")
print("=" * 80)

# Load data
print(f"\nLoading: {INPUT_FILE}")
df = pd.read_csv(INPUT_FILE)
print(f"✓ Loaded {len(df):,} records")

# Apply normalization
print("\nApplying normalization...")
df['Typenbezeichnung_normalized'] = df['Typenbezeichnung'].apply(normalize_typenbezeichnung)

# Show statistics
orig_unique = df['Typenbezeichnung'].nunique()
norm_unique = df['Typenbezeichnung_normalized'].nunique()

print(f"\n✓ Normalization complete:")
print(f"  - Original unique values: {orig_unique:,}")
print(f"  - Normalized unique values: {norm_unique:,}")
print(f"  - Reduction: {orig_unique - norm_unique:,} variations collapsed")

# Show some examples
print("\n" + "=" * 80)
print("Sample of normalization results:")
print("=" * 80)

sample = df[['Typenbezeichnung', 'Typenbezeichnung_normalized']].dropna()
sample = sample[sample['Typenbezeichnung'] != sample['Typenbezeichnung_normalized']].head(10)

for idx, row in sample.iterrows():
    print(f"  {row['Typenbezeichnung']:<40} → {row['Typenbezeichnung_normalized']}")

# Save to new file
print(f"\nSaving to: {OUTPUT_FILE}")
df.to_csv(OUTPUT_FILE, index=False)

size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)
print(f"✓ Saved: {size_mb:.1f} MB")

print("\n" + "=" * 80)
print("✓ Normalized dataset created!")
print("=" * 80)
