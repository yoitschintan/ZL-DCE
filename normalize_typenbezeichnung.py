#!/usr/bin/env python3
"""
Typenbezeichnung Normalization Mapping

This module provides a comprehensive mapping to normalize all variations
of wind turbine type designations to standardized canonical names.

The mapping is created based on analysis of 5,048 unique Typenbezeichnung values
from 41,728 wind turbine records.

Strategy:
1. Manual mapping for known common variations
2. Automatic normalization rules for pattern-based variations
3. Fallback to cleaned version if no specific mapping exists
"""

import re
import pandas as pd
from pathlib import Path


# =============================================================================
# MANUAL MAPPINGS - Common variations that need explicit mapping
# =============================================================================

# Format: { "raw_value": "canonical_name" }
MANUAL_MAPPINGS = {
    # Enercon E-40 variations
    "E40": "E-40",
    "E 40": "E-40",
    "Enercon E40": "E-40",
    "ENERCON E-40": "E-40",
    
    # Enercon E-53 variations
    "E53": "E-53",
    "E 53": "E-53",
    
    # Enercon E-66 variations
    "E66": "E-66",
    "E 66": "E-66",
    "E66/18.70": "E-66",
    "Enercon E66": "E-66",
    
    # Enercon E-70 variations
    "E70": "E-70",
    "E 70": "E-70",
    "Enercon E70": "E-70",
    
    # Enercon E-82 variations
    "E82": "E-82",
    "E 82": "E-82",
    "Enercon E82": "E-82",
    
    # Enercon E-92 variations
    "E92": "E-92",
    
    # Enercon E-101 variations
    "E101": "E-101",
    "E 101": "E-101",
    "Enercon E101": "E-101",
    
    # Enercon E-115 variations
    "E115": "E-115",
    "E 115": "E-115",
    "Enercon E115": "E-115",
    "ENERCON E-115": "E-115",
    
    # Enercon E-126 variations
    "E126": "E-126",
    "E 126": "E-126",
    
    # Enercon E-138 variations
    "E138": "E-138",
    
    # Vestas V47 variations
    "V 47": "V47",
    "Vestas V47": "V47",
    
    # Vestas V52 variations
    "V 52": "V52",
    "Vestas V52": "V52",
    
    # Vestas V80 variations
    "V 80": "V80",
    "Vestas V80": "V80",
    
    # Vestas V90 variations
    "V 90": "V90",
    "Vestas V90": "V90",
    
    # Vestas V112 variations
    "V 112": "V112",
    "Vestas V112": "V112",
    
    # Vestas V126 variations
    "V 126": "V126",
    "V-126": "V126",
    "Vestas V126": "V126",
    "Vestas V-126": "V126",
    
    # Vestas V136 variations
    "V 136": "V136",
    "Vestas V136": "V136",
    
    # Vestas V150 variations
    "V 150": "V150",
    "Vestas V150": "V150",
    
    # Nordex variations
    "N 60": "N60",
    "N 117": "N117",
    "Nordex N117": "N117",
    
    # Senvion/REpower MM variations
    "MM 82": "MM82",
    "MM 92": "MM92",
    "MD 77": "MD77",
}


# =============================================================================
# AUTOMATED NORMALIZATION FUNCTIONS
# =============================================================================

