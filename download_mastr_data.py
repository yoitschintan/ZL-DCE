#!/usr/bin/env python3
"""
Script to download and convert German Marktstammdatenregister (MaStR) datasets to CSV.

This script downloads the complete MaStR data export and extracts:
1. 5.5.1 EinheitenWind (Wind units)
2. 5.5.16 AnlagenEegWind (EEG wind installations)

The XML files are then converted to CSV format for easier analysis.
"""

import os
import requests
import zipfile
import xml.etree.ElementTree as ET
import csv
from pathlib import Path
from datetime import datetime
from typing import List, Dict

# URLs for downloading data
DOWNLOAD_URL = "https://download.marktstammdatenregister.de/Gesamtdatenexport_20260212_25.2.zip"
DOCUMENTATION_URL = "https://www.marktstammdatenregister.de/MaStRHilfe/files/gesamtdatenexport/Dokumentation%20MaStR%20Gesamtdatenexport.zip"

# Output directory
OUTPUT_DIR = Path("mastr_data")

# Dataset filenames to look for in the ZIP
DATASETS = {
    "EinheitenWind": "EinheitenWind.xml",
    "AnlagenEegWind": "AnlagenEegWind.xml"
}


def download_file(url: str, filename: str) -> str:
    """Download a file from URL and save it locally."""
    print(f"Downloading {filename}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    filepath = OUTPUT_DIR / filename
    total_size = int(response.headers.get('content-length', 0))
    block_size = 8192
    downloaded = 0
    
    with open(filepath, 'wb') as f:
        for chunk in response.iter_content(chunk_size=block_size):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    progress = (downloaded / total_size) * 100
                    print(f"\rProgress: {progress:.1f}% ({downloaded / (1024*1024):.1f} MB / {total_size / (1024*1024):.1f} MB)", end='')
    
    print(f"\n✓ Downloaded {filename}")
    return str(filepath)


def extract_xml_from_zip(zip_path: str) -> Dict[str, str]:
    """Extract specific XML files from the ZIP archive."""
    print(f"\nExtracting XML files from {zip_path}...")
    extracted_files = {}
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        # List all files in the ZIP
        all_files = zip_ref.namelist()
        
        # Find and extract our target files
        for dataset_name, dataset_file in DATASETS.items():
            # Look for the file (might be in a subdirectory)
            matching_files = [f for f in all_files if dataset_file in f]
            
            if matching_files:
                file_to_extract = matching_files[0]
                print(f"Found {dataset_name}: {file_to_extract}")
                
                # Extract to output directory
                extracted_path = zip_ref.extract(file_to_extract, OUTPUT_DIR)
                extracted_files[dataset_name] = extracted_path
                print(f"✓ Extracted {dataset_name}")
            else:
                print(f"⚠ Warning: {dataset_file} not found in ZIP archive")
                print(f"  Available files: {', '.join(all_files[:10])}...")
    
    return extracted_files


def xml_to_csv(xml_path: str, csv_path: str):
    """Convert XML file to CSV format."""
    print(f"\nConverting {os.path.basename(xml_path)} to CSV...")
    
    try:
        # Parse the XML file
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # Get the namespace if present
        namespace = ''
        if root.tag.startswith('{'):
            namespace = root.tag.split('}')[0] + '}'
        
        # Find all data records (usually children of root or one level down)
        # Try to find the actual data elements
        records = root.findall('.//*')
        
        # Find records that are direct children or use common patterns
        if len(records) == 0:
            print(f"⚠ No records found in {xml_path}")
            return
        
        # Group elements by their parent to find the repeating record pattern
        parent_counts = {}
        for elem in root:
            tag = elem.tag.replace(namespace, '')
            parent_counts[tag] = parent_counts.get(tag, 0) + 1
        
        # Find the most common repeating element (likely our records)
        if parent_counts:
            record_tag = max(parent_counts, key=parent_counts.get)
            records = root.findall(f'.//{namespace}{record_tag}')
            print(f"Found {len(records)} records of type '{record_tag}'")
        
        if len(records) == 0:
            print(f"⚠ No repeating records found in {xml_path}")
            return
        
        # Get all unique field names from all records
        # We need to scan ALL records to ensure we don't miss any fields
        fieldnames = set()
        print(f"Scanning {len(records)} records for field names...")
        for i, record in enumerate(records):
            for child in record:
                fieldname = child.tag.replace(namespace, '')
                fieldnames.add(fieldname)
            
            if (i + 1) % 5000 == 0:
                print(f"\rScanned {i + 1} records...", end='')
        
        print(f"\r✓ Scanned all records")
        fieldnames = sorted(list(fieldnames))
        print(f"Found {len(fieldnames)} unique fields")
        
        # Write to CSV
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            count = 0
            for record in records:
                row = {}
                for child in record:
                    fieldname = child.tag.replace(namespace, '')
                    row[fieldname] = child.text if child.text else ''
                writer.writerow(row)
                count += 1
                
                if count % 1000 == 0:
                    print(f"\rProcessed {count} records...", end='')
            
            print(f"\r✓ Converted {count} records to CSV")
        
        print(f"✓ CSV file saved: {csv_path}")
        
    except Exception as e:
        print(f"✗ Error converting {xml_path}: {str(e)}")
        raise


def main():
    """Main execution function."""
    print("=" * 70)
    print("MaStR Data Download and Conversion Tool")
    print("=" * 70)
    print(f"Data source: Marktstammdatenregister (MaStR)")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Output directory: {OUTPUT_DIR.absolute()}")
    print("=" * 70)
    
    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    # Download the main data export ZIP file
    zip_filename = "MaStR_Gesamtdatenexport.zip"
    zip_path = download_file(DOWNLOAD_URL, zip_filename)
    
    # Extract XML files
    extracted_files = extract_xml_from_zip(zip_path)
    
    if not extracted_files:
        print("\n⚠ No datasets were extracted. Please check the ZIP file contents.")
        return
    
    # Convert each XML to CSV
    print("\n" + "=" * 70)
    print("Converting XML files to CSV")
    print("=" * 70)
    
    for dataset_name, xml_path in extracted_files.items():
        csv_path = OUTPUT_DIR / f"{dataset_name}.csv"
        xml_to_csv(xml_path, str(csv_path))
    
    print("\n" + "=" * 70)
    print("✓ All done!")
    print("=" * 70)
    print("\nGenerated files:")
    for dataset_name in extracted_files.keys():
        csv_file = OUTPUT_DIR / f"{dataset_name}.csv"
        if csv_file.exists():
            size_mb = csv_file.stat().st_size / (1024 * 1024)
            print(f"  • {csv_file.name} ({size_mb:.2f} MB)")
    
    print(f"\nAll files are saved in: {OUTPUT_DIR.absolute()}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Download cancelled by user")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        raise
