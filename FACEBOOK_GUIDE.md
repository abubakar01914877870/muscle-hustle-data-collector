# Facebook Gym Collection Guide

## Why Facebook for Bangladesh Gyms?

Many gyms in Bangladesh primarily use **Facebook Pages** as their main online presence, making Facebook an excellent source for gym information.

## ⚠️ Important Note

**Automated Facebook scraping is against Facebook's Terms of Service.** Instead, we use a **hybrid approach**:
- ✅ You manually search Facebook (legal and easy)
- ✅ You copy the page URLs
- ✅ The tool extracts public information (legal)

## How to Use

### Step 1: Search Facebook Manually

1. Go to Facebook and search for gyms:
   ```
   https://www.facebook.com/search/pages/?q=gym%20dhaka%20bangladesh
   ```

2. Or search by area:
   - Dhaka Gulshan: `gym gulshan dhaka`
   - Dhaka Dhanmondi: `gym dhanmondi dhaka`
   - Chittagong: `gym chittagong bangladesh`

3. Browse the results and find gym pages

### Step 2: Copy Facebook Page URLs

For each gym you find, copy its Facebook page URL. Examples:
```
https://www.facebook.com/GoldsGymBangladesh
https://www.facebook.com/FitnessZoneDhaka
https://www.facebook.com/BodylineGym
```

### Step 3: Add to CSV File

Open `gym_facebook_pages.csv` and add the gyms:

```csv
gym_name,facebook_url,postcode,area
"Gold's Gym Bangladesh","https://www.facebook.com/GoldsGymBangladesh","1209","Dhanmondi, Dhaka"
"Fitness Zone","https://www.facebook.com/FitnessZoneDhaka","1212","Gulshan, Dhaka"
"Bodyline Gym","https://www.facebook.com/BodylineGym","1215","Tejgaon, Dhaka"
```

**CSV Format:**
- `gym_name`: Name of the gym
- `facebook_url`: Full Facebook page URL
- `postcode`: Bangladesh postcode (4 digits)
- `area`: Area/location description

### Step 4: Run the Import Script

```bash
python import_facebook_gyms.py
```

The script will:
1. ✓ Read gyms from the CSV file
2. ✓ Visit each Facebook page
3. ✓ Extract public information (name, phone, address, website)
4. ✓ Display collected data in console
5. ✓ Export to CSV and PDF files

## What Information is Collected?

From each Facebook page, the tool attempts to extract:

- ✅ **Gym Name** - From page title
- ✅ **Phone Number** - Bangladesh phone numbers (+880 or 01...)
- ✅ **Address** - Location information
- ✅ **Website** - External website links
- ✅ **Description** - Page description/about section

## Example Workflow

### 1. Search Facebook

Go to: https://www.facebook.com/search/pages/?q=gym%20gulshan%20dhaka

Find gyms like:
- Gold's Gym Bangladesh
- Fitness Zone Gulshan
- Bodyline Fitness Center

### 2. Create CSV

```csv
gym_name,facebook_url,postcode,area
"Gold's Gym Bangladesh","https://www.facebook.com/GoldsGymBangladesh","1212","Gulshan"
"Fitness Zone","https://www.facebook.com/FitnessZoneDhaka","1212","Gulshan"
"Bodyline Fitness","https://www.facebook.com/BodylineFitness","1212","Gulshan"
```

### 3. Run Import

```bash
python import_facebook_gyms.py
```

### 4. Check Results

Look in `output/` folder for:
- `gym_data_1212_*.csv` - Spreadsheet with all gyms
- `gym_data_1212_*.pdf` - Professional report

## Tips for Finding Gyms on Facebook

### Search Queries

**By City:**
```
gym dhaka bangladesh
gym chittagong bangladesh
gym sylhet bangladesh
```

**By Area:**
```
gym gulshan dhaka
gym dhanmondi dhaka
gym banani dhaka
gym uttara dhaka
```

**By Type:**
```
fitness center dhaka
health club dhaka
ladies gym dhaka
crossfit dhaka
```

### Popular Gym Chains in Bangladesh

Look for these well-known chains:
- Gold's Gym Bangladesh
- Fitness Zone
- Bodyline Fitness
- Fitness First Bangladesh
- Anytime Fitness Bangladesh
- Muscle Factory
- Iron Gym
- Flex Gym

## Advantages of This Approach

✅ **Legal** - No violation of Facebook's Terms of Service
✅ **Accurate** - You verify each gym manually
✅ **Complete** - You can add gyms you know about
✅ **Flexible** - Easy to update the list
✅ **Fast** - No need to wait for automated searches

## Limitations

⚠️ **Manual Work** - You need to search and copy URLs manually
⚠️ **Public Info Only** - Can only extract publicly visible information
⚠️ **No Reviews** - Cannot extract Facebook reviews without API
⚠️ **Rate Limits** - Too many requests may trigger Facebook's rate limiting

## Alternative: Facebook Graph API

For a more automated solution, you can use Facebook's official API:

### Requirements:
1. Facebook Developer account
2. Create an app
3. Get API access token
4. Use Graph API to search pages

### Benefits:
- ✅ Official and legal
- ✅ Access to more data
- ✅ Can get reviews and ratings
- ✅ More reliable

### Drawbacks:
- ❌ Requires approval process
- ❌ Limited free tier
- ❌ More complex setup

**Would you like help setting up Facebook Graph API?**

## Troubleshooting

### "No gyms found in CSV file"
- Make sure `gym_facebook_pages.csv` exists
- Check the file has the correct columns
- Ensure at least one gym is listed

### "Failed to extract data"
- Facebook page might be private
- Page might have been deleted
- Network connection issues
- Try again with a delay

### "Limited data collected"
- Some pages have minimal public information
- Try visiting the page manually to verify
- Consider adding information manually to CSV

## Sample CSV Template

Download or create `gym_facebook_pages.csv`:

```csv
gym_name,facebook_url,postcode,area
"Example Gym 1","https://www.facebook.com/examplegym1","1215","Dhaka"
"Example Gym 2","https://www.facebook.com/examplegym2","1212","Gulshan"
"Example Gym 3","https://www.facebook.com/examplegym3","4000","Chittagong"
```

## Next Steps

1. **Search Facebook** for gyms in your area
2. **Copy URLs** to `gym_facebook_pages.csv`
3. **Run** `python import_facebook_gyms.py`
4. **Check** the `output/` folder for results

---

**Need help?** Check the log files in `output/` folder for detailed information about what was collected.
