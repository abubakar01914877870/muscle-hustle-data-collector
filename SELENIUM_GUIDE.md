# Selenium Chrome Integration Guide

## Overview

The application now uses **Selenium WebDriver** to automate your Chrome browser and search Google Maps. This approach:

✅ Uses your existing Chrome profile (where you're logged into Google)  
✅ Bypasses bot detection  
✅ Gets real Google Maps results  
✅ Works like you're manually searching  

## How It Works

1. **Launches Chrome** - Opens your installed Chrome browser
2. **Uses Your Profile** - Loads your existing Chrome profile (logged-in Google account)
3. **Searches Google Maps** - Automatically searches for gyms
4. **Extracts Data** - Collects gym names, addresses, ratings
5. **Closes Browser** - Closes Chrome when done

## Usage

Simply run the application as before:

```bash
python main.py -p "1215"
```

### What You'll See:

1. Chrome browser will open automatically
2. Google Maps will load with search results
3. The application will scroll through results
4. Browser will close automatically
5. Results will be exported to CSV and PDF

## Important Notes

### First Run

On the first run, Selenium will:
- Download ChromeDriver automatically (one-time)
- This may take a minute

### Chrome Profile

The application automatically finds your Chrome profile at:
```
C:\Users\{YourUsername}\AppData\Local\Google\Chrome\User Data
```

If you're logged into Google in Chrome, the search will use your account.

### Browser Behavior

- ✅ Chrome will open in a new window
- ✅ You'll see it searching Google Maps
- ✅ Don't close the browser manually - let it finish
- ✅ The browser closes automatically when done

## Advantages

### vs Web Scraping:
- ✅ **No bot detection** - Uses real browser
- ✅ **Better results** - Google treats it like a real user
- ✅ **More reliable** - Less likely to break

### vs API:
- ✅ **No API key needed** - Free to use
- ✅ **No rate limits** - Uses your Google account
- ✅ **Full access** - See everything you'd see manually

## Troubleshooting

### "ChromeDriver not found"
- **Solution:** Run the script again - it will download automatically

### "Chrome profile not found"
- **Solution:** The app will use default profile (still works)
- **Alternative:** Make sure Chrome is installed

### Browser doesn't close
- **Solution:** Close it manually - results are already saved

### "Element not found" errors
- **Cause:** Google Maps HTML structure changed
- **Solution:** Check log files for details

## Configuration

### Disable Chrome Profile

If you want to use a fresh Chrome session (not logged in):

Edit `main.py` and change:
```python
search_engine = SeleniumGymSearch(config, use_profile=False)
```

### Headless Mode (No Browser Window)

To run without showing the browser window, edit `modules/selenium_search.py`:

Add this line in `_setup_chrome_options()`:
```python
chrome_options.add_argument("--headless")
```

## Example Run

```bash
python main.py -p "1212"
```

**Output:**
```
Searching for gyms near 1212...
Initializing Chrome WebDriver...
Chrome WebDriver initialized successfully
Opening Google Maps: https://www.google.com/maps/search/gym+near+1212+Bangladesh
Results container found, extracting gym data...
Found 15 gyms from Google Maps
Chrome WebDriver closed

Collecting detailed information for 15 gyms...
[1/15] Processing: Gold's Gym Gulshan...
...

✓ CSV exported: output/gym_data_1212_*.csv
✓ PDF exported: output/gym_data_1212_*.pdf
```

## Performance

- **First run:** ~30 seconds (downloads ChromeDriver)
- **Subsequent runs:** ~15-20 seconds
- **Per gym data collection:** ~2-3 seconds

## Privacy & Security

- ✅ **Safe** - Uses your own Chrome browser
- ✅ **Private** - No data sent to third parties
- ✅ **Local** - Everything runs on your computer
- ⚠️ **Note:** Uses your Google account if logged in

## Tips

1. **Close other Chrome windows** before running (optional but recommended)
2. **Stable internet** required for Google Maps
3. **Don't interrupt** - Let the browser finish automatically
4. **Check logs** if something goes wrong

## Next Steps

Try it with different postcodes:

```bash
# Dhaka areas
python main.py -p "1209"  # Dhanmondi
python main.py -p "1212"  # Gulshan
python main.py -p "1216"  # Mirpur

# Other cities
python main.py -p "4000"  # Chittagong
python main.py -p "3100"  # Sylhet
```

---

**Need help?** Check the log files in `output/` folder for detailed information.
