# Google Login Guide

## Why Log In?

Logging into your Google account provides:
- ✅ Better search results
- ✅ Access to your saved places
- ✅ Personalized recommendations
- ✅ No "Are you a robot?" captchas

## Two Ways to Log In

### Method 1: Automatic (Recommended)

Just run the application normally:

```bash
python main.py -p "1212"
```

**First time only:**
1. Chrome will open to Google.com
2. You'll see a prompt to log in
3. Log into your Google account
4. Press Enter when done
5. Your login is saved!

**Future runs:**
- No login needed
- Uses your saved login automatically

### Method 2: Manual Setup

Run the login helper script:

```bash
python login_google.py
```

This will:
1. Open Chrome
2. Let you log into Google
3. Save your login
4. Close Chrome

Then run the main application:

```bash
python main.py -p "1212"
```

## What Gets Saved?

Your login is saved in:
```
C:\Users\{YourUsername}\.selenium\chrome_profile\
```

This is a **separate Chrome profile** just for this application.

## Is It Safe?

✅ **Yes!** Here's why:
- Uses standard Chrome browser
- Saves login locally on your computer
- No passwords stored by the application
- Same security as regular Chrome
- Separate from your main Chrome profile

## Logging Out

To log out and start fresh:

### Windows:
```bash
rmdir /s /q %USERPROFILE%\.selenium
```

### Then run the application again to log in fresh.

## Troubleshooting

### "Not logged in" message appears every time

**Solution:**
1. Make sure you complete the login fully
2. Wait for your profile picture to appear on Google
3. Then press Enter

### Login doesn't save

**Solution:**
1. Check folder permissions
2. Run: `python login_google.py` manually
3. Complete the login process

### Want to use different Google account

**Solution:**
1. Delete the Selenium profile:
   ```bash
   rmdir /s /q %USERPROFILE%\.selenium
   ```
2. Run the application again
3. Log in with different account

## Privacy Notes

- ✅ Login stored locally only
- ✅ No data sent to third parties
- ✅ Separate from your main Chrome
- ✅ You control the login

## Skip Login (Optional)

If you don't want to log in:
- Just press Enter when prompted
- Application will work without login
- May get fewer/different results

## Example: First Run

```bash
$ python main.py -p "1212"

============================================================
FIRST TIME SETUP - GOOGLE LOGIN
============================================================
Chrome has opened Google.com
Please:
1. Log into your Google account in the Chrome window
2. Complete any 2-factor authentication if needed
3. Once logged in, come back here and press Enter
============================================================

Press Enter after you've logged into Google... [Enter]

✓ Login saved! Future searches will use this logged-in profile.

Searching for gyms near 1212...
Found 15 gyms from Google Maps
...
```

## Example: Subsequent Runs

```bash
$ python main.py -p "1209"

Searching for gyms near 1209...
Using existing logged-in Google profile
Found 12 gyms from Google Maps
...
```

No login prompt - it just works!

## Tips

1. **Complete 2FA:** If you use 2-factor authentication, complete it during login
2. **Stay Logged In:** Check "Stay signed in" when logging into Google
3. **One Time:** You only need to log in once
4. **Multiple Accounts:** Delete `.selenium` folder to switch accounts

## Need Help?

If login isn't working:
1. Try the manual method: `python login_google.py`
2. Check internet connection
3. Make sure Chrome is up to date
4. Check `TROUBLESHOOTING.md` for more help
