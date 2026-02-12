#!/usr/bin/env python3
"""
Comprehensive data visualization for MaStR Wind Energy data.
Creates multiple charts showing geographic, technical, and temporal distributions.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import numpy as np

# Configuration
INPUT_FILE = Path("mastr_data_cleaned/EinheitenWind.csv")
OUTPUT_DIR = Path("mastr_visualizations")

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def load_data():
    """Load and prepare the data."""
    print("Loading data...")
    df = pd.read_csv(INPUT_FILE)
    
    # Convert date columns
    date_cols = ['Registrierungsdatum', 'Inbetriebnahmedatum']
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    # Convert numeric columns
    numeric_cols = ['Bruttoleistung', 'Nettonennleistung', 'Nabenhoehe', 
                    'Rotordurchmesser', 'Laengengrad', 'Breitengrad']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print(f"✓ Loaded {len(df)} records")
    return df

def create_geographic_map(df):
    """Create a geographic scatter plot of wind turbines."""
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Filter valid coordinates
    valid_coords = df.dropna(subset=['Laengengrad', 'Breitengrad'])
    
    # Create scatter plot
    scatter = ax.scatter(
        valid_coords['Laengengrad'],
        valid_coords['Breitengrad'],
        c=valid_coords['Bruttoleistung'],
        cmap='YlOrRd',
        alpha=0.6,
        s=10,
        edgecolors='none'
    )
    
    ax.set_xlabel('Längengrad (Longitude)', fontsize=12)
    ax.set_ylabel('Breitengrad (Latitude)', fontsize=12)
    ax.set_title('Geographic Distribution of Wind Turbines in Germany\nColored by Gross Power Capacity', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Add colorbar
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Bruttoleistung (kW)', fontsize=11)
    
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    return fig

def create_bundesland_distribution(df):
    """Create bar chart of wind turbines by Bundesland."""
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Count by Bundesland (top 16)
    bundesland_counts = df['Bundesland'].value_counts().head(16)
    
    # Create bar chart
    colors = plt.cm.viridis(np.linspace(0, 1, len(bundesland_counts)))
    bars = ax.barh(range(len(bundesland_counts)), bundesland_counts.values, color=colors)
    
    ax.set_yticks(range(len(bundesland_counts)))
    ax.set_yticklabels(bundesland_counts.index)
    ax.set_xlabel('Number of Wind Turbines', fontsize=12)
    ax.set_title('Wind Turbine Distribution by Bundesland (State)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, bundesland_counts.values)):
        ax.text(value + 50, i, f'{value:,}', va='center', fontsize=9)
    
    plt.tight_layout()
    return fig

def create_installation_timeline(df):
    """Create timeline of installations over time."""
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Filter valid dates
    valid_dates = df.dropna(subset=['Inbetriebnahmedatum'])
    
    # Group by year and month
    valid_dates['Year'] = valid_dates['Inbetriebnahmedatum'].dt.year
    installations_by_year = valid_dates['Year'].value_counts().sort_index()
    
    # Filter reasonable years (2000-2026)
    installations_by_year = installations_by_year[(installations_by_year.index >= 2000) & 
                                                   (installations_by_year.index <= 2026)]
    
    ax.bar(installations_by_year.index, installations_by_year.values, 
           color='steelblue', alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Number of Installations', fontsize=12)
    ax.set_title('Wind Turbine Installations Timeline (Inbetriebnahmedatum)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    return fig

def create_power_distribution(df):
    """Create distribution plots for power capacities."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Bruttoleistung
    valid_brutto = df['Bruttoleistung'].dropna()
    axes[0].hist(valid_brutto / 1000, bins=50, color='coral', alpha=0.7, edgecolor='black')
    axes[0].set_xlabel('Bruttoleistung (MW)', fontsize=12)
    axes[0].set_ylabel('Frequency', fontsize=12)
    axes[0].set_title('Distribution of Gross Power Capacity', fontsize=12, fontweight='bold')
    axes[0].grid(axis='y', alpha=0.3)
    axes[0].axvline(valid_brutto.median() / 1000, color='red', linestyle='--', 
                    label=f'Median: {valid_brutto.median()/1000:.2f} MW')
    axes[0].legend()
    
    # Nettonennleistung
    valid_netto = df['Nettonennleistung'].dropna()
    axes[1].hist(valid_netto / 1000, bins=50, color='skyblue', alpha=0.7, edgecolor='black')
    axes[1].set_xlabel('Nettonennleistung (MW)', fontsize=12)
    axes[1].set_ylabel('Frequency', fontsize=12)
    axes[1].set_title('Distribution of Net Rated Power', fontsize=12, fontweight='bold')
    axes[1].grid(axis='y', alpha=0.3)
    axes[1].axvline(valid_netto.median() / 1000, color='red', linestyle='--',
                    label=f'Median: {valid_netto.median()/1000:.2f} MW')
    axes[1].legend()
    
    plt.tight_layout()
    return fig

