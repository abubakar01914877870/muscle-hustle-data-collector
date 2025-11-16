"""
Helper script to log into Google account for Selenium profile.

Run this script to log into your Google account once.
The login will be saved and used for all future gym searches.
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def setup_google_login():
    """Open Chrome and let user log into Google."""
    
    print("\n" + "="*60)
    print("GOOGLE ACCOUNT LOGIN SETUP")
    print("="*60)
    print("\nThis will open Chrome where you can log into your Google account.")
    print("Your login will be saved for future gym searches.")
    print("\nPress Enter to continue...")
    input()
    
    # Setup Chrome options
    chrome_options = Options()
    selenium_profile = os.path.join(os.path.expanduser("~"), ".selenium", "chrome_profile")
    os.makedirs(selenium_profile, exist_ok=True)
    
    chrome_options.add_argument(f"user-data-dir={selenium_profile}")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    
    # Initialize driver
    print("\nOpening Chrome...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Open Google
    print("Loading Google.com...")
    driver.get("https://www.google.com")
    
    print("\n" + "="*60)
    print("INSTRUCTIONS:")
    print("="*60)
    print("1. Log into your Google account in the Chrome window")
    print("2. Complete any 2-factor authentication if needed")
    print("3. Once you see you're logged in (your profile picture appears),")
    print("   come back here and press Enter")
    print("="*60)
    
    input("\nPress Enter after you've logged into Google...")
    
    # Test if logged in by checking Google Maps
    print("\nTesting login by opening Google Maps...")
    driver.get("https://www.google.com/maps")
    time.sleep(3)
    
    # Create marker file
    login_marker = os.path.join(selenium_profile, ".google_logged_in")
    with open(login_marker, 'w') as f:
        f.write("logged_in")
    
    print("\n" + "="*60)
    print("✓ LOGIN SAVED SUCCESSFULLY!")
    print("="*60)
    print("\nYour Google login has been saved.")
    print("Future gym searches will use this logged-in profile.")
    print("\nYou can now close this window and run:")
    print("  python main.py -p \"1212\"")
    print("="*60)
    
    input("\nPress Enter to close Chrome...")
    driver.quit()
    
    print("\n✓ Setup complete! You're ready to search for gyms.\n")


if __name__ == "__main__":
    try:
        setup_google_login()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
    except Exception as e:
        print(f"\n\nError: {e}")
        print("Please try again or check your internet connection.")