def normalize_typenbezeichnung(raw_value):
    """
    Normalize a Typenbezeichnung value to its canonical form.
    
    Args:
        raw_value: Raw type designation string
        
    Returns:
        Normalized canonical name
    """
    if pd.isna(raw_value) or raw_value == '':
        return None
    
    # Convert to string and strip whitespace
    value = str(raw_value).strip()
    
    # Check manual mapping first
    if value in MANUAL_MAPPINGS:
        return MANUAL_MAPPINGS[value]
    
    # Apply normalization rules
    normalized = value
    
    # Rule 1: Remove manufacturer names at the start
    manufacturers = ['Enercon', 'ENERCON', 'Vestas', 'VESTAS', 'Nordex', 
                    'NORDEX', 'Siemens', 'SIEMENS', 'GE', 'Senvion']
    for mfr in manufacturers:
        if normalized.startswith(mfr + ' '):
            normalized = normalized[len(mfr)+1:]
        elif normalized.startswith(mfr + '-'):
            normalized = normalized[len(mfr)+1:]
    
    # Rule 2: Standardize spacing around dashes
    # "E - 115" or "E -115" -> "E-115"
    normalized = re.sub(r'([A-Z]+)\s*-\s*(\d+)', r'\1-\2', normalized)
    
    # Rule 3: Remove extra spaces
    # "V 126" -> "V126" for Vestas models (no dash)
    # Only for Vestas (V prefix without dash) and Nordex (N prefix)
    if re.match(r'^[VN]\s+\d+', normalized):
        normalized = re.sub(r'\s+', '', normalized.split()[0] + normalized.split()[1])
    
    # Rule 4: Extract base model (remove power ratings, etc.)
    # "V126-3.3/3.45MW BWC" -> "V126"
    # "E-115/3000" -> "E-115"
    # But keep important variants like "E-70 E4", "E-82 E2"
    
    # For Enercon: keep E2, E3, E4, EP3, EP4, EP5 variants
    enercon_variant = re.match(r'^(E-\d+)\s+(E\d|EP\d)', normalized)
    if enercon_variant:
        return enercon_variant.group(0)  # Keep "E-115 E2" format
    
    # For others: extract base model
    base_model = re.match(r'^([A-Z]+-?\d+)', normalized)
    if base_model:
        base = base_model.group(1)
        
        # Special handling for SWT (Siemens Wind Turbine)
        if normalized.startswith('SWT-'):
            swt_match = re.match(r'^(SWT-\d+\.?\d*-\d+)', normalized)
            if swt_match:
                return swt_match.group(1)
        
        # For simple models, return the base
        return base
    
    # Rule 5: Handle special patterns
    # "3.2M114" type designations
    if re.match(r'^\d+\.\d+M\d+', normalized):
        return normalized.split()[0]  # Return first part only
    
    # If no rules matched, return the cleaned value
    return normalized


def create_full_mapping_dict(df):
    """
    Create a complete mapping dictionary from all unique values in the dataset.
    
    Args:
        df: DataFrame with Typenbezeichnung column
        
    Returns:
        Dictionary mapping raw values to normalized values
    """
    unique_values = df['Typenbezeichnung'].dropna().unique()
    
    mapping = {}
    for raw in unique_values:
        normalized = normalize_typenbezeichnung(raw)
        if normalized:
            mapping[raw] = normalized
    
    return mapping


def apply_normalization(df, column_name='Typenbezeichnung'):
    """
    Apply normalization to a DataFrame column.
    
    Args:
        df: DataFrame to modify
        column_name: Name of column to normalize
        
    Returns:
        DataFrame with new normalized column
    """
    df = df.copy()
    new_col_name = f'{column_name}_normalized'
    df[new_col_name] = df[column_name].apply(normalize_typenbezeichnung)
    return df


# =============================================================================
# MAIN EXECUTION - Generate and save the mapping
# =============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("Typenbezeichnung Normalization - Creating Mapping")
    print("=" * 80)
    
    # Load data
    input_file = Path("mastr_data_cleaned/EinheitenWind.csv")
    print(f"\nLoading data from: {input_file}")
    df = pd.read_csv(input_file)
    
    # Create mapping
    print("Creating normalization mapping...")
    mapping = create_full_mapping_dict(df)
    
    # Statistics
    unique_raw = len(mapping)
    unique_normalized = len(set(mapping.values()))
    print(f"\n✓ Created mapping:")
    print(f"  - Unique raw values: {unique_raw:,}")
    print(f"  - Unique normalized values: {unique_normalized:,}")
    print(f"  - Reduction: {unique_raw - unique_normalized:,} variations collapsed")
    
    # Save mapping to CSV for review
    output_file = Path("typenbezeichnung_mapping.csv")
    mapping_df = pd.DataFrame([
        {'raw': k, 'normalized': v} 
        for k, v in sorted(mapping.items(), key=lambda x: x[1])
    ])
    mapping_df.to_csv(output_file, index=False)
    print(f"\n✓ Mapping saved to: {output_file}")
    
    # Show examples of consolidation
    print("\n" + "=" * 80)
    print("Examples of Normalization:")
    print("=" * 80)
    
    # Group by normalized value to show consolidation
    from collections import defaultdict
    grouped = defaultdict(list)
    for raw, norm in mapping.items():
        grouped[norm].append(raw)
    
    # Show some examples with multiple variations
    examples = [(norm, raws) for norm, raws in grouped.items() if len(raws) > 5]
    examples.sort(key=lambda x: len(x[1]), reverse=True)
    
    for i, (norm, raws) in enumerate(examples[:10], 1):
        print(f"\n{i}. '{norm}' consolidates {len(raws)} variations:")
        for raw in sorted(raws)[:8]:  # Show first 8
            print(f"     - {raw}")
        if len(raws) > 8:
            print(f"     ... and {len(raws) - 8} more")
    
    print("\n" + "=" * 80)
    print("✓ Normalization mapping complete!")
    print("=" * 80)