def create_technical_specs(df):
    """Create scatter plot of technical specifications."""
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Filter valid data
    valid_specs = df.dropna(subset=['Nabenhoehe', 'Rotordurchmesser', 'Bruttoleistung'])
    
    # Create scatter plot
    scatter = ax.scatter(
        valid_specs['Rotordurchmesser'],
        valid_specs['Nabenhoehe'],
        c=valid_specs['Bruttoleistung'] / 1000,
        s=30,
        alpha=0.6,
        cmap='plasma',
        edgecolors='black',
        linewidth=0.5
    )
    
    ax.set_xlabel('Rotor Diameter (m)', fontsize=12)
    ax.set_ylabel('Hub Height (m)', fontsize=12)
    ax.set_title('Wind Turbine Technical Specifications\nHub Height vs Rotor Diameter (colored by Power)',
                 fontsize=14, fontweight='bold', pad=20)
    
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Bruttoleistung (MW)', fontsize=11)
    
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    return fig

def create_manufacturer_distribution(df):
    """Create bar chart of top manufacturers."""
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Top 15 manufacturers
    top_manufacturers = df['Hersteller'].value_counts().head(15)
    
    colors = plt.cm.Set3(np.linspace(0, 1, len(top_manufacturers)))
    bars = ax.barh(range(len(top_manufacturers)), top_manufacturers.values, color=colors)
    
    ax.set_yticks(range(len(top_manufacturers)))
    ax.set_yticklabels(top_manufacturers.index)
    ax.set_xlabel('Number of Turbines', fontsize=12)
    ax.set_title('Top 15 Wind Turbine Manufacturers', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, top_manufacturers.values)):
        ax.text(value + 20, i, f'{value:,}', va='center', fontsize=9)
    
    plt.tight_layout()
    return fig

def create_status_distribution(df):
    """Create pie charts for status distributions."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    
    # System Status
    system_status = df['EinheitSystemstatus'].value_counts().head(8)
    colors1 = plt.cm.Pastel1(np.linspace(0, 1, len(system_status)))
    axes[0].pie(system_status.values, labels=system_status.index, autopct='%1.1f%%',
                colors=colors1, startangle=90)
    axes[0].set_title('Distribution by System Status', fontsize=12, fontweight='bold', pad=20)
    
    # Operating Status
    operating_status = df['EinheitBetriebsstatus'].value_counts().head(8)
    colors2 = plt.cm.Pastel2(np.linspace(0, 1, len(operating_status)))
    axes[1].pie(operating_status.values, labels=operating_status.index, autopct='%1.1f%%',
                colors=colors2, startangle=90)
    axes[1].set_title('Distribution by Operating Status', fontsize=12, fontweight='bold', pad=20)
    
    plt.tight_layout()
    return fig

def main():
    """Main execution."""
    print("=" * 70)
    print("MaStR Wind Energy Data Visualization")
    print("=" * 70)
    
    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"Output directory: {OUTPUT_DIR.absolute()}\n")
    
    # Load data
    df = load_data()
    
    # Print basic statistics
    print("\nDataset Statistics:")
    print(f"  Total records: {len(df):,}")
    print(f"  Date range: {df['Inbetriebnahmedatum'].min()} to {df['Inbetriebnahmedatum'].max()}")
    print(f"  Total capacity: {df['Bruttoleistung'].sum() / 1e6:.2f} GW")
    print(f"  Unique states: {df['Bundesland'].nunique()}")
    print(f"  Unique manufacturers: {df['Hersteller'].nunique()}")
    
    # Create visualizations
    visualizations = [
        ("1_geographic_map.png", create_geographic_map, "Geographic distribution map"),
        ("2_bundesland_distribution.png", create_bundesland_distribution, "Bundesland distribution"),
        ("3_installation_timeline.png", create_installation_timeline, "Installation timeline"),
        ("4_power_distribution.png", create_power_distribution, "Power capacity distributions"),
        ("5_technical_specs.png", create_technical_specs, "Technical specifications"),
        ("6_manufacturers.png", create_manufacturer_distribution, "Top manufacturers"),
        ("7_status_distribution.png", create_status_distribution, "Status distributions"),
    ]
    
    print("\nGenerating visualizations...")
    for filename, func, description in visualizations:
        print(f"  Creating: {description}...")
        fig = func(df)
        output_path = OUTPUT_DIR / filename
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"    ✓ Saved: {filename}")
    
    print("\n" + "=" * 70)
    print(f"✓ Generated {len(visualizations)} visualizations")
    print(f"✓ All files saved in: {OUTPUT_DIR.absolute()}")
    print("=" * 70)

if __name__ == "__main__":
    main()
