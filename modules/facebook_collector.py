"""
Facebook page data collector for gyms.

This module collects publicly available information from Facebook pages
without requiring authentication or API keys.
"""

import requests
import logging
import re
import time
from typing import Optional, Dict
from bs4 import BeautifulSoup
from modules.models import Config


class FacebookCollector:
    """Collects public information from Facebook gym pages."""
    
    def __init__(self, config: Config = None):
        """
        Initialize the Facebook collector.
        
        Args:
            config: Configuration object with settings for requests
        """
        self.config = config or Config()
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
    
    def _get_headers(self) -> dict:
        """
        Get HTTP headers for Facebook requests.
        
        Returns:
            dict: Headers dictionary
        """
        import random
        user_agent = random.choice(self.config.user_agents)
        return {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def extract_page_info(self, facebook_url: str) -> Optional[Dict]:
        """
        Extract public information from a Facebook page.
        
        This method attempts to extract publicly visible information
        from a Facebook page without requiring login.
        
        Args:
            facebook_url: URL of the Facebook page
            
        Returns:
            Optional[Dict]: Dictionary with extracted information or None
        """
        self.logger.info(f"Extracting info from Facebook page: {facebook_url}")
        
        try:
            # Make request to Facebook page
            headers = self._get_headers()
            response = self.session.get(
                facebook_url,
                headers=headers,
                timeout=self.config.timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            extracted_data = {}
            
            # Extract page title (gym name)
            title = soup.find('title')
            if title:
                extracted_data['name'] = title.get_text(strip=True).replace(' | Facebook', '')
            
            # Extract meta description
            meta_desc = soup.find('meta', {'name': 'description'})
            if meta_desc:
                extracted_data['description'] = meta_desc.get('content', '')
            
            # Try to extract phone number from page content
            phone_pattern = r'(\+880|0)\s?1[3-9]\d{8}'
            page_text = soup.get_text()
            phone_match = re.search(phone_pattern, page_text)
            if phone_match:
                extracted_data['phone'] = phone_match.group(0)
            
            # Try to extract address
            # Look for Bangladesh address patterns
            address_keywords = ['Dhaka', 'Chittagong', 'Sylhet', 'Road', 'House', 'Block']
            for keyword in address_keywords:
                if keyword in page_text:
                    # Extract surrounding text as potential address
                    idx = page_text.find(keyword)
                    if idx != -1:
                        # Get 100 characters around the keyword
                        start = max(0, idx - 50)
                        end = min(len(page_text), idx + 150)
                        potential_address = page_text[start:end].strip()
                        # Clean up
                        potential_address = ' '.join(potential_address.split())
                        if len(potential_address) > 20 and len(potential_address) < 200:
                            extracted_data['address'] = potential_address
                            break
            
            # Extract website link if available
            website_link = soup.find('a', href=re.compile(r'^https?://(?!.*facebook).*'))
            if website_link:
                extracted_data['website'] = website_link.get('href', '')
            
            self.logger.info(f"Extracted {len(extracted_data)} fields from Facebook page")
            return extracted_data if extracted_data else None
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch Facebook page: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error extracting Facebook page info: {e}")
            return None
    
    def search_facebook_pages(self, query: str, postcode: str) -> list:
        """
        Search for Facebook pages (returns instructions for manual search).
        
        Note: Automated Facebook search is not recommended due to Terms of Service.
        This method provides guidance for manual searching.
        
        Args:
            query: Search query (e.g., "gym")
            postcode: Bangladesh postcode
            
        Returns:
            list: Empty list with instructions logged
        """
        self.logger.info("="*60)
        self.logger.info("FACEBOOK SEARCH INSTRUCTIONS")
        self.logger.info("="*60)
        self.logger.info("")
        self.logger.info("To find gyms on Facebook:")
        self.logger.info(f"1. Go to: https://www.facebook.com/search/pages/?q=gym%20{postcode}%20bangladesh")
        self.logger.info("2. Browse the results and copy Facebook page URLs")
        self.logger.info("3. Add them to 'gym_facebook_pages.csv' file")
        self.logger.info("4. Run: python import_facebook_gyms.py")
        self.logger.info("")
        self.logger.info("="*60)
        
        return []
