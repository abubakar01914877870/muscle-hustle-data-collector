"""Input validation module for the Gym Information Collector application."""

import re
from typing import Tuple


class PostcodeValidator:
    """Validates and normalizes Bangladesh postcodes."""
    
    # Bangladesh postcode regex pattern
    # Format: 4 digits (e.g., 1215, 1000, 9000)
    POSTCODE_PATTERN = re.compile(r'^[0-9]{4}$')
    
    def validate(self, postcode: str) -> bool:
        """
        Validates Bangladesh postcode format.
        
        Args:
            postcode: The postcode string to validate
            
        Returns:
            bool: True if postcode is valid, False otherwise
        """
        if not postcode or not isinstance(postcode, str):
            return False
        
        # Remove extra whitespace
        cleaned = postcode.strip()
        
        # Check against pattern (4 digits)
        return bool(self.POSTCODE_PATTERN.match(cleaned))
    
    def normalize(self, postcode: str) -> str:
        """
        Normalizes postcode to standard format.
        
        Standard format: 4 digits
        Example: " 1215 " -> "1215"
        
        Args:
            postcode: The postcode string to normalize
            
        Returns:
            str: Normalized postcode (4 digits)
            
        Raises:
            ValueError: If postcode format is invalid
        """
        if not postcode or not isinstance(postcode, str):
            raise ValueError("Postcode must be a non-empty string")
        
        # Remove all whitespace
        cleaned = postcode.strip()
        
        # Validate the format
        if not self.validate(cleaned):
            raise ValueError(f"Invalid Bangladesh postcode format: {postcode}. Must be 4 digits (e.g., 1215)")
        
        return cleaned
