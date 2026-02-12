#!/usr/bin/env python3
"""
Create visualization showing the relationship between turbine models (Typenbezeichnung)
and manufacturers (Hersteller).
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# Configuration
INPUT_FILE = Path("mastr_data_cleaned/EinheitenWind_normalized.csv")
OUTPUT_DIR = Path("mastr_visualizations")

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)

print("=" * 80)
print("Creating Manufacturer-Model Visualization")
print("=" * 80)

# Load data
print(f"\nLoading: {INPUT_FILE}")
df = pd.read_csv(INPUT_FILE)
print(f"✓ Loaded {len(df):,} records")

# Clean and prepare data
df_clean = df[['Hersteller', 'Typenbezeichnung_normalized']].dropna()
print(f"✓ Records with both Hersteller and Typenbezeichnung: {len(df_clean):,}")

# Create cross-tabulation
print("\nCreating manufacturer-model matrix...")
crosstab = pd.crosstab(
    df_clean['Typenbezeichnung_normalized'],
    df_clean['Hersteller']
)

# Get top manufacturers and models
top_manufacturers = df_clean['Hersteller'].value_counts().head(15).index
top_models = df_clean['Typenbezeichnung_normalized'].value_counts().head(30).index

# Filter to top manufacturers and models
crosstab_filtered = crosstab.loc[top_models, top_manufacturers]

print(f"✓ Showing top 30 models × top 15 manufacturers")

# Create heatmap
print("\nGenerating heatmap...")
fig, ax = plt.subplots(figsize=(16, 12))

# Use log scale for better visibility (some models have 1000s, others have 1s)
crosstab_log = np.log10(crosstab_filtered + 1)  # +1 to handle zeros

sns.heatmap(
    crosstab_log,
    cmap='YlOrRd',
    annot=True,
    fmt='.0f',
    cbar_kws={'label': 'log10(Count + 1)'},
    linewidths=0.5,
    linecolor='gray',
    ax=ax
)

ax.set_xlabel('Hersteller (Manufacturer)', fontsize=13, fontweight='bold')
ax.set_ylabel('Typenbezeichnung (Model)', fontsize=13, fontweight='bold')
ax.set_title('Wind Turbine Models by Manufacturer\nTop 30 Models × Top 15 Manufacturers (log scale)',
             fontsize=15, fontweight='bold', pad=20)

plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()

output_file = OUTPUT_DIR / "8_manufacturer_model_heatmap.png"
fig.savefig(output_file, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"✓ Saved: {output_file.name}")


# Create a second visualization - stacked bar chart showing market share
print("\nGenerating market share visualization...")
fig, ax = plt.subplots(figsize=(16, 10))

# Get top 20 models
top_20_models = df_clean['Typenbezeichnung_normalized'].value_counts().head(20).index

# Create data for stacked bar
model_mfr_data = []
for model in top_20_models:
    model_data = df_clean[df_clean['Typenbezeichnung_normalized'] == model]
    mfr_counts = model_data['Hersteller'].value_counts()
    top_mfr = mfr_counts.index[0] if len(mfr_counts) > 0 else 'Unknown'
    total = len(model_data)
    model_mfr_data.append({
        'Model': model,
        'Manufacturer': top_mfr,
        'Count': total
    })

model_df = pd.DataFrame(model_mfr_data)

# Color by manufacturer
unique_mfrs = model_df['Manufacturer'].unique()
colors = plt.cm.Set3(np.linspace(0, 1, len(unique_mfrs)))
mfr_colors = {mfr: colors[i] for i, mfr in enumerate(unique_mfrs)}

bar_colors = [mfr_colors[mfr] for mfr in model_df['Manufacturer']]

bars = ax.barh(range(len(model_df)), model_df['Count'], color=bar_colors, edgecolor='black', linewidth=0.5)

ax.set_yticks(range(len(model_df)))
ax.set_yticklabels(model_df['Model'])
ax.set_xlabel('Number of Turbines', fontsize=13, fontweight='bold')
ax.set_ylabel('Model (Typenbezeichnung)', fontsize=13, fontweight='bold')
ax.set_title('Top 20 Turbine Models (colored by primary manufacturer)',
             fontsize=15, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)

# Add value labels
for i, (bar, count) in enumerate(zip(bars, model_df['Count'])):
    ax.text(count + 15, i, f"{count:,}", va='center', fontsize=9)

# Add legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=mfr_colors[mfr], label=mfr) 
                   for mfr in sorted(unique_mfrs)]
ax.legend(handles=legend_elements, title='Manufacturer', 
          loc='lower right', fontsize=9)

plt.tight_layout()

output_file2 = OUTPUT_DIR / "9_top_models_by_manufacturer.png"
fig.savefig(output_file2, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"✓ Saved: {output_file2.name}")


# Create detailed manufacturer-model breakdown
print("\nGenerating detailed breakdown visualization...")
fig, axes = plt.subplots(2, 2, figsize=(18, 14))
fig.suptitle('Turbine Model Distribution by Top Manufacturers', 
             fontsize=16, fontweight='bold')

# Select 4 top manufacturers
top_4_mfrs = df_clean['Hersteller'].value_counts().head(4).index

for idx, mfr in enumerate(top_4_mfrs):
    ax = axes[idx // 2, idx % 2]
    
    # Get models for this manufacturer
    mfr_data = df_clean[df_clean['Hersteller'] == mfr]
    model_counts = mfr_data['Typenbezeichnung_normalized'].value_counts().head(15)
    
    # Create bar chart
    colors_gradient = plt.cm.viridis(np.linspace(0.3, 0.9, len(model_counts)))
    bars = ax.barh(range(len(model_counts)), model_counts.values, 
                   color=colors_gradient, edgecolor='black', linewidth=0.5)
    
    ax.set_yticks(range(len(model_counts)))
    ax.set_yticklabels(model_counts.index, fontsize=9)
    ax.set_xlabel('Number of Turbines', fontsize=11)
    ax.set_title(f'{mfr}\n({len(mfr_data):,} total turbines)', 
                fontsize=12, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, count) in enumerate(zip(bars, model_counts.values)):
        ax.text(count + max(model_counts.values) * 0.02, i, 
               f'{count:,}', va='center', fontsize=8)

plt.tight_layout()

output_file3 = OUTPUT_DIR / "10_manufacturer_details.png"
fig.savefig(output_file3, dpi=300, bbox_inches='tight')
plt.close(fig)
print(f"✓ Saved: {output_file3.name}")

# Print summary statistics
print("\n" + "=" * 80)
print("Summary Statistics:")
print("=" * 80)

print("\nTop 10 Manufacturer-Model Combinations:")
model_mfr_combo = df_clean.groupby(['Hersteller', 'Typenbezeichnung_normalized']).size()
model_mfr_combo = model_mfr_combo.sort_values(ascending=False).head(10)

for i, ((mfr, model), count) in enumerate(model_mfr_combo.items(), 1):
    print(f"{i:2d}. {mfr:<25} × {model:<20} = {count:>6,} turbines")

print("\n" + "=" * 80)
print("✓ All visualizations created!")
print("=" * 80)
