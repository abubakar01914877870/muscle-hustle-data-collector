# Quick Start Guide - Bangladesh Gym Finder

## Installation

Since you already have a virtual environment activated, just install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Command

```bash
python main.py -p "1215"
```

Replace `1215` with any Bangladesh postcode (4 digits).

## Popular Dhaka Areas

Try these postcodes for gyms in popular Dhaka areas:

```bash
# Dhanmondi (popular residential area)
python main.py -p "1209"

# Gulshan (upscale area with many gyms)
python main.py -p "1212"

# Mirpur (large residential area)
python main.py -p "1216"

# Uttara (modern area)
python main.py -p "1230"

# Banani (commercial area)
python main.py -p "1213"

# Tejgaon (your example)
python main.py -p "1215"
```

## Other Major Cities

```bash
# Chittagong
python main.py -p "4000"

# Sylhet
python main.py -p "3100"

# Rajshahi
python main.py -p "6000"

# Khulna
python main.py -p "9000"
```

## What Happens?

1. ✓ Validates your postcode (must be 4 digits)
2. 🔍 Searches for gyms in that area
3. 📊 Collects details (name, address, phone, hours, pricing, ratings)
4. 💾 Saves results to `output/` folder:
   - CSV file (open in Excel)
   - PDF file (professional report)
   - Log file (for troubleshooting)

## Output Files

Check the `output/` folder for:
- `gym_data_1215_20231117_143022.csv` - Spreadsheet format
- `gym_data_1215_20231117_143022.pdf` - Report format
- `gym_collector_20231117_143022.log` - Execution log

## Example

```bash
python main.py -p "1212"
```

Output:
```
Searching for gyms near 1212...
✓ Found 5 gyms

Collecting detailed information for 5 gyms...
[1/5] Processing: Fitness Zone Gulshan...
[2/5] Processing: Gold's Gym Gulshan...
...

✓ CSV exported: output/gym_data_1212_20231117_143022.csv
✓ PDF exported: output/gym_data_1212_20231117_143022.pdf

Summary:
Total gyms found: 5
Successfully collected: 5
```

## Troubleshooting

**"Invalid postcode format"**
- Use exactly 4 digits (e.g., 1215, not 12 or 12345)

**"No gyms found"**
- Try a different postcode
- Some areas may have limited gym coverage
- Try major city postcodes first

**"Module not found"**
- Run: `pip install -r requirements.txt`

## Need More Help?

- See `README.md` for detailed documentation
- See `BANGLADESH_POSTCODES.md` for postcode reference
- Check log files in `output/` folder for errors
