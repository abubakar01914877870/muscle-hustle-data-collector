# Gym Information Collector

A command-line application that searches for gyms in a specific Bangladesh postcode area and collects comprehensive information about each gym. The application scrapes data from publicly available online sources and exports the results to both CSV and PDF formats.

## Features

- 🔍 Search for gyms by Bangladesh postcode (4 digits)
- 📘 Import gyms from Facebook pages (recommended for Bangladesh)
- 📊 Collect comprehensive gym information including:
  - Name and address
  - Contact details (phone, website)
  - Operating hours
  - Amenities and facilities
  - Pricing information
  - Customer ratings and reviews
- 💻 Real-time console display with progress tracking
- 📄 Export to CSV format for spreadsheet analysis
- 📑 Export to PDF format for professional reports
- 🔄 Graceful error handling and retry logic
- 📝 Detailed logging for troubleshooting

## Requirements

- Python 3.8 or higher
- Internet connection
- Valid Bangladesh postcode (4 digits)

## Installation

1. **Clone or download this repository**

```bash
git clone <repository-url>
cd gym-info-collector
```

2. **Create a virtual environment (recommended)**

```bash
python -m venv venv
```

3. **Activate the virtual environment**

On Windows:
```bash
venv\Scripts\activate
```

On macOS/Linux:
```bash
source venv/bin/activate
```

4. **Install dependencies**

```bash
pip install -r requirements.txt
```

## Usage

### Method 1: Facebook Import (Recommended for Bangladesh)

Many gyms in Bangladesh use Facebook as their primary online presence. This method gives the best results:

1. **Search Facebook** for gyms manually
2. **Copy Facebook page URLs** to `gym_facebook_pages.csv`
3. **Run the import script:**

```bash
python import_facebook_gyms.py
```

See `FACEBOOK_GUIDE.md` for detailed instructions.

### Method 2: Postcode Search

Run the script with a Bangladesh postcode (4 digits):

```bash
python main.py --postcode "1215"
```

Or using the short form:

```bash
python main.py -p "1215"
```

### Usage Examples

**Search for gyms in Dhaka (Mirpur):**
```bash
python main.py --postcode "1216"
```

**Search for gyms in Dhaka (Dhanmondi):**
```bash
python main.py --postcode "1209"
```

**Search for gyms in Dhaka (Gulshan):**
```bash
python main.py --postcode "1212"
```

**Search for gyms in Chittagong:**
```bash
python main.py --postcode "4000"
```

**Search for gyms in Sylhet:**
```bash
python main.py --postcode "3100"
```

### Output

The application will:
1. Validate your postcode
2. Search for gyms in the area
3. Display progress as it collects detailed information
4. Show collected data in the console
5. Export results to the `output/` directory:
   - `gym_data_{postcode}_{timestamp}.csv` - CSV file for spreadsheet applications
   - `gym_data_{postcode}_{timestamp}.pdf` - PDF file for reports
   - `gym_collector_{timestamp}.log` - Log file with detailed execution information

### Example Output

```
Searching for gyms near 1215...
✓ Found 5 gyms

Collecting detailed information for 5 gyms...

[1/5] Processing: Fitness Zone Dhaka...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%

╔══════════════════════════════════════════════════════════╗
║ Fitness Zone Dhaka                                       ║
╠══════════════════════════════════════════════════════════╣
║ Address: House 45, Road 12, Dhanmondi, Dhaka 1215      ║
║ Phone: +880 1712-345678                                  ║
║ Website: https://www.fitnesszone.com.bd                 ║
║ Hours: Sat-Thu: 6am-10pm, Fri: 8am-8pm                  ║
║ Rating: 4.5 ⭐ (89 reviews)                             ║
╚══════════════════════════════════════════════════════════╝

...

Exporting data to CSV...
✓ CSV exported: output/gym_data_1215_20231117_143022.csv

Exporting data to PDF...
✓ PDF exported: output/gym_data_1215_20231117_143022.pdf

╔══════════════════════════════════════════════════════════╗
║                        SUMMARY                           ║
╠══════════════════════════════════════════════════════════╣
║ Total gyms found: 5                                      ║
║ Successfully collected: 5                                ║
║ Failed: 0                                                ║
╚══════════════════════════════════════════════════════════╝
```

## Dependencies

The application uses the following Python packages:

- **requests** (>=2.31.0) - HTTP requests for web scraping
- **beautifulsoup4** (>=4.12.0) - HTML parsing
- **pandas** (>=2.0.0) - Data manipulation and CSV export
- **reportlab** (>=4.0.0) - PDF generation
- **rich** (>=13.0.0) - Formatted console output
- **python-dotenv** (>=1.0.0) - Configuration management

All dependencies are listed in `requirements.txt` and will be installed automatically with `pip install -r requirements.txt`.

## Project Structure

