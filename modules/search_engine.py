"""Gym search engine module for discovering gyms in a postcode area."""

import requests
import time
import logging
import random
from typing import List
from bs4 import BeautifulSoup
from modules.models import SearchResult, Config


class GymSearchEngine:
    """Searches for gyms in a specified postcode area using web scraping."""
    
    def __init__(self, config: Config = None):
        """
        Initialize the gym search engine.
        
        Args:
            config: Configuration object with settings for requests
        """
        self.config = config or Config()
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
    
    def _get_headers(self) -> dict:
        """
        Get HTTP headers with a random user-agent.
        
        Returns:
            dict: Headers dictionary with user-agent and other fields
        """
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
    
    def _make_request(self, url: str, params: dict = None, retry_count: int = 0) -> requests.Response:
        """
        Make an HTTP request with proper headers and error handling.
        Implements retry logic with exponential backoff for network issues.
        
        Args:
            url: The URL to request
            params: Optional query parameters
            retry_count: Current retry attempt number
            
        Returns:
            requests.Response: The response object
            
        Raises:
            requests.RequestException: If the request fails after all retries
        """
        headers = self._get_headers()
        
        try:
            self.logger.debug(f"Making request to: {url} (attempt {retry_count + 1})")
            response = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=self.config.timeout
            )
            response.raise_for_status()
            
            return response
            
        except requests.Timeout as e:
            self.logger.warning(f"Request timeout: {e}")
            if retry_count < self.config.max_retries:
                # Exponential backoff: 2^retry_count seconds
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, params, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                raise
                
        except requests.ConnectionError as e:
            self.logger.warning(f"Connection error: {e}")
            if retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, params, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                raise
                
        except requests.HTTPError as e:
            self.logger.error(f"HTTP error {e.response.status_code}: {e}")
            # Don't retry on 4xx errors (client errors)
            if e.response.status_code >= 500 and retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Server error, retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, params, retry_count + 1)
            else:
                raise
                
        except requests.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            if retry_count < self.config.max_retries:
                wait_time = 2 ** retry_count
                self.logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
                return self._make_request(url, params, retry_count + 1)
            else:
                self.logger.error(f"Max retries reached for {url}")
                raise
    
    def _parse_search_results(self, html: str, source: str = 'google') -> List[SearchResult]:
        """
        Parse search results HTML to extract gym information.
        
        Args:
            html: HTML content of search results page
            source: Source of the search results (e.g., 'google')
            
        Returns:
            List[SearchResult]: List of search results with gym information
        """
        soup = BeautifulSoup(html, 'html.parser')
        results = []
        
        # Google search result parsing
        if source == 'google':
            # Find all search result containers (Google uses div with class 'g')
            result_containers = soup.find_all('div', class_='g')
            
            # Also try to find local business results (Google Maps results)
            local_results = soup.find_all('div', attrs={'data-attrid': 'kc:/location/location:address'})
            
            for container in result_containers:
                try:
                    # Extract title/name from h3 tag
                    title_elem = container.find('h3')
                    if not title_elem:
                        continue
                    
                    gym_name = title_elem.get_text(strip=True)
                    
                    # Extract URL from parent anchor tag
                    link_elem = container.find('a')
                    url = link_elem.get('href', '') if link_elem else ''
                    
                    # Extract snippet/description
                    snippet_elem = container.find('div', class_='VwiC3b')
                    if not snippet_elem:
                        snippet_elem = container.find('span', class_='aCOpRe')
                    if not snippet_elem:
                        snippet_elem = container.find('div', attrs={'data-sncf': '1'})
                    
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                    
                    # Filter for gym-related results
                    text_to_check = (gym_name + ' ' + snippet).lower()
                    gym_keywords = ['gym', 'fitness', 'health club', 'workout', 'training center', 
                                   'sports club', 'exercise', 'bodybuilding', 'crossfit']
                    
                    if any(keyword in text_to_check for keyword in gym_keywords):
                        results.append(SearchResult(
                            gym_name=gym_name,
                            url=url,
                            snippet=snippet,
                            source=source
                        ))
                        
                except Exception as e:
                    self.logger.warning(f"Error parsing search result: {e}")
                    continue
            
            # Parse local business results (Google Maps style)
            for local_result in local_results:
                try:
                    # Extract business name
                    name_elem = local_result.find_previous('h3')
                    if not name_elem:
                        continue
                    
                    gym_name = name_elem.get_text(strip=True)
                    
                    # Extract address
                    address = local_result.get_text(strip=True)
                    
                    # Extract URL
                    link_elem = local_result.find_previous('a')
                    url = link_elem.get('href', '') if link_elem else ''
                    
                    results.append(SearchResult(
                        gym_name=gym_name,
                        url=url,
                        snippet=address,
                        source='google_maps'
                    ))
                    
                except Exception as e:
                    self.logger.warning(f"Error parsing local result: {e}")
                    continue
        
        return results
    
    def _parse_maps_results(self, html: str) -> List[SearchResult]:
        """
        Parse Google Maps search results to extract gym information.
        
        Args:
            html: HTML content of Google Maps search results
            
        Returns:
            List[SearchResult]: List of gyms found on Google Maps
        """
        soup = BeautifulSoup(html, 'html.parser')
        results = []
        
        try:
            # Google Maps uses specific classes for place results
            # Look for place cards or listings
            place_containers = soup.find_all('div', class_='Nv2PK')
            
            if not place_containers:
                # Try alternative selectors
                place_containers = soup.find_all('a', attrs={'aria-label': True})
            
            for container in place_containers:
                try:
                    # Extract place name
                    aria_label = container.get('aria-label', '')
                    if not aria_label:
                        name_elem = container.find('div', class_='fontHeadlineSmall')
                        if not name_elem:
                            name_elem = container.find('h3')
                        gym_name = name_elem.get_text(strip=True) if name_elem else aria_label
                    else:
                        gym_name = aria_label
                    
                    # Extract URL
                    url = container.get('href', '')
                    if url and not url.startswith('http'):
                        url = 'https://www.google.com' + url
                    
                    # Extract address/snippet
                    address_elem = container.find('div', class_='W4Efsd')
                    if not address_elem:
                        address_elem = container.find('span', class_='ZDu9vd')
                    snippet = address_elem.get_text(strip=True) if address_elem else ''
                    
                    # Filter for gym-related results
                    text_to_check = (gym_name + ' ' + snippet).lower()
                    gym_keywords = ['gym', 'fitness', 'health club', 'workout', 'training', 
                                   'sports', 'exercise', 'bodybuilding', 'crossfit', 'yoga']
                    
                    if gym_name and any(keyword in text_to_check for keyword in gym_keywords):
                        results.append(SearchResult(
                            gym_name=gym_name,
                            url=url,
                            snippet=snippet,
                            source='google_maps'
                        ))
                        
                except Exception as e:
                    self.logger.debug(f"Error parsing maps result: {e}")
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error parsing Google Maps results: {e}")
        
        return results
    
    def search_gyms(self, postcode: str) -> List[SearchResult]:
        """
        Search for gyms in the specified postcode area using Google search.
        
        This method constructs a search query for Google Maps/Google search,
        makes HTTP requests, parses the results, and handles pagination.
        Implements comprehensive error handling for network issues.
        
        Args:
            postcode: The postcode to search for gyms in (Bangladesh 4-digit format)
            
        Returns:
            List[SearchResult]: List of gyms found in the area (empty list if none found)
        """
        self.logger.info(f"Searching for gyms near postcode: {postcode}")
        
        # Construct search query for Bangladesh gyms
        # Include "Bangladesh" and "Dhaka" to get more relevant results
        query = f"gym near {postcode} Bangladesh"
        
        all_results = []
        
        # Strategy 1: Try Google Maps search first (best for local businesses)
        try:
            self.logger.info("Searching Google Maps...")
            maps_query = f"gym near {postcode} Bangladesh"
            maps_url = "https://www.google.com/maps/search/"
            
            # Google Maps search
            maps_params = {'q': maps_query}
            maps_response = self._make_request(f"{maps_url}?q={maps_query.replace(' ', '+')}")
            
            if maps_response:
                maps_results = self._parse_maps_results(maps_response.text)
                all_results.extend(maps_results)
                self.logger.info(f"Found {len(maps_results)} gyms from Google Maps")
            
            time.sleep(self.config.request_delay)
        except Exception as e:
            self.logger.warning(f"Google Maps search failed: {e}")
        
        # Strategy 2: Use regular Google search as backup
        search_url = "https://www.google.com/search"
        
        try:
            # Make initial search request to Google
            params = {
                'q': query,
                'num': 20  # Request more results per page
            }
            response = self._make_request(search_url, params)
            
            # Parse results from Google search
            results = self._parse_search_results(response.text, source='google')
            all_results.extend(results)
            
            self.logger.info(f"Found {len(results)} gyms from Google search")
            
            # Implement rate limiting
            time.sleep(self.config.request_delay)
            
        except requests.Timeout as e:
            self.logger.error(f"Search request timed out after retries: {e}")
            self.logger.info("Returning empty results due to timeout")
            return []
        except requests.ConnectionError as e:
            self.logger.error(f"Connection error during search: {e}")
            self.logger.info("Please check your internet connection")
            return []
        except requests.HTTPError as e:
            self.logger.error(f"HTTP error during search: {e}")
            self.logger.info("The search service may be temporarily unavailable")
            return []
        except requests.RequestException as e:
            self.logger.error(f"Search request failed: {e}")
            self.logger.info("Returning empty results due to request failure")
            return []
        except Exception as e:
            self.logger.error(f"Unexpected error during search: {e}")
            self.logger.info("Returning empty results due to unexpected error")
            return []
        
        # Handle case where no gyms are found from either source
        if not all_results:
            self.logger.warning(f"No gyms found for postcode: {postcode}")
            return []
        
        # Remove duplicates based on gym name
        unique_results = []
        seen_names = set()
        
        for result in all_results:
            name_lower = result.gym_name.lower()
            if name_lower not in seen_names:
                seen_names.add(name_lower)
                unique_results.append(result)
        
        self.logger.info(f"Total unique gyms found: {len(unique_results)}")
        
        if not unique_results:
            self.logger.warning(f"No gyms found for postcode: {postcode}")
        
        return unique_results
