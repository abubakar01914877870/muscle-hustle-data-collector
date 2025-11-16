# Quick Start: Facebook Gym Import

## 🚀 Fastest Way to Collect Bangladesh Gym Data

### Step 1: Search Facebook (2 minutes)

Go to Facebook and search:
```
https://www.facebook.com/search/pages/?q=gym%20dhaka%20bangladesh
```

Find 5-10 gym pages and copy their URLs.

### Step 2: Create CSV File (1 minute)

Open `gym_facebook_pages.csv` and add:

```csv
gym_name,facebook_url,postcode,area
"Gold's Gym Bangladesh","https://www.facebook.com/GoldsGymBangladesh","1209","Dhanmondi"
"Fitness Zone","https://www.facebook.com/FitnessZoneDhaka","1212","Gulshan"
"Bodyline Gym","https://www.facebook.com/BodylineGym","1215","Tejgaon"
```

### Step 3: Run Import (30 seconds)

```bash
python import_facebook_gyms.py
```

### Step 4: Get Results

Check `output/` folder for:
- CSV file (open in Excel)
- PDF file (professional report)

## That's It! 🎉

Total time: **~5 minutes** to collect data for 10 gyms.

---

## Example Facebook URLs

Here are some real gym pages you can try:

```csv
gym_name,facebook_url,postcode,area
"Gold's Gym Bangladesh","https://www.facebook.com/GoldsGymBangladesh","1209","Dhanmondi, Dhaka"
"Fitness Zone","https://www.facebook.com/FitnessZoneDhaka","1212","Gulshan, Dhaka"
"Anytime Fitness Bangladesh","https://www.facebook.com/AnytimeFitnessBD","1212","Gulshan, Dhaka"
```

## Need More Gyms?

Search Facebook for:
- `gym gulshan dhaka`
- `gym dhanmondi dhaka`
- `gym banani dhaka`
- `gym uttara dhaka`
- `gym chittagong`

Copy the page URLs and add them to your CSV!
