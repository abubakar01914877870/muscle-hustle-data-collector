# Search Strategy - Google Maps Integration

## Overview

The application now uses **Google Maps** and **Google Search** to find gyms in Bangladesh, providing much better results for local businesses.

## Search Strategy

The application uses a two-pronged approach:

### 1. Google Maps Search (Primary)
- **URL:** `https://www.google.com/maps/search/`
- **Query:** `gym near {postcode} Bangladesh`
- **Best for:** Finding local businesses with addresses, phone numbers, and ratings
- **Example:** Searching "gym near 1215 Bangladesh" on Google Maps

### 2. Google Web Search (Backup)
- **URL:** `https://www.google.com/search`
- **Query:** `gym near {postcode} Bangladesh`
- **Best for:** Finding gym websites and additional information
- **Filters:** Only includes results with gym-related keywords

## How It Works

```
User enters postcode (e.g., "1215")
         ↓
Step 1: Search Google Maps
  → Query: "gym near 1215 Bangladesh"
  → Extract: Name, Address, URL, Ratings
         ↓
Step 2: Search Google Web
  → Query: "gym near 1215 Bangladesh"
  → Extract: Name, Website, Description
         ↓
Step 3: Combine & Remove Duplicates
  → Merge results from both sources
  → Remove duplicate gyms
         ↓
Step 4: Collect Detailed Data
  → Visit each gym's website
  → Extract: Phone, Hours, Amenities, Pricing
         ↓
Step 5: Export Results
  → Save to CSV and PDF
```

## Search Keywords

The application filters results for gym-related keywords:
- gym
- fitness
- health club
- workout
- training center
- sports club
- exercise
- bodybuilding
- crossfit
- yoga

## Example Queries

### For Dhaka (Postcode 1215):
```
Google Maps: "gym near 1215 Bangladesh"
Google Search: "gym near 1215 Bangladesh"
```

### For Chittagong (Postcode 4000):
```
Google Maps: "gym near 4000 Bangladesh"
Google Search: "gym near 4000 Bangladesh"
```

## Why Google Maps?

1. **Better Local Results:** Google Maps specializes in local businesses
2. **More Accurate:** Shows gyms with verified addresses
3. **Rich Information:** Includes ratings, reviews, and contact details
4. **Bangladesh Coverage:** Better coverage of Bangladesh businesses than other search engines

## Rate Limiting

The application includes delays between requests to respect Google's policies:
- **2 seconds** between Google Maps and Google Search
- **2 seconds** between each gym data collection
- **Retry logic** with exponential backoff for failed requests

## Error Handling

If Google Maps search fails:
- ✓ Falls back to Google Web Search
- ✓ Logs the error for troubleshooting
- ✓ Continues with available results

If both searches fail:
- ✓ Returns empty list gracefully
- ✓ Shows user-friendly error message
- ✓ Logs detailed error information

## Testing

To test the search functionality:

```bash
# Test with Dhaka postcode
python main.py -p "1215"

# Test with Chittagong postcode
python main.py -p "4000"

# Test with Sylhet postcode
python main.py -p "3100"
```

## Limitations

1. **Web Scraping:** Results depend on Google's HTML structure (may change)
2. **Rate Limits:** Too many requests may trigger Google's rate limiting
3. **Captcha:** Google may show captcha for automated requests
4. **Coverage:** Results depend on what's indexed in Google Maps

## Future Improvements

Potential enhancements:
- Use Google Places API (requires API key)
- Add support for other map services (OpenStreetMap, etc.)
- Implement caching to reduce repeated searches
- Add geographic coordinates for better mapping
