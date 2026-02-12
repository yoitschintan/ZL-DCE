#!/usr/bin/env python3
"""
Filter MaStR CSV files to include only specific columns.
Creates cleaned versions in a new folder.
"""

import csv
from pathlib import Path

# Directories
INPUT_DIR = Path("mastr_data")
OUTPUT_DIR = Path("mastr_data_cleaned")

# Columns to keep (from user's images)
COLUMNS_TO_KEEP = [
    "Land",
    "Bundesland",
    "Landkreis",
    "Gemeinde",
    "Postleitzahl",
    "Ort",
    "Laengengrad",
    "Breitengrad",
    "Registrierungsdatum",
    "Inbetriebnahmedatum",
    "EinheitSystemstatus",
    "EinheitBetriebsstatus",
    "Energietraeger",
    "Bruttoleistung",
    "Nettonennleistung",
    "NameWindpark",
    "WindAnLandOderAufSee",
    "Hersteller",
    "Technologie",
    "Typenbezeichnung",
    "Nabenhoehe",
    "Rotordurchmesser",
    "Rotorblattenteisungssystem"
]

# Files to process
CSV_FILES = [
    "EinheitenWind.csv",
    "AnlagenEegWind.csv"
]


def filter_csv(input_file, output_file):
    """Filter CSV to keep only specified columns."""
    
    print(f"\nProcessing: {input_file.name}")
    print("=" * 60)
    
    # Read the CSV and check which columns exist
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        original_columns = reader.fieldnames
        
        # Find which requested columns exist in the file
        available_columns = [col for col in COLUMNS_TO_KEEP if col in original_columns]
        missing_columns = [col for col in COLUMNS_TO_KEEP if col not in original_columns]
        
        print(f"Original columns: {len(original_columns)}")
        print(f"Requested columns: {len(COLUMNS_TO_KEEP)}")
        print(f"Available columns: {len(available_columns)}")
        
        if missing_columns:
            print(f"\n⚠ Missing columns ({len(missing_columns)}):")
            for col in missing_columns:
                print(f"  - {col}")
        
        # Write filtered CSV
        print(f"\nWriting filtered CSV with {len(available_columns)} columns...")
        
        with open(output_file, 'w', newline='', encoding='utf-8') as out_f:
            writer = csv.DictWriter(out_f, fieldnames=available_columns)
            writer.writeheader()
            
            # Reset file pointer
            f.seek(0)
            reader = csv.DictReader(f)
            
            count = 0
            for row in reader:
                filtered_row = {col: row[col] for col in available_columns}
                writer.writerow(filtered_row)
                count += 1
                
                if count % 5000 == 0:
                    print(f"  Processed {count} rows...", end='\r')
        
        print(f"✓ Filtered {count} rows")
        
        # Show file size
        size_mb = output_file.stat().st_size / (1024 * 1024)
        print(f"✓ Output file: {output_file.name} ({size_mb:.1f} MB)")
        
        return len(available_columns), len(missing_columns), count


def main():
    """Main execution."""
    print("=" * 60)
    print("MaStR CSV Filter")
    print("=" * 60)
    print(f"Input directory: {INPUT_DIR}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Filtering to {len(COLUMNS_TO_KEEP)} columns")
    
    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"\n✓ Created output directory: {OUTPUT_DIR}")
    
    # Process each file
    total_files = 0
    for csv_file in CSV_FILES:
        input_path = INPUT_DIR / csv_file
        
        if not input_path.exists():
            print(f"\n⚠ Skipping {csv_file} - file not found")
            continue
        
        output_path = OUTPUT_DIR / csv_file
        filter_csv(input_path, output_path)
        total_files += 1
    
    print("\n" + "=" * 60)
    print(f"✓ Processed {total_files} files")
    print(f"✓ Cleaned files saved in: {OUTPUT_DIR.absolute()}")
    print("=" * 60)


if __name__ == "__main__":
    main()
