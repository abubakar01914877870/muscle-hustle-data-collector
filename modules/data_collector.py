"""Data collector module for scraping detailed gym information."""

import requests
import time
import logging
import re
import json
from typing import Dict, Optional, List
from bs4 import BeautifulSoup
from modules.models import GymData, SearchResult, Config


class GymDataCollector:
    """Collects comprehensive gym information from websites and listing sites."""
    
    def __init__(self, config: Config = None):
        """
        Initialize the gym data collector.
        
        Args:
            config: Configuration object with settings for requests
        """
        self.config = config or Config()
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
    
    def _get_headers(self) -> dict:
        """
        Get HTTP headers with a user-agent.
        
        Returns:
            dict: Headers dictionary with user-agent and other fields
        """
        import random
        user_agent = random.choice(self.config.user_agents)
        return {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-GB,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def _make_request(self, url: str, retry_count: int = 0) -> Optional[requests.Response]:
        """
        Make an HTTP request with proper headers and error handling.
        Implements retry logic with exponential backoff for network issues.
        
        Args:
            url: The URL to request
            retry_count: Current retry attempt number
            
        Returns:
            Optional[requests.Response]: The response object or None if failed
        """
        headers = self._get_headers()
        
        try:
            self.logger.debug(f"Making request to: {url} (attempt {retry_count + 1})")
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.config.timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            
            return response
            
        except requests.Timeout as e:
            self.logger.warning(f"Request timeout for {url}: {e}")
            if retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                return None
                
        except requests.ConnectionError as e:
            self.logger.warning(f"Connection error for {url}: {e}")
            if retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                return None
                
        except requests.HTTPError as e:
            self.logger.error(f"HTTP error {e.response.status_code} for {url}: {e}")
            # Don't retry on 4xx errors (client errors)
            if e.response.status_code >= 500 and retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Server error, retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, retry_count + 1)
            else:
                return None
                
        except requests.RequestException as e:
            self.logger.error(f"Request failed for {url}: {e}")
            if retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                return None
        except Exception as e:
            self.logger.error(f"Unexpected error for {url}: {e}")
            return None

    def collect_gym_details(self, search_result: SearchResult) -> GymData:
        """
        Orchestrates data collection for a gym from multiple sources.
        
        This method handles both gym websites and listing sites as data sources,
        combining information from both to create a comprehensive GymData object.
        
        Args:
            search_result: SearchResult object with basic gym information
            
        Returns:
            GymData: Comprehensive gym data object
        """
        self.logger.info(f"Collecting details for: {search_result.gym_name}")
        
        # Initialize gym data with basic information
        gym_data = GymData(
            name=search_result.gym_name,
            address=search_result.snippet if search_result.snippet else "Not Available",
            source_url=search_result.url
        )
        
        # Try to extract data from gym's official website
        if search_result.url and search_result.url.startswith('http'):
            try:
                website_data = self.extract_from_website(search_result.url)
                
                # Update gym data with website information
                if website_data:
                    gym_data.phone = website_data.get('phone') or gym_data.phone
                    gym_data.website = search_result.url
                    gym_data.hours = website_data.get('hours') or gym_data.hours
                    gym_data.amenities = website_data.get('amenities') or gym_data.amenities
                    gym_data.pricing = website_data.get('pricing') or gym_data.pricing
                    
                    # Update address if we found a better one
                    if website_data.get('address'):
                        gym_data.address = website_data['address']
                
                # Rate limiting
                time.sleep(self.config.request_delay)
                
            except Exception as e:
                self.logger.warning(f"Error extracting from website {search_result.url}: {e}")
        
        # Try to extract ratings and reviews from listing sites
        try:
            listing_data = self.extract_from_listings(search_result.gym_name)
            
            if listing_data:
                gym_data.rating = listing_data.get('rating') or gym_data.rating
                gym_data.review_count = listing_data.get('review_count') or gym_data.review_count
                gym_data.reviews_summary = listing_data.get('reviews_summary') or gym_data.reviews_summary
            
            # Rate limiting
            time.sleep(self.config.request_delay)
            
        except Exception as e:
            self.logger.warning(f"Error extracting from listings for {search_result.gym_name}: {e}")
        
        # Log completion status
        if gym_data.is_complete():
            self.logger.info(f"Successfully collected data for: {search_result.gym_name}")
        else:
            self.logger.warning(f"Incomplete data for: {search_result.gym_name}")
        
        return gym_data

    def extract_from_website(self, url: str) -> Optional[Dict]:
        """
        Scrapes gym's official website for detailed information.
        
        This method parses HTML for contact information (phone, email),
        operating hours, amenities list, pricing information, and looks
        for structured data (JSON-LD, microdata).
        
        Args:
            url: The gym's website URL
            
        Returns:
            Optional[Dict]: Dictionary with extracted data or None if failed
        """
        self.logger.debug(f"Extracting data from website: {url}")
        
        response = self._make_request(url)
        if not response:
            self.logger.warning(f"Failed to fetch website: {url}")
            return None
        
        try:
            # Handle encoding issues
            response.encoding = response.apparent_encoding
            soup = BeautifulSoup(response.text, 'html.parser')
        except Exception as e:
            self.logger.error(f"Error parsing HTML from {url}: {e}")
            return None
        
        extracted_data = {}
        
        # Extract structured data (JSON-LD)
        try:
            structured_data = self._extract_structured_data(soup)
            if structured_data:
                extracted_data.update(structured_data)
        except Exception as e:
            self.logger.warning(f"Error extracting structured data: {e}")
        
        # Extract phone number
        if 'phone' not in extracted_data or not extracted_data['phone']:
            try:
                phone = self._extract_phone(soup)
                if phone:
                    extracted_data['phone'] = phone
            except Exception as e:
                self.logger.warning(f"Error extracting phone: {e}")
        
        # Extract address
        if 'address' not in extracted_data or not extracted_data['address']:
            try:
                address = self._extract_address(soup)
                if address:
                    extracted_data['address'] = address
            except Exception as e:
                self.logger.warning(f"Error extracting address: {e}")
        
        # Extract operating hours
        if 'hours' not in extracted_data or not extracted_data['hours']:
            try:
                hours = self._extract_hours(soup)
                if hours:
                    extracted_data['hours'] = hours
            except Exception as e:
                self.logger.warning(f"Error extracting hours: {e}")
        
        # Extract amenities
        if 'amenities' not in extracted_data or not extracted_data['amenities']:
            try:
                amenities = self._extract_amenities(soup)
                if amenities:
                    extracted_data['amenities'] = amenities
            except Exception as e:
                self.logger.warning(f"Error extracting amenities: {e}")
        
        # Extract pricing
        if 'pricing' not in extracted_data or not extracted_data['pricing']:
            try:
                pricing = self._extract_pricing(soup)
                if pricing:
                    extracted_data['pricing'] = pricing
            except Exception as e:
                self.logger.warning(f"Error extracting pricing: {e}")
        
        self.logger.debug(f"Extracted {len(extracted_data)} fields from website")
        return extracted_data if extracted_data else None
    
    def _extract_structured_data(self, soup: BeautifulSoup) -> Optional[Dict]:
        """
        Extract structured data (JSON-LD, microdata) from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[Dict]: Extracted structured data
        """
        data = {}
        
        # Look for JSON-LD structured data
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        
        for script in json_ld_scripts:
            try:
                json_data = json.loads(script.string)
                
                # Handle both single objects and arrays
                if isinstance(json_data, list):
                    json_data = json_data[0] if json_data else {}
                
                # Extract relevant fields
                if json_data.get('@type') in ['LocalBusiness', 'HealthAndBeautyBusiness', 'SportsActivityLocation', 'ExerciseGym']:
                    if json_data.get('telephone'):
                        data['phone'] = json_data['telephone']
                    
                    if json_data.get('address'):
                        addr = json_data['address']
                        if isinstance(addr, dict):
                            address_parts = [
                                addr.get('streetAddress', ''),
                                addr.get('addressLocality', ''),
                                addr.get('postalCode', '')
                            ]
                            data['address'] = ', '.join(filter(None, address_parts))
                        elif isinstance(addr, str):
                            data['address'] = addr
                    
                    if json_data.get('openingHours'):
                        hours = json_data['openingHours']
                        if isinstance(hours, list):
                            data['hours'] = ', '.join(hours)
                        else:
                            data['hours'] = str(hours)
                    
                    if json_data.get('priceRange'):
                        data['pricing'] = json_data['priceRange']
                    
            except json.JSONDecodeError as e:
                self.logger.debug(f"Error parsing JSON-LD: {e}")
                continue
            except Exception as e:
                self.logger.debug(f"Error processing structured data: {e}")
                continue
        
        return data if data else None
    
    def _extract_phone(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract phone number from HTML using common patterns.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[str]: Phone number or None
        """
        # UK phone number patterns
        phone_patterns = [
            r'\+44\s?\d{2,4}\s?\d{3,4}\s?\d{3,4}',  # +44 format
            r'0\d{2,4}\s?\d{3,4}\s?\d{3,4}',  # 0 format
            r'\(\d{3,5}\)\s?\d{3,4}\s?\d{3,4}',  # (area) format
        ]
        
        # Look in common elements
        phone_elements = soup.find_all(['a', 'span', 'div', 'p'], 
                                       class_=re.compile(r'phone|tel|contact', re.I))
        
        for elem in phone_elements:
            text = elem.get_text(strip=True)
            for pattern in phone_patterns:
                match = re.search(pattern, text)
                if match:
                    return match.group(0)
        
        # Look in href="tel:" links
        tel_links = soup.find_all('a', href=re.compile(r'^tel:', re.I))
        if tel_links:
            tel_href = tel_links[0].get('href', '')
            phone = tel_href.replace('tel:', '').strip()
            if phone:
                return phone
        
        # Search entire page text as last resort
        page_text = soup.get_text()
        for pattern in phone_patterns:
            match = re.search(pattern, page_text)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_address(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract address from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[str]: Address or None
        """
        # Look for address in common elements
        address_elements = soup.find_all(['address', 'div', 'span', 'p'], 
                                        class_=re.compile(r'address|location', re.I))
        
        for elem in address_elements:
            text = elem.get_text(strip=True)
            # Check if it looks like an address (contains postcode pattern)
            if re.search(r'[A-Z]{1,2}\d{1,2}\s?\d[A-Z]{2}', text, re.I):
                return text
        
        return None
    
    def _extract_hours(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract operating hours from HTML using common patterns.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[str]: Operating hours or None
        """
        # Look for hours in common elements
        hours_elements = soup.find_all(['div', 'span', 'p', 'table'], 
                                       class_=re.compile(r'hours|opening|schedule', re.I))
        
        for elem in hours_elements:
            text = elem.get_text(strip=True)
            # Check if it contains time patterns
            if re.search(r'\d{1,2}:\d{2}|am|pm|monday|mon|24/7', text, re.I):
                # Clean up the text
                text = re.sub(r'\s+', ' ', text)
                if len(text) < 500:  # Reasonable length for hours
                    return text
        
        return None
    
    def _extract_amenities(self, soup: BeautifulSoup) -> Optional[List[str]]:
        """
        Extract amenities list from website content.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[List[str]]: List of amenities or None
        """
        amenities = []
        
        # Common amenity keywords
        amenity_keywords = [
            'pool', 'swimming', 'sauna', 'steam', 'spa', 'jacuzzi',
            'cardio', 'weights', 'free weights', 'machines', 'equipment',
            'classes', 'yoga', 'pilates', 'spin', 'cycling', 'zumba',
            'personal training', 'pt', 'trainer', 'coach',
            'locker', 'shower', 'changing room', 'towel',
            'parking', 'cafe', 'bar', 'wifi', 'childcare',
            'basketball', 'squash', 'tennis', 'track', 'studio'
        ]
        
        # Look for amenities in lists
        lists = soup.find_all(['ul', 'ol'], class_=re.compile(r'amenity|amenities|facility|facilities|feature', re.I))
        
        for list_elem in lists:
            items = list_elem.find_all('li')
            for item in items:
                text = item.get_text(strip=True).lower()
                if any(keyword in text for keyword in amenity_keywords):
                    amenities.append(item.get_text(strip=True))
        
        # If no lists found, search for amenity keywords in text
        if not amenities:
            page_text = soup.get_text().lower()
            for keyword in amenity_keywords:
                if keyword in page_text:
                    amenities.append(keyword.title())
        
        # Remove duplicates and limit
        amenities = list(dict.fromkeys(amenities))[:20]
        
        return amenities if amenities else None
    
    def _extract_pricing(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract pricing information from website.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Optional[str]: Pricing information or None
        """
        # Look for pricing in common elements
        price_elements = soup.find_all(['div', 'span', 'p', 'table'], 
                                       class_=re.compile(r'price|pricing|membership|fee|cost', re.I))
        
        for elem in price_elements:
            text = elem.get_text(strip=True)
            # Check if it contains price patterns
            if re.search(r'£\d+|£\s?\d+|\d+\s?per|month|annual', text, re.I):
                # Clean up the text
                text = re.sub(r'\s+', ' ', text)
                if len(text) < 300:  # Reasonable length for pricing
                    return text
        
        return None

    def extract_from_listings(self, gym_name: str) -> Optional[Dict]:
        """
        Extracts ratings, review counts, and review summaries from listing sites.
        
        This method searches for the gym on review sites and extracts
        ratings and review information. Handles different listing site structures.
        
        Args:
            gym_name: Name of the gym to search for
            
        Returns:
            Optional[Dict]: Dictionary with rating, review_count, and reviews_summary
        """
        self.logger.debug(f"Extracting listing data for: {gym_name}")
        
        listing_data = {}
        
        # Try to search for gym reviews on DuckDuckGo
        try:
            search_query = f"{gym_name} reviews rating"
            search_url = "https://html.duckduckgo.com/html/"
            params = {'q': search_query}
            
            response = self._make_request(f"{search_url}?q={search_query}")
            if not response:
                self.logger.warning(f"Failed to search for listings: {gym_name}")
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Look for rating patterns in search results
            rating = self._extract_rating_from_search(soup)
            if rating:
                listing_data['rating'] = rating
            
            # Look for review count patterns
            review_count = self._extract_review_count_from_search(soup)
            if review_count:
                listing_data['review_count'] = review_count
            
            # Extract review snippets
            reviews_summary = self._extract_review_summary_from_search(soup, gym_name)
            if reviews_summary:
                listing_data['reviews_summary'] = reviews_summary
            
        except Exception as e:
            self.logger.warning(f"Error extracting from listings for {gym_name}: {e}")
            return None
        
        return listing_data if listing_data else None
    
    def _extract_rating_from_search(self, soup: BeautifulSoup) -> Optional[float]:
        """
        Extract rating from search results.
        
        Args:
            soup: BeautifulSoup object of search results
            
        Returns:
            Optional[float]: Rating value or None
        """
        # Look for rating patterns like "4.5 stars", "4.5/5", "Rating: 4.5"
        rating_patterns = [
            r'(\d+\.?\d*)\s*(?:out of|/)\s*5',
            r'(\d+\.?\d*)\s*stars?',
            r'rating:?\s*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*★'
        ]
        
        page_text = soup.get_text()
        
        for pattern in rating_patterns:
            match = re.search(pattern, page_text, re.I)
            if match:
                try:
                    rating = float(match.group(1))
                    if 0 <= rating <= 5:
                        return rating
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def _extract_review_count_from_search(self, soup: BeautifulSoup) -> Optional[int]:
        """
        Extract review count from search results.
        
        Args:
            soup: BeautifulSoup object of search results
            
        Returns:
            Optional[int]: Number of reviews or None
        """
        # Look for review count patterns like "123 reviews", "(45 reviews)"
        review_patterns = [
            r'(\d+)\s*reviews?',
            r'\((\d+)\s*reviews?\)',
            r'based on\s*(\d+)',
            r'(\d+)\s*ratings?'
        ]
        
        page_text = soup.get_text()
        
        for pattern in review_patterns:
            match = re.search(pattern, page_text, re.I)
            if match:
                try:
                    count = int(match.group(1))
                    if count > 0:
                        return count
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def _extract_review_summary_from_search(self, soup: BeautifulSoup, gym_name: str) -> Optional[str]:
        """
        Extract review summary or snippets from search results.
        
        Args:
            soup: BeautifulSoup object of search results
            gym_name: Name of the gym
            
        Returns:
            Optional[str]: Review summary or None
        """
        # Look for result snippets that might contain review information
        result_snippets = soup.find_all(['div', 'span'], class_=re.compile(r'snippet|description|result', re.I))
        
        review_keywords = ['review', 'rating', 'customer', 'experience', 'recommend', 'excellent', 'good', 'great', 'poor', 'bad']
        
        for snippet in result_snippets:
            text = snippet.get_text(strip=True)
            # Check if snippet contains review-related content
            if any(keyword in text.lower() for keyword in review_keywords):
                # Clean and limit length
                text = re.sub(r'\s+', ' ', text)
                if len(text) > 200:
                    text = text[:200] + '...'
                return text
        
        return None
