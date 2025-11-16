# Click-Based Extraction Method

## How It Works

The application now uses a **human-like approach** to extract gym data:

### Step-by-Step Process:

1. **Search Google Maps** - Opens search results
2. **Scroll Results** - Loads all available gyms
3. **Find Gym Elements** - Identifies all gym listings
4. **Click Each Gym** - Clicks on each gym one by one
5. **Wait for Details** - Waits 2-4 seconds for side panel to load
6. **Extract Information** - Reads name, address, phone, website, rating
7. **Mouse Movement** - Simulates human mouse movements
8. **Random Delays** - Adds 1-3 second delays between gyms
9. **Repeat** - Continues for all gyms (max 20)

## What Gets Extracted

From each gym's detail panel:

- ✅ **Name** - Gym name
- ✅ **Address** - Full address
- ✅ **Phone** - Phone number (if available)
- ✅ **Website** - Website URL (if available)
- ✅ **Rating** - Star rating and review count
- ✅ **Google Maps URL** - Direct link to the gym

## Human-Like Behavior

### Mouse Movements:
- Moves to each gym element before clicking
- Adds small random offsets (-5 to +5 pixels)
- Pauses briefly (0.1-0.3 seconds)

### Timing:
- **After click:** 2-4 seconds (varies per gym)
- **Between gyms:** 1-3 seconds (random)
- **Total time:** ~3-7 seconds per gym

### Example Timeline:
```
Gym 1: Click → Wait 2s → Extract → Delay 1.5s
Gym 2: Click → Wait 3s → Extract → Delay 2.2s
Gym 3: Click → Wait 4s → Extract → Delay 1.8s
...
```

## Performance

### For 20 Gyms:
- **Minimum:** ~60 seconds (3s per gym)
- **Average:** ~100 seconds (5s per gym)
- **Maximum:** ~140 seconds (7s per gym)

### Why So Slow?
- **Realistic behavior** - Avoids bot detection
- **Reliable extraction** - Waits for data to load
- **Respectful** - Doesn't overwhelm Google's servers

## Advantages

✅ **More Data** - Gets phone, website, ratings  
✅ **Accurate** - Reads from official detail panel  
✅ **Reliable** - Waits for content to load  
✅ **Human-Like** - Simulates real user behavior  
✅ **Avoids Detection** - Random delays and mouse movements  

## Limitations

⏱️ **Slower** - Takes 1-2 minutes for 20 gyms  
🔢 **Limited** - Processes max 20 gyms per search  
🌐 **Requires Internet** - Needs stable connection  

## Tips

### For Faster Results:
- Search specific areas (e.g., "1212" for Gulshan only)
- Use more specific postcodes

### For More Gyms:
- Run multiple searches with different postcodes
- Combine results from different areas

### If It's Too Slow:
- The delays are necessary to avoid detection
- Be patient - quality over speed
- Results are worth the wait!

## Example Output

```
Searching for gyms near 1212...
Found 40 place elements
Will extract details for 20 gyms

Clicking on gym 1/20...
✓ Extracted: Gold's Gym Gulshan
  Address: House 45, Road 11, Gulshan, Dhaka 1212
  Phone: +880 1712-345678
  Rating: 4.5 stars (120 reviews)

Clicking on gym 2/20...
✓ Extracted: Fitness Zone
  Address: Plot 12, Road 27, Gulshan, Dhaka 1212
  Phone: +880 1812-234567
  Rating: 4.3 stars (89 reviews)

...

Found 20 gyms from Google Maps
```

## Troubleshooting

### "Timeout waiting for details"
- **Cause:** Slow internet or Google Maps loading slowly
- **Solution:** Increase wait time in code or try again

### "Error extracting gym details"
- **Cause:** Google Maps HTML structure changed
- **Solution:** Check logs for specific error

### "Only got X gyms instead of 20"
- **Cause:** Some listings aren't gyms or extraction failed
- **Solution:** Normal - application filters for gym-related results

## Technical Details

### CSS Selectors Used:
- Name: `h1.DUwDvf` or `div.fontHeadlineLarge`
- Address: `button[data-item-id='address']`
- Phone: `button[data-item-id*='phone']`
- Website: `a[data-item-id='authority']`
- Rating: `div.F7nice span[aria-label*='stars']`

### Timing Configuration:
```python
click_delay = 2 + (index % 3)  # 2-4 seconds
between_gyms = random.uniform(1.0, 3.0)  # 1-3 seconds
mouse_pause = random.uniform(0.1, 0.3)  # 0.1-0.3 seconds
```

---

**This method provides the most accurate and complete gym data while maintaining human-like behavior to avoid detection.**