```
gym-info-collector/
├── main.py                      # Main entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── modules/                     # Application modules
│   ├── __init__.py
│   ├── models.py               # Data models
│   ├── validators.py           # Input validation
│   ├── search_engine.py        # Gym search functionality
│   ├── data_collector.py       # Data scraping
│   ├── display.py              # Console output
│   └── export_manager.py       # CSV and PDF export
├── tests/                       # Unit tests
│   ├── __init__.py
│   └── test_validators.py
├── output/                      # Generated output files
│   ├── *.csv                   # CSV exports
│   ├── *.pdf                   # PDF exports
│   └── *.log                   # Log files
└── examples/                    # Sample output files
    ├── sample_output.csv
    └── sample_output.pdf
```

## Troubleshooting

### Issue: "Invalid postcode format" error

**Problem:** The postcode you entered is not recognized as a valid Bangladesh postcode.

**Solution:** 
- Ensure you're using a valid Bangladesh postcode format (4 digits, e.g., "1215", "4000")
- Check for typos in the postcode
- Bangladesh postcodes are exactly 4 digits
- Common postcodes: Dhaka (1200-1230), Chittagong (4000-4100), Sylhet (3100-3200)

### Issue: "No gyms found" message

**Problem:** The search didn't find any gyms in the specified postcode area.

**Solution:**
- Verify the postcode is correct
- Try a nearby postcode or a larger urban area
- Some rural areas may have limited gym coverage
- Check your internet connection

### Issue: Network or connection errors

**Problem:** The application fails with connection timeout or network errors.

**Solution:**
- Check your internet connection
- Some websites may be temporarily unavailable - the application will retry automatically
- If problems persist, check the log file in the `output/` directory for details
- Try running the script again after a few minutes

### Issue: Incomplete data for some gyms

**Problem:** Some gyms show "Not Available" for certain fields.

**Solution:**
- This is normal - not all gyms publish all information online
- The application collects what's publicly available
- Check the gym's official website directly for missing information
- The CSV and PDF exports will still include all available data

### Issue: Export fails with permission error

**Problem:** Cannot write to the output directory.

**Solution:**
- Ensure you have write permissions in the current directory
- Check if the `output/` directory exists and is writable
- Close any open CSV or PDF files from previous runs
- Try running the script from a different directory

### Issue: "Module not found" error

**Problem:** Python cannot find required modules.

**Solution:**
- Ensure you've installed all dependencies: `pip install -r requirements.txt`
- Verify you're using the correct Python environment (activate virtual environment)
- Check Python version: `python --version` (requires 3.8+)
- Try reinstalling dependencies: `pip install --upgrade -r requirements.txt`

### Issue: Slow performance

**Problem:** The application takes a long time to collect data.

**Solution:**
- This is expected behavior - the application includes delays between requests to respect website rate limits
- Processing time depends on the number of gyms found (typically 2-3 seconds per gym)
- For 10 gyms, expect 20-30 seconds of processing time
- Do not interrupt the process - let it complete

### Issue: PDF formatting issues

**Problem:** PDF output doesn't display correctly.

**Solution:**
- Ensure you have the latest version of reportlab: `pip install --upgrade reportlab`
- Try opening the PDF with a different PDF reader
- Check the log file for any PDF generation errors
- The CSV export should still work as an alternative

## Logging

The application creates detailed log files in the `output/` directory with the naming pattern:
```
gym_collector_YYYYMMDD_HHMMSS.log
```

Log files contain:
- Timestamp for each operation
- Success and error messages
- Detailed stack traces for debugging
- Network request information

Check the log file if you encounter issues or need to troubleshoot problems.

## Limitations

- **Bangladesh Postcodes Only:** Currently supports Bangladesh 4-digit postcode format only
- **Public Data Only:** Collects only publicly available information
- **No API Keys:** Uses web scraping instead of official APIs
- **Rate Limiting:** Includes delays between requests to respect website policies
- **Data Accuracy:** Information accuracy depends on source websites
- **No Real-time Updates:** Data is collected at the time of execution

## Legal and Ethical Considerations

- This application only collects publicly available information
- Respects website rate limits with built-in delays
- Does not require API keys or authentication
- Users should comply with website terms of service
- For commercial use, consider using official APIs where available

## Future Enhancements

Potential improvements for future versions:
- Support for other countries and postcode formats
- GUI interface
- Database storage for historical data
- Gym comparison features
- Map visualization
- Email report delivery
- Scheduled automated runs
- Integration with official gym APIs

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for educational and personal use.

## Support

For issues, questions, or suggestions:
1. Check the troubleshooting section above
2. Review the log files in the `output/` directory
3. Open an issue on the project repository

---

**Note:** This application is designed for one-time execution. Each run performs a complete search, collection, and export cycle. For repeated searches, simply run the script again with a different postcode.
