# Troubleshooting Guide

## Common Issues and Solutions

### Issue: "DevToolsActivePort file doesn't exist"

**Symptoms:**
- Chrome opens but doesn't navigate to Google Maps
- Error in log file about DevToolsActivePort

**Cause:**
- Trying to use your main Chrome profile while Chrome is already running
- Selenium cannot access a Chrome profile that's in use

**Solution:** ✅ FIXED
- Application now uses a separate Selenium profile at `~/.selenium/chrome_profile`
- This allows Chrome to run even if your main Chrome is open

**Manual Fix (if needed):**
1. Close all Chrome windows
2. Run the application again

---

### Issue: Chrome doesn't open at all

**Possible Causes:**
1. ChromeDriver not downloaded
2. Chrome not installed
3. Firewall blocking

**Solutions:**
1. **ChromeDriver:** Run the script again - it downloads automatically
2. **Chrome Installation:** Install Google Chrome from https://www.google.com/chrome/
3. **Firewall:** Allow Python and Chrome through your firewall

---

### Issue: No gyms found

**Possible Causes:**
1. No gyms in that postcode area
2. Google Maps structure changed
3. Internet connection issues

**Solutions:**
1. **Try different postcode:** Use a major city postcode (1212, 1209, 4000)
2. **Check internet:** Ensure stable connection
3. **Check logs:** Look in `output/` folder for detailed error messages

---

### Issue: Browser closes too quickly

**Cause:**
- Error occurred during search

**Solution:**
1. Check log file in `output/` folder
2. Look for error messages
3. Try running again

---

### Issue: Slow performance

**Causes:**
- First run downloads ChromeDriver (~5MB)
- Many gyms found (each takes 2-3 seconds)
- Slow internet connection

**Solutions:**
- **First run:** Wait for ChromeDriver download (one-time)
- **Many gyms:** Normal - be patient
- **Internet:** Check connection speed

---

### Issue: Chrome profile errors

**Error:** "Profile in use" or similar

**Solution:**
- Application now uses separate profile automatically
- No action needed

---

### Issue: Element not found errors

**Cause:**
- Google Maps HTML structure changed

**Solution:**
1. Check if Google Maps loads manually in browser
2. Report the issue (Google may have changed their HTML)
3. Use manual CSV import as workaround

---

### Issue: Permission denied

**Cause:**
- Cannot write to output directory

**Solution:**
1. Check folder permissions
2. Run as administrator (if needed)
3. Change output directory in config

---

### Issue: Module not found

**Error:** `ModuleNotFoundError: No module named 'selenium'`

**Solution:**
```bash
pip install -r requirements.txt
```

---

### Issue: ChromeDriver version mismatch

**Error:** "ChromeDriver version X doesn't match Chrome version Y"

**Solution:**
- Application uses `webdriver-manager` which auto-updates
- If issue persists, update Chrome browser

---

## Debug Mode

To see more detailed information:

1. **Check log files:**
   ```
   output/gym_collector_*.log
   ```

2. **Increase logging level:**
   Edit `main.py` and change:
   ```python
   logging.basicConfig(level=logging.DEBUG)
   ```

3. **Keep browser open:**
   Comment out the `_close_driver()` call in `modules/selenium_search.py`

---

## Getting Help

If you encounter an issue not listed here:

1. **Check log files** in `output/` folder
2. **Note the error message** exactly as it appears
3. **Check what postcode** you used
4. **Note your Chrome version** (chrome://version/)

---

## Known Limitations

1. **Requires Chrome** - Must have Google Chrome installed
2. **Internet Required** - Needs stable connection
3. **Google Maps Changes** - May break if Google updates their site
4. **Rate Limiting** - Too many searches may trigger Google limits

---

## Quick Fixes

### Reset Everything

If nothing works, try:

```bash
# 1. Close all Chrome windows
# 2. Delete Selenium profile
rmdir /s /q %USERPROFILE%\.selenium

# 3. Delete ChromeDriver cache
rmdir /s /q %USERPROFILE%\.wdm

# 4. Reinstall dependencies
pip uninstall selenium webdriver-manager
pip install selenium webdriver-manager

# 5. Run again
python main.py -p "1212"
```

---

## Still Having Issues?

Check these files for more information:
- `SELENIUM_GUIDE.md` - Selenium usage guide
- `README.md` - Main documentation
- `IMPLEMENTATION_SUMMARY.md` - Technical details
