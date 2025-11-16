"""
Selenium-based search engine for Google Maps using Chrome profile.

This module uses Selenium WebDriver to automate Chrome browser
and search Google Maps using the user's existing Chrome profile.
"""

import logging
import time
import os
from typing import List, Optional
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

from modules.models import SearchResult, Config


class SeleniumGymSearch:
    """Search for gyms using Selenium and Chrome with user profile."""
    
    def __init__(self, config: Config = None, use_profile: bool = True):
        """
        Initialize Selenium search engine.
        
        Args:
            config: Configuration object
            use_profile: Whether to use existing Chrome profile
        """
        self.config = config or Config()
        self.logger = logging.getLogger(__name__)
        self.driver = None
        self.use_profile = use_profile
    
    def _get_chrome_profile_path(self) -> Optional[str]:
        """
        Get the Chrome user data directory path.
        
        Returns:
            Optional[str]: Path to Chrome user data directory
        """
        # Windows Chrome profile path
        username = os.getenv('USERNAME')
        if username:
            profile_path = f"C:\\Users\\{username}\\AppData\\Local\\Google\\Chrome\\User Data"
            if os.path.exists(profile_path):
                self.logger.info(f"Found Chrome profile at: {profile_path}")
                return profile_path
        
        # Try alternative path
        alt_path = os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data")
        if os.path.exists(alt_path):
            self.logger.info(f"Found Chrome profile at: {alt_path}")
            return alt_path
        
        self.logger.warning("Chrome profile not found, will use default profile")
        return None
    
    def _setup_chrome_options(self) -> Options:
        """
        Configure Chrome options for Selenium.
        
        Returns:
            Options: Configured Chrome options
        """
        chrome_options = Options()
        
        # Use a separate Chrome profile for Selenium to avoid conflicts
        # This prevents the "DevToolsActivePort" error when Chrome is already running
        if self.use_profile:
            # Create a dedicated Selenium profile directory
            selenium_profile = os.path.join(os.path.expanduser("~"), ".selenium", "chrome_profile")
            os.makedirs(selenium_profile, exist_ok=True)
            chrome_options.add_argument(f"user-data-dir={selenium_profile}")
            self.logger.info(f"Using Selenium Chrome profile at: {selenium_profile}")
        
        # Additional options for better performance and to avoid detection
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Disable notifications and other popups
        prefs = {
            "profile.default_content_setting_values.notifications": 2,
            "profile.default_content_setting_values.geolocation": 2,
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        return chrome_options
    
    def _init_driver(self):
        """Initialize Chrome WebDriver."""
        try:
            self.logger.info("Initializing Chrome WebDriver...")
            chrome_options = self._setup_chrome_options()
            
            # Use webdriver-manager to automatically download/update ChromeDriver
            service = Service(ChromeDriverManager().install())
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            
            self.logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            raise
    
    def _close_driver(self):
        """Close Chrome WebDriver."""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("Chrome WebDriver closed")
            except Exception as e:
                self.logger.warning(f"Error closing driver: {e}")
    
    def _check_and_prompt_login(self):
        """
        Check if user is logged into Google and prompt if needed.
        """
        try:
            # Check if login marker file exists
            selenium_profile = os.path.join(os.path.expanduser("~"), ".selenium", "chrome_profile")
            login_marker = os.path.join(selenium_profile, ".google_logged_in")
            
            if not os.path.exists(login_marker):
                # First time - prompt user to log in
                self.logger.info("="*60)
                self.logger.info("FIRST TIME SETUP")
                self.logger.info("="*60)
                self.logger.info("Chrome will open Google.com")
                self.logger.info("Please log into your Google account")
                self.logger.info("After logging in, press Enter to continue...")
                self.logger.info("="*60)
                
                # Open Google.com for login
                self.driver.get("https://www.google.com")
                
                # Wait for user to log in
                print("\n" + "="*60)
                print("FIRST TIME SETUP - GOOGLE LOGIN")
                print("="*60)
                print("Chrome has opened Google.com")
                print("Please:")
                print("1. Log into your Google account in the Chrome window")
                print("2. Complete any 2-factor authentication if needed")
                print("3. Once logged in, come back here and press Enter")
                print("="*60)
                input("\nPress Enter after you've logged into Google...")
                
                # Create marker file
                with open(login_marker, 'w') as f:
                    f.write("logged_in")
                
                self.logger.info("Login completed! This profile will be used for future searches.")
                print("\n✓ Login saved! Future searches will use this logged-in profile.\n")
                time.sleep(2)
            else:
                self.logger.info("Using existing logged-in Google profile")
                
        except Exception as e:
            self.logger.warning(f"Error checking login status: {e}")
    
    def search_google_maps(self, postcode: str) -> List[SearchResult]:
        """
        Search for gyms on Google Maps using Selenium.
        
        Args:
            postcode: Bangladesh postcode (4 digits)
            
        Returns:
            List[SearchResult]: List of gyms found
        """
        self.logger.info(f"Searching Google Maps for gyms near postcode: {postcode}")
        
        results = []
        
        try:
            # Initialize driver
            self._init_driver()
            
            # Check if this is first run (not logged in)
            self._check_and_prompt_login()
            
            # Construct Google Maps search URL
            query = f"gym near {postcode} Bangladesh"
            maps_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
            
            self.logger.info(f"Opening Google Maps: {maps_url}")
            self.driver.get(maps_url)
            
            # Wait for results to load
            time.sleep(5)  # Give time for map and results to load
            
            # Try to find the results panel
            try:
                # Wait for results container
                wait = WebDriverWait(self.driver, 15)
                results_container = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div[role='feed']"))
                )
                
                self.logger.info("Results container found, extracting gym data...")
                
                # Scroll through results to load more
                self._scroll_results_panel()
                
                # Extract gym information by clicking on each one
                results = self._extract_gym_results_with_clicks()
                
                self.logger.info(f"Found {len(results)} gyms from Google Maps")
                
            except TimeoutException:
                self.logger.warning("Timeout waiting for results - no gyms found or page structure changed")
            except Exception as e:
                self.logger.error(f"Error extracting results: {e}")
            
        except Exception as e:
            self.logger.error(f"Error during Google Maps search: {e}")
        
        finally:
            # Always close the driver
            self._close_driver()
        
        return results
    
    def _scroll_results_panel(self):
        """Scroll the results panel to load more gyms."""
        try:
            # Find the scrollable results panel
            results_panel = self.driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
            
            # Scroll multiple times to load more results
            last_height = self.driver.execute_script("return arguments[0].scrollHeight", results_panel)
            
            for _ in range(3):  # Scroll 3 times
                # Scroll to bottom
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
                time.sleep(2)  # Wait for new results to load
                
                # Check if we've reached the bottom
                new_height = self.driver.execute_script("return arguments[0].scrollHeight", results_panel)
                if new_height == last_height:
                    break
                last_height = new_height
            
            self.logger.info("Scrolled through results panel")
            
        except Exception as e:
            self.logger.warning(f"Error scrolling results: {e}")
    
    def _extract_gym_results_with_clicks(self) -> List[SearchResult]:
        """
        Extract gym information by clicking on each result and reading details.
        
        Returns:
            List[SearchResult]: List of extracted gyms with detailed information
        """
        results = []
        
        try:
            # Wait a bit for all elements to load
            time.sleep(2)
            
            # Find all place result elements - try multiple selectors
            place_elements = []
            selectors_to_try = [
                "div[role='article']",
                "a[href*='/maps/place/']",
                "div.Nv2PK",
                "a.hfpxzc"
            ]
            
            for selector in selectors_to_try:
                place_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if place_elements:
                    self.logger.info(f"Found {len(place_elements)} elements with selector: {selector}")
                    break
            
            if not place_elements:
                self.logger.error("No place elements found with any selector")
                return []
            
            # Process all found gyms (no limit)
            max_gyms = len(place_elements)
            self.logger.info(f"Will extract details for {max_gyms} gyms")
            
            for idx in range(max_gyms):
                try:
                    self.logger.info(f"Processing gym {idx + 1}/{max_gyms}...")
                    
                    # Re-find elements each time (DOM may have changed)
                    current_elements = []
                    for selector in selectors_to_try:
                        current_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if current_elements:
                            break
                    
                    if idx >= len(current_elements):
                        self.logger.warning(f"Only {len(current_elements)} elements found, stopping at {idx}")
                        break
                    
                    element = current_elements[idx]
                    
                    element = place_elements[idx]
                    
                    # Scroll element into view
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(0.5)
                    
                    # Simulate human-like mouse movement
                    self._simulate_mouse_movement(element)
                    
                    # Click on the gym to open details
                    self.logger.info(f"Clicking on gym {idx + 1}/{max_gyms}...")
                    try:
                        element.click()
                    except:
                        # If regular click fails, try JavaScript click
                        self.logger.info("Regular click failed, trying JavaScript click...")
                        self.driver.execute_script("arguments[0].click();", element)
                    
                    # Wait for details panel to load
                    import random
                    wait_time = 2 + (idx % 3)
                    self.logger.info(f"Waiting {wait_time}s for details to load...")
                    time.sleep(wait_time)
                    
                    # Extract detailed information from the side panel
                    gym_data = self._extract_gym_details_from_panel(idx + 1)
                    
                    if gym_data:
                        results.append(gym_data)
                        self.logger.info(f"✓ Extracted: {gym_data.gym_name}")
                        print(f"✓ {idx + 1}/{max_gyms}: {gym_data.gym_name}")
                    else:
                        self.logger.warning(f"✗ Failed to extract data for gym {idx + 1}")
                        print(f"✗ {idx + 1}/{max_gyms}: Failed to extract")
                    
                    # Random delay between gyms (1-3 seconds)
                    delay = random.uniform(1.0, 3.0)
                    self.logger.info(f"Waiting {delay:.1f}s before next gym...")
                    time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"Error extracting gym {idx + 1}: {e}", exc_info=True)
                    print(f"✗ {idx + 1}/{max_gyms}: Error - {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"Error finding place elements: {e}")
        
        return results
    
    def _extract_phone_from_text(self, text: str) -> Optional[str]:
        """
        Extract phone number from text using regex patterns.
        
        Args:
            text: Text that may contain a phone number
            
        Returns:
            Optional[str]: Extracted phone number or None
        """
        import re
        
        # Bangladesh phone number patterns
        patterns = [
            r'\+880\s?1[3-9]\d{2}\s?\d{3}\s?\d{3}',  # +880 1XXX XXX XXX
            r'880\s?1[3-9]\d{2}\s?\d{3}\s?\d{3}',    # 880 1XXX XXX XXX
            r'01[3-9]\d{2}\s?\d{3}\s?\d{3}',         # 01XXX XXX XXX
            r'01[3-9]\d{2}-\d{3}-\d{3}',             # 01XXX-XXX-XXX
            r'01[3-9]\d{8}',                         # 01XXXXXXXXX
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        return None
    
    def _simulate_mouse_movement(self, element):
        """
        Simulate human-like mouse movement to an element.
        
        Args:
            element: Selenium WebElement to move to
        """
        try:
            from selenium.webdriver.common.action_chains import ActionChains
            import random
            
            actions = ActionChains(self.driver)
            
            # Move to element with slight offset for more natural movement
            offset_x = random.randint(-5, 5)
            offset_y = random.randint(-5, 5)
            
            actions.move_to_element_with_offset(element, offset_x, offset_y)
            actions.pause(random.uniform(0.1, 0.3))
            actions.perform()
            
        except Exception as e:
            self.logger.debug(f"Mouse movement simulation failed: {e}")
    
    def _extract_gym_details_from_panel(self, index: int) -> Optional[SearchResult]:
        """
        Extract detailed gym information from the Google Maps details panel.
        
        Args:
            index: Index of the gym
            
        Returns:
            Optional[SearchResult]: Extracted gym data or None
        """
        try:
            self.logger.info(f"Extracting details from panel for gym {index}...")
            
            # Wait a bit for panel to fully load
            time.sleep(1)
            
            # Extract gym name - try multiple selectors
            gym_name = None
            name_selectors = [
                "h1.DUwDvf",
                "h1",
                "div.fontHeadlineLarge",
                "div.fontHeadlineSmall"
            ]
            
            for selector in name_selectors:
                try:
                    name_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    gym_name = name_elem.text.strip()
                    if gym_name:
                        self.logger.info(f"Found name with selector '{selector}': {gym_name}")
                        break
                except:
                    continue
            
            if not gym_name:
                self.logger.warning(f"Could not find gym name for gym {index}")
                gym_name = f"Gym {index}"
            
            # Extract address
            address = ""
            try:
                address_elem = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id='address']")
                address = address_elem.get_attribute('aria-label').replace('Address: ', '')
            except:
                try:
                    address_elem = self.driver.find_element(By.CSS_SELECTOR, "div[data-tooltip='Copy address']")
                    address = address_elem.text.strip()
                except:
                    pass
            
            # Extract phone number from dedicated field
            phone = ""
            try:
                phone_elem = self.driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='phone']")
                phone = phone_elem.get_attribute('aria-label').replace('Phone: ', '')
            except:
                pass
            
            # If no phone found in dedicated field, try to extract from address
            if not phone and address:
                phone = self._extract_phone_from_text(address)
                if phone:
                    self.logger.info(f"Extracted phone from address: {phone}")
                    # Remove phone from address to avoid duplication
                    address = address.replace(phone, '').strip()
            
            # Extract website
            website = ""
            try:
                website_elem = self.driver.find_element(By.CSS_SELECTOR, "a[data-item-id='authority']")
                website = website_elem.get_attribute('href')
            except:
                pass
            
            # Extract rating and reviews
            rating_text = ""
            try:
                rating_elem = self.driver.find_element(By.CSS_SELECTOR, "div.F7nice span[aria-label*='stars']")
                rating_text = rating_elem.get_attribute('aria-label')
            except:
                try:
                    rating_elem = self.driver.find_element(By.CSS_SELECTOR, "span.ceNzKf")
                    rating_text = rating_elem.get_attribute('aria-label')
                except:
                    pass
            
            # Build snippet with all available info
            snippet_parts = []
            if address:
                snippet_parts.append(address)
            if phone:
                snippet_parts.append(f"Phone: {phone}")
            if rating_text:
                snippet_parts.append(rating_text)
            
            snippet = " | ".join(snippet_parts)
            
            # Get the current URL (gym's Google Maps URL)
            url = self.driver.current_url
            
            # Filter for gym-related results
            text_to_check = (gym_name + ' ' + snippet).lower()
            gym_keywords = ['gym', 'fitness', 'health club', 'workout', 'training', 
                           'sports', 'exercise', 'bodybuilding', 'crossfit', 'yoga']
            
            if any(keyword in text_to_check for keyword in gym_keywords):
                return SearchResult(
                    gym_name=gym_name,
                    url=url,
                    snippet=snippet,
                    source='google_maps_selenium_detailed'
                )
            
        except Exception as e:
            self.logger.debug(f"Error extracting gym details from panel: {e}")
        
        return None
    
    def _extract_gym_results(self) -> List[SearchResult]:
        """
        Extract gym information from Google Maps results (basic method - not used).
        
        Returns:
            List[SearchResult]: List of extracted gyms
        """
        results = []
        
        try:
            # Find all place result elements
            place_elements = self.driver.find_elements(By.CSS_SELECTOR, "div[role='article']")
            
            if not place_elements:
                # Try alternative selector
                place_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/maps/place/']")
            
            self.logger.info(f"Found {len(place_elements)} place elements")
            
            for idx, element in enumerate(place_elements[:20], 1):  # Limit to first 20
                try:
                    gym_data = self._extract_single_gym(element, idx)
                    if gym_data:
                        results.append(gym_data)
                except Exception as e:
                    self.logger.debug(f"Error extracting gym {idx}: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"Error finding place elements: {e}")
        
        return results
    
    def _extract_single_gym(self, element, index: int) -> Optional[SearchResult]:
        """
        Extract information from a single gym element.
        
        Args:
            element: Selenium WebElement
            index: Index of the gym
            
        Returns:
            Optional[SearchResult]: Extracted gym data or None
        """
        try:
            # Extract gym name
            name_elem = element.find_element(By.CSS_SELECTOR, "div.fontHeadlineSmall")
            gym_name = name_elem.text.strip() if name_elem else f"Gym {index}"
            
            # Extract URL
            try:
                link_elem = element.find_element(By.CSS_SELECTOR, "a[href*='/maps/place/']")
                url = link_elem.get_attribute('href')
            except:
                url = ""
            
            # Extract address/snippet
            try:
                address_elem = element.find_element(By.CSS_SELECTOR, "div.fontBodyMedium")
                snippet = address_elem.text.strip()
            except:
                snippet = ""
            
            # Extract rating if available
            try:
                rating_elem = element.find_element(By.CSS_SELECTOR, "span[role='img']")
                rating_text = rating_elem.get_attribute('aria-label')
                snippet = f"{rating_text}. {snippet}" if rating_text else snippet
            except:
                pass
            
            # Filter for gym-related results
            text_to_check = (gym_name + ' ' + snippet).lower()
            gym_keywords = ['gym', 'fitness', 'health club', 'workout', 'training', 
                           'sports', 'exercise', 'bodybuilding', 'crossfit', 'yoga']
            
            if any(keyword in text_to_check for keyword in gym_keywords):
                self.logger.debug(f"Extracted: {gym_name}")
                return SearchResult(
                    gym_name=gym_name,
                    url=url,
                    snippet=snippet,
                    source='google_maps_selenium'
                )
            
        except Exception as e:
            self.logger.debug(f"Error extracting gym data: {e}")
        
        return None
    
    def search_gyms(self, postcode: str) -> List[SearchResult]:
        """
        Main search method - searches Google Maps for gyms.
        
        Args:
            postcode: Bangladesh postcode (4 digits)
            
        Returns:
            List[SearchResult]: List of gyms found
        """
        return self.search_google_maps(postcode)
