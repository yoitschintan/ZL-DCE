# MaStR Wind Energy Data Download Script

This script downloads wind energy datasets from the German Marktstammdatenregister (MaStR) and converts them to CSV format.

## Datasets

The script downloads and converts two specific datasets:

1. **EinheitenWind** (5.5.1) - Wind energy units
2. **AnlagenEegWind** (5.5.16) - EEG wind installations

## Requirements

```bash
pip install requests
```

## Usage

Simply run the script:

```bash
python3 download_mastr_data.py
```

The script will:
1. Download the complete MaStR data export (~2.8 GB ZIP file)
2. Extract the two wind energy XML files
3. Convert them to CSV format

## Output

All output files are saved in the `mastr_data/` directory:
- `EinheitenWind.csv` - Wind units data
- `AnlagenEegWind.csv` - EEG wind installations data

## Data Source

- **Source**: Bundesnetzagentur - Marktstammdatenregister
- **License**: Datenlizenz Deutschland – Namensnennung – Version 2.0
- **URL**: https://www.marktstammdatenregister.de/MaStR/Datendownload

## Notes

- The download may take several minutes due to the large file size
- Progress is shown during download and conversion
- The script handles XML namespaces automatically
