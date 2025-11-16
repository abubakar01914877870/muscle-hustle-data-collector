"""Data models for the Gym Information Collector application."""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass
class GymData:
    """Represents comprehensive information about a gym."""
    
    name: str
    address: str
    phone: Optional[str] = None
    website: Optional[str] = None
    hours: Optional[str] = None
    amenities: Optional[List[str]] = None
    pricing: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    reviews_summary: Optional[str] = None
    source_url: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Converts the GymData object to a dictionary for export functionality.
        
        Returns:
            Dict[str, Any]: Dictionary representation of gym data
        """
        return {
            'name': self.name,
            'address': self.address,
            'phone': self.phone if self.phone else 'Not Available',
            'website': self.website if self.website else 'Not Available',
            'hours': self.hours if self.hours else 'Not Available',
            'amenities': '; '.join(self.amenities) if self.amenities else 'Not Available',
            'pricing': self.pricing if self.pricing else 'Not Available',
            'rating': self.rating if self.rating is not None else 'Not Available',
            'review_count': self.review_count if self.review_count is not None else 'Not Available',
            'reviews_summary': self.reviews_summary if self.reviews_summary else 'Not Available',
            'source_url': self.source_url if self.source_url else 'Not Available'
        }
    
    def is_complete(self) -> bool:
        """
        Validates that essential fields are populated.
        
        Essential fields are: name and address
        
        Returns:
            bool: True if essential fields are present and non-empty, False otherwise
        """
        return bool(self.name and self.name.strip() and 
                   self.address and self.address.strip())


@dataclass
class SearchResult:
    """Represents a gym search result from initial discovery."""
    
    gym_name: str
    url: str
    snippet: str
    source: str


@dataclass
class Config:
    """Application configuration settings."""
    
    request_delay: float = 2.0  # seconds between requests
    max_retries: int = 3
    timeout: int = 10  # request timeout in seconds
    output_directory: str = "./output"
    log_level: str = "INFO"
    user_agents: List[str] = field(default_factory=lambda: [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    ])
