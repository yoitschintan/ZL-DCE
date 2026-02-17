#!/usr/bin/env python3
"""
Simple script to convert MaStR XML files to CSV format.
Assumes XML files are already downloaded in mastr_data/ directory.
"""

import xml.etree.ElementTree as ET
import csv
from pathlib import Path

# Input/output directory
DATA_DIR = Path("mastr_data")

# XML files to convert
XML_FILES = {
    "EinheitenWind": "EinheitenWind.xml",
    "AnlagenEegWind": "AnlagenEegWind.xml"
}


def xml_to_csv(xml_filename, csv_filename):
    """Convert XML file to CSV format."""
    xml_path = DATA_DIR / xml_filename
    csv_path = DATA_DIR / csv_filename
    
    if not xml_path.exists():
        print(f"✗ {xml_filename} not found in {DATA_DIR}")
        return False
    
    print(f"\n{'='*60}")
    print(f"Converting: {xml_filename}")
    print(f"{'='*60}")
    
    # Parse XML
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # Get namespace if present
    namespace = ''
    if root.tag.startswith('{'):
        namespace = root.tag.split('}')[0] + '}'
    
    # Find all record elements (direct children of root)
    records = list(root)
    print(f"Found {len(records)} records")
    
    # Scan ALL records to find all possible field names
    print("Scanning all records for field names...")
    fieldnames = set()
    for i, record in enumerate(records):
        for child in record:
            fieldname = child.tag.replace(namespace, '')
            fieldnames.add(fieldname)
        
        if (i + 1) % 5000 == 0:
            print(f"  Progress: {i + 1}/{len(records)}", end='\r')
    
    fieldnames = sorted(list(fieldnames))
    print(f"✓ Found {len(fieldnames)} unique fields")
    
    # Write to CSV
    print("Writing CSV...")
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for i, record in enumerate(records):
            row = {}
            for child in record:
                fieldname = child.tag.replace(namespace, '')
                row[fieldname] = child.text if child.text else ''
            writer.writerow(row)
            
            if (i + 1) % 5000 == 0:
                print(f"  Progress: {i + 1}/{len(records)}", end='\r')
    
    size_mb = csv_path.stat().st_size / (1024 * 1024)
    print(f"✓ Saved: {csv_filename} ({size_mb:.1f} MB)")
    return True


def main():
    print("MaStR XML to CSV Converter")
    print("="*60)
    
    if not DATA_DIR.exists():
        print(f"✗ Directory {DATA_DIR} not found!")
        return
    
    success_count: int = 0
    for dataset_name, xml_file in XML_FILES.items():
        csv_file = f"{dataset_name}.csv"
        if xml_to_csv(xml_file, csv_file):
            success_count += 1
    
    print(f"\n{'='*60}")
    print(f"✓ Converted {success_count}/{len(XML_FILES)} files")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
