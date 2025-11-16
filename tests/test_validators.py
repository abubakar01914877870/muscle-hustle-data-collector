"""Unit tests for the validators module."""

import unittest
from modules.validators import PostcodeValidator


class TestPostcodeValidator(unittest.TestCase):
    """Test cases for PostcodeValidator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.validator = PostcodeValidator()
    
    # Test valid UK postcode formats
    def test_validate_standard_format(self):
        """Test validation with standard format postcodes."""
        valid_postcodes = [
            "SW1A 1AA",  # Standard format
            "M1 1AA",    # Short outward code
            "CR2 6XH",   # Standard format
            "DN55 1PT",  # Double digit district
            "W1A 0AX",   # Single letter area
            "EC1A 1BB",  # London postcode
        ]
        for postcode in valid_postcodes:
            with self.subTest(postcode=postcode):
                self.assertTrue(self.validator.validate(postcode))
    
    def test_validate_lowercase(self):
        """Test validation with lowercase postcodes."""
        self.assertTrue(self.validator.validate("sw1a 1aa"))
        self.assertTrue(self.validator.validate("m1 1aa"))
    
    def test_validate_no_space(self):
        """Test validation with postcodes without spaces."""
        self.assertTrue(self.validator.validate("SW1A1AA"))
        self.assertTrue(self.validator.validate("M11AA"))
    
    def test_validate_extra_spaces(self):
        """Test validation with extra spaces."""
        self.assertTrue(self.validator.validate("SW1A  1AA"))
        self.assertTrue(self.validator.validate("  M1 1AA  "))
    
    # Test invalid formats
    def test_validate_invalid_format(self):
        """Test validation with invalid postcode formats."""
        invalid_postcodes = [
            "INVALID",
            "12345",
            "A1 2B",      # Incomplete inward code
            "ABC 123",    # Wrong pattern
            "",           # Empty string
            "SW1A 1A",    # Incomplete inward code
            "1A 1AA",     # Starts with digit
        ]
        for postcode in invalid_postcodes:
            with self.subTest(postcode=postcode):
                self.assertFalse(self.validator.validate(postcode))
    
    def test_validate_none(self):
        """Test validation with None input."""
        self.assertFalse(self.validator.validate(None))
    
    def test_validate_non_string(self):
        """Test validation with non-string input."""
        self.assertFalse(self.validator.validate(12345))
        self.assertFalse(self.validator.validate(['SW1A', '1AA']))
    
    # Test normalization with various input formats
    def test_normalize_lowercase(self):
        """Test normalization converts to uppercase."""
        self.assertEqual(self.validator.normalize("sw1a 1aa"), "SW1A 1AA")
        self.assertEqual(self.validator.normalize("m1 1aa"), "M1 1AA")
    
    def test_normalize_no_space(self):
        """Test normalization adds proper spacing."""
        self.assertEqual(self.validator.normalize("SW1A1AA"), "SW1A 1AA")
        self.assertEqual(self.validator.normalize("M11AA"), "M1 1AA")
        self.assertEqual(self.validator.normalize("CR26XH"), "CR2 6XH")
    
    def test_normalize_extra_spaces(self):
        """Test normalization removes extra spaces."""
        self.assertEqual(self.validator.normalize("SW1A  1AA"), "SW1A 1AA")
        self.assertEqual(self.validator.normalize("  M1   1AA  "), "M1 1AA")
    
    def test_normalize_mixed_case(self):
        """Test normalization with mixed case input."""
        self.assertEqual(self.validator.normalize("Sw1A 1aA"), "SW1A 1AA")
        self.assertEqual(self.validator.normalize("m1 1Aa"), "M1 1AA")
    
    def test_normalize_various_formats(self):
        """Test normalization with various valid formats."""
        test_cases = [
            ("sw1a1aa", "SW1A 1AA"),
            ("m11aa", "M1 1AA"),
            ("CR26XH", "CR2 6XH"),
            ("dn551pt", "DN55 1PT"),
            ("W1A0AX", "W1A 0AX"),
            ("ec1a1bb", "EC1A 1BB"),
        ]
        for input_postcode, expected in test_cases:
            with self.subTest(input=input_postcode):
                self.assertEqual(self.validator.normalize(input_postcode), expected)
    
    # Test error handling
    def test_normalize_invalid_raises_error(self):
        """Test normalization raises ValueError for invalid postcodes."""
        invalid_postcodes = [
            "INVALID",
            "12345",
            "A1 2B",
            "ABC 123",
        ]
        for postcode in invalid_postcodes:
            with self.subTest(postcode=postcode):
                with self.assertRaises(ValueError):
                    self.validator.normalize(postcode)
    
    def test_normalize_empty_raises_error(self):
        """Test normalization raises ValueError for empty string."""
        with self.assertRaises(ValueError):
            self.validator.normalize("")
    
    def test_normalize_none_raises_error(self):
        """Test normalization raises ValueError for None."""
        with self.assertRaises(ValueError):
            self.validator.normalize(None)
    
    def test_normalize_too_short_raises_error(self):
        """Test normalization raises ValueError for too short postcodes."""
        with self.assertRaises(ValueError):
            self.validator.normalize("M1A")
    
    def test_normalize_too_long_raises_error(self):
        """Test normalization raises ValueError for too long postcodes."""
        with self.assertRaises(ValueError):
            self.validator.normalize("SW1A1AA1")


if __name__ == '__main__':
    unittest.main()
