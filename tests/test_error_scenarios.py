"""
Error scenario tests for the Gym Information Collector.

This test module validates error handling including:
- Invalid postcode formats
- Network disconnection scenarios
- Inaccessible gym websites
- Graceful error handling and logging

Requirements: 1.3, 8.1, 8.2, 8.4
"""

import sys
import os
import logging
from pathlib import Path
from unittest.mock import Mock, patch
import requests

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.validators import PostcodeValidator
from modules.search_engine import GymSearchEngine
from modules.data_collector import GymDataCollector
from modules.models import Config, SearchResult


# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ErrorScenarioTestRunner:
    """Test runner for validating error handling scenarios."""
    
    def __init__(self):
        """Initialize test components."""
        self.config = Config()
        self.validator = PostcodeValidator()
        self.search_engine = GymSearchEngine(self.config)
        self.collector = GymDataCollector(self.config)
        self.results = []
    
    def test_invalid_postcode_formats(self):
        """
        Test validation with various invalid postcode formats.
        
        Requirements: 1.3
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Invalid Postcode Formats")
        logger.info("="*60)
        
        invalid_postcodes = [
            ("", "Empty string"),
            ("   ", "Whitespace only"),
            ("INVALID", "No numbers"),
            ("12345", "Numbers only"),
            ("SW1A", "Incomplete postcode"),
            ("SW1A 1AAA", "Too many characters in inward code"),
            ("ZZ99 9ZZ", "Invalid area code"),
            ("SW1A-1AA", "Invalid separator"),
            ("SW1A  1AA", "Double space"),
            ("sw1a1aa", "No space (lowercase)"),
        ]
        
        passed = 0
        failed = 0
        
        for postcode, description in invalid_postcodes:
            logger.info(f"\nTesting: {description}")
            logger.info(f"Input: '{postcode}'")
            
            try:
                is_valid = self.validator.validate(postcode)
                
                if not is_valid:
                    logger.info(f"✓ Correctly rejected as invalid")
                    passed += 1
                else:
                    logger.error(f"✗ Incorrectly accepted as valid")
                    failed += 1
                    
                # Try normalization (should fail for invalid postcodes)
                try:
                    normalized = self.validator.normalize(postcode)
                    logger.warning(f"  Normalization succeeded: {normalized}")
                except ValueError as e:
                    logger.info(f"  Normalization correctly raised ValueError: {e}")
                    
            except Exception as e:
                logger.error(f"✗ Unexpected exception: {e}")
                failed += 1
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Invalid Postcode Test Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'invalid_postcode_formats',
            'passed': passed,
            'failed': failed,
            'total': len(invalid_postcodes)
        })
    
    def test_valid_postcode_edge_cases(self):
        """
        Test validation with valid but edge-case postcode formats.
        
        Requirements: 1.3
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Valid Postcode Edge Cases")
        logger.info("="*60)
        
        valid_postcodes = [
            ("SW1A1AA", "No space"),
            ("sw1a 1aa", "Lowercase"),
            ("  SW1A 1AA  ", "Extra whitespace"),
            ("SW1A  1AA", "Double space in middle"),
            ("M1 1AA", "Short area code"),
            ("EC1A 1BB", "Standard format"),
        ]
        
        passed = 0
        failed = 0
        
        for postcode, description in valid_postcodes:
            logger.info(f"\nTesting: {description}")
            logger.info(f"Input: '{postcode}'")
            
            try:
                is_valid = self.validator.validate(postcode)
                
                if is_valid:
                    logger.info(f"✓ Correctly accepted as valid")
                    
                    # Try normalization
                    try:
                        normalized = self.validator.normalize(postcode)
                        logger.info(f"  Normalized to: '{normalized}'")
                        passed += 1
                    except ValueError as e:
                        logger.error(f"✗ Normalization failed: {e}")
                        failed += 1
                else:
                    logger.error(f"✗ Incorrectly rejected as invalid")
                    failed += 1
                    
            except Exception as e:
                logger.error(f"✗ Unexpected exception: {e}")
                failed += 1
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Valid Postcode Edge Cases Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'valid_postcode_edge_cases',
            'passed': passed,
            'failed': failed,
            'total': len(valid_postcodes)
        })
    
    def test_network_error_handling(self):
        """
        Test handling of network errors during search and data collection.
        
        Requirements: 8.1, 8.2
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Network Error Handling")
        logger.info("="*60)
        
        test_cases = []
        
        # Test 1: Connection timeout
        logger.info("\nTest 1: Simulating connection timeout...")
        with patch.object(self.search_engine.session, 'get') as mock_get:
            mock_get.side_effect = requests.Timeout("Connection timed out")
            
            try:
                results = self.search_engine.search_gyms("SW1A 1AA")
                if results == []:
                    logger.info("✓ Timeout handled gracefully, returned empty list")
                    test_cases.append(('timeout', True))
                else:
                    logger.error("✗ Unexpected result from timeout")
                    test_cases.append(('timeout', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('timeout', False))
        
        # Test 2: Connection error
        logger.info("\nTest 2: Simulating connection error...")
        with patch.object(self.search_engine.session, 'get') as mock_get:
            mock_get.side_effect = requests.ConnectionError("Network unreachable")
            
            try:
                results = self.search_engine.search_gyms("SW1A 1AA")
                if results == []:
                    logger.info("✓ Connection error handled gracefully, returned empty list")
                    test_cases.append(('connection_error', True))
                else:
                    logger.error("✗ Unexpected result from connection error")
                    test_cases.append(('connection_error', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('connection_error', False))
        
        # Test 3: HTTP error (404)
        logger.info("\nTest 3: Simulating HTTP 404 error...")
        with patch.object(self.search_engine.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 404
            mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found", response=mock_response)
            mock_get.return_value = mock_response
            
            try:
                results = self.search_engine.search_gyms("SW1A 1AA")
                if results == []:
                    logger.info("✓ HTTP 404 handled gracefully, returned empty list")
                    test_cases.append(('http_404', True))
                else:
                    logger.error("✗ Unexpected result from HTTP 404")
                    test_cases.append(('http_404', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('http_404', False))
        
        # Test 4: HTTP error (503 Service Unavailable)
        logger.info("\nTest 4: Simulating HTTP 503 error...")
        with patch.object(self.search_engine.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 503
            mock_response.raise_for_status.side_effect = requests.HTTPError("503 Service Unavailable", response=mock_response)
            mock_get.return_value = mock_response
            
            try:
                results = self.search_engine.search_gyms("SW1A 1AA")
                if results == []:
                    logger.info("✓ HTTP 503 handled gracefully, returned empty list")
                    test_cases.append(('http_503', True))
                else:
                    logger.error("✗ Unexpected result from HTTP 503")
                    test_cases.append(('http_503', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('http_503', False))
        
        passed = sum(1 for _, result in test_cases if result)
        failed = sum(1 for _, result in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Network Error Handling Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'network_error_handling',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def test_inaccessible_website_handling(self):
        """
        Test handling of inaccessible gym websites during data collection.
        
        Requirements: 8.1, 8.2
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Inaccessible Website Handling")
        logger.info("="*60)
        
        test_cases = []
        
        # Create a mock search result
        search_result = SearchResult(
            gym_name="Test Gym",
            url="http://example.com/gym",
            snippet="Test gym address",
            source="test"
        )
        
        # Test 1: Website returns None (failed request)
        logger.info("\nTest 1: Website request fails...")
        with patch.object(self.collector, '_make_request') as mock_request:
            mock_request.return_value = None
            
            try:
                gym_data = self.collector.collect_gym_details(search_result)
                if gym_data and gym_data.name == "Test Gym":
                    logger.info("✓ Failed website handled gracefully, partial data returned")
                    test_cases.append(('failed_request', True))
                else:
                    logger.error("✗ Unexpected result from failed request")
                    test_cases.append(('failed_request', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('failed_request', False))
        
        # Test 2: Website returns malformed HTML
        logger.info("\nTest 2: Website returns malformed HTML...")
        with patch.object(self.collector, '_make_request') as mock_request:
            mock_response = Mock()
            mock_response.text = "<html><body><div>Incomplete HTML"
            mock_response.apparent_encoding = 'utf-8'
            mock_request.return_value = mock_response
            
            try:
                gym_data = self.collector.collect_gym_details(search_result)
                if gym_data and gym_data.name == "Test Gym":
                    logger.info("✓ Malformed HTML handled gracefully, partial data returned")
                    test_cases.append(('malformed_html', True))
                else:
                    logger.error("✗ Unexpected result from malformed HTML")
                    test_cases.append(('malformed_html', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('malformed_html', False))
        
        # Test 3: Website with encoding issues
        logger.info("\nTest 3: Website with encoding issues...")
        with patch.object(self.collector, '_make_request') as mock_request:
            mock_response = Mock()
            mock_response.text = "<html><body>Test content with special chars: £€¥</body></html>"
            mock_response.apparent_encoding = 'utf-8'
            mock_request.return_value = mock_response
            
            try:
                gym_data = self.collector.collect_gym_details(search_result)
                if gym_data and gym_data.name == "Test Gym":
                    logger.info("✓ Encoding issues handled gracefully, partial data returned")
                    test_cases.append(('encoding_issues', True))
                else:
                    logger.error("✗ Unexpected result from encoding issues")
                    test_cases.append(('encoding_issues', False))
            except Exception as e:
                logger.error(f"✗ Unhandled exception: {e}")
                test_cases.append(('encoding_issues', False))
        
        passed = sum(1 for _, result in test_cases if result)
        failed = sum(1 for _, result in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Inaccessible Website Handling Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'inaccessible_website_handling',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def test_logging_functionality(self):
        """
        Test that errors are properly logged.
        
        Requirements: 8.4
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Logging Functionality")
        logger.info("="*60)
        
        test_cases = []
        
        # Test 1: Check that log directory exists
        logger.info("\nTest 1: Checking output directory for logs...")
        output_dir = Path("output")
        if output_dir.exists():
            logger.info(f"✓ Output directory exists: {output_dir}")
            test_cases.append(('output_dir_exists', True))
        else:
            logger.error(f"✗ Output directory does not exist: {output_dir}")
            test_cases.append(('output_dir_exists', False))
        
        # Test 2: Check for log files
        logger.info("\nTest 2: Checking for log files...")
        if output_dir.exists():
            log_files = list(output_dir.glob("gym_collector_*.log"))
            if log_files:
                logger.info(f"✓ Found {len(log_files)} log file(s)")
                for log_file in log_files[:3]:  # Show first 3
                    logger.info(f"  - {log_file.name}")
                test_cases.append(('log_files_exist', True))
            else:
                logger.warning("⚠ No log files found (may not have run main.py yet)")
                test_cases.append(('log_files_exist', False))
        else:
            logger.error("✗ Cannot check for log files, output directory missing")
            test_cases.append(('log_files_exist', False))
        
        # Test 3: Verify logging configuration
        logger.info("\nTest 3: Verifying logging configuration...")
        root_logger = logging.getLogger()
        if root_logger.handlers:
            logger.info(f"✓ Logging configured with {len(root_logger.handlers)} handler(s)")
            for handler in root_logger.handlers:
                logger.info(f"  - {type(handler).__name__}")
            test_cases.append(('logging_configured', True))
        else:
            logger.error("✗ No logging handlers configured")
            test_cases.append(('logging_configured', False))
        
        passed = sum(1 for _, result in test_cases if result)
        failed = sum(1 for _, result in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Logging Functionality Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'logging_functionality',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def run_all_tests(self):
        """Run all error scenario tests."""
        logger.info("\n" + "="*60)
        logger.info("STARTING ERROR SCENARIO TESTS")
        logger.info("="*60)
        
        # Run all test suites
        self.test_invalid_postcode_formats()
        self.test_valid_postcode_edge_cases()
        self.test_network_error_handling()
        self.test_inaccessible_website_handling()
        self.test_logging_functionality()
        
        # Generate summary
        self.generate_summary()
    
    def generate_summary(self):
        """Generate and display summary of all tests."""
        logger.info("\n" + "="*60)
        logger.info("ERROR SCENARIO TEST SUMMARY")
        logger.info("="*60 + "\n")
        
        total_tests = sum(r['total'] for r in self.results)
        total_passed = sum(r['passed'] for r in self.results)
        total_failed = sum(r['failed'] for r in self.results)
        
        logger.info(f"Total tests run: {total_tests}")
        logger.info(f"Total passed: {total_passed}")
        logger.info(f"Total failed: {total_failed}")
        logger.info(f"Success rate: {(total_passed/total_tests*100):.1f}%")
        
        logger.info("\nDetailed Results by Test Suite:")
        logger.info("-" * 60)
        
        for result in self.results:
            test_name = result['test'].replace('_', ' ').title()
            status = "✓ PASS" if result['failed'] == 0 else "⚠ PARTIAL"
            logger.info(f"\n{status} - {test_name}")
            logger.info(f"  Passed: {result['passed']}/{result['total']}")
            if result['failed'] > 0:
                logger.info(f"  Failed: {result['failed']}/{result['total']}")
        
        logger.info("\n" + "="*60)
        logger.info("ERROR SCENARIO TEST EXECUTION COMPLETED")
        logger.info("="*60 + "\n")


def main():
    """Main entry point for error scenario tests."""
    runner = ErrorScenarioTestRunner()
    runner.run_all_tests()


if __name__ == "__main__":
    main()
