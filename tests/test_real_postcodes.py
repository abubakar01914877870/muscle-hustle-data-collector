"""
Integration tests for the Gym Information Collector with real postcodes.

This test module validates the application with various UK postcodes including:
- Urban areas (high gym density)
- Suburban areas (moderate gym density)
- Rural areas (low gym density)
- Edge cases (no gyms, many gyms)

Requirements: 1.2, 1.5, 8.3
"""

import sys
import os
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.validators import PostcodeValidator
from modules.search_engine import GymSearchEngine
from modules.data_collector import GymDataCollector
from modules.models import Config


# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PostcodeTestRunner:
    """Test runner for validating application with real postcodes."""
    
    def __init__(self):
        """Initialize test components."""
        self.config = Config()
        self.validator = PostcodeValidator()
        self.search_engine = GymSearchEngine(self.config)
        self.collector = GymDataCollector(self.config)
        self.results = []
    
    def test_postcode(self, postcode: str, expected_category: str, description: str):
        """
        Test a single postcode and collect results.
        
        Args:
            postcode: Postcode to test
            expected_category: Category (urban/suburban/rural/edge_case)
            description: Description of the test case
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Testing: {description}")
        logger.info(f"Postcode: {postcode}")
        logger.info(f"Category: {expected_category}")
        logger.info(f"{'='*60}")
        
        result = {
            'postcode': postcode,
            'category': expected_category,
            'description': description,
            'validation_passed': False,
            'search_successful': False,
            'gyms_found': 0,
            'data_collection_successful': False,
            'complete_records': 0,
            'errors': []
        }
        
        try:
            # Test 1: Validate postcode
            logger.info("Step 1: Validating postcode...")
            if self.validator.validate(postcode):
                normalized = self.validator.normalize(postcode)
                result['validation_passed'] = True
                result['normalized_postcode'] = normalized
                logger.info(f"✓ Validation passed: {normalized}")
            else:
                result['errors'].append("Postcode validation failed")
                logger.error("✗ Validation failed")
                self.results.append(result)
                return result
            
            # Test 2: Search for gyms
            logger.info("Step 2: Searching for gyms...")
            search_results = self.search_engine.search_gyms(normalized)
            result['gyms_found'] = len(search_results)
            result['search_successful'] = True
            
            if search_results:
                logger.info(f"✓ Found {len(search_results)} gyms")
                
                # Display first few gym names
                for idx, gym in enumerate(search_results[:5], 1):
                    logger.info(f"  {idx}. {gym.gym_name}")
                if len(search_results) > 5:
                    logger.info(f"  ... and {len(search_results) - 5} more")
            else:
                logger.warning("✓ Search completed but no gyms found")
            
            # Test 3: Collect data for first few gyms (limit to 3 for testing)
            if search_results:
                logger.info("Step 3: Collecting detailed data (testing first 3 gyms)...")
                test_limit = min(3, len(search_results))
                complete_count = 0
                
                for idx, search_result in enumerate(search_results[:test_limit], 1):
                    try:
                        logger.info(f"  Collecting data for gym {idx}/{test_limit}: {search_result.gym_name}")
                        gym_data = self.collector.collect_gym_details(search_result)
                        
                        if gym_data.is_complete():
                            complete_count += 1
                            logger.info(f"    ✓ Complete data collected")
                        else:
                            logger.info(f"    ⚠ Partial data collected")
                        
                    except Exception as e:
                        logger.error(f"    ✗ Failed to collect data: {e}")
                        result['errors'].append(f"Data collection failed for {search_result.gym_name}: {e}")
                
                result['complete_records'] = complete_count
                result['data_collection_successful'] = True
                logger.info(f"✓ Data collection completed: {complete_count}/{test_limit} complete records")
            
            # Overall result
            logger.info(f"\n{'='*60}")
            logger.info(f"Test Result: {'PASSED' if result['search_successful'] else 'FAILED'}")
            logger.info(f"{'='*60}\n")
            
        except Exception as e:
            logger.error(f"✗ Test failed with exception: {e}")
            result['errors'].append(str(e))
        
        self.results.append(result)
        return result
    
    def run_all_tests(self):
        """Run all postcode tests."""
        logger.info("\n" + "="*60)
        logger.info("STARTING REAL POSTCODE TESTS")
        logger.info("="*60 + "\n")
        
        # Test cases covering different scenarios
        test_cases = [
            # Urban areas (high gym density)
            ("SW1A 1AA", "urban", "Central London - Westminster (high density)"),
            ("M1 1AA", "urban", "Manchester city center (high density)"),
            
            # Suburban areas (moderate gym density)
            ("CR0 1AA", "suburban", "Croydon - South London suburb (moderate density)"),
            ("B15 1AA", "suburban", "Birmingham suburb (moderate density)"),
            
            # Rural/small town (low gym density)
            ("CA11 7AA", "rural", "Penrith - Cumbria rural town (low density)"),
            
            # Edge case: Very remote area (possibly no gyms)
            ("IV27 4AA", "edge_case", "Scottish Highlands - very remote (possibly no gyms)"),
        ]
        
        for postcode, category, description in test_cases:
            self.test_postcode(postcode, category, description)
        
        # Generate summary report
        self.generate_summary()
    
    def generate_summary(self):
        """Generate and display summary of all tests."""
        logger.info("\n" + "="*60)
        logger.info("TEST SUMMARY")
        logger.info("="*60 + "\n")
        
        total_tests = len(self.results)
        passed_validation = sum(1 for r in self.results if r['validation_passed'])
        successful_searches = sum(1 for r in self.results if r['search_successful'])
        total_gyms_found = sum(r['gyms_found'] for r in self.results)
        successful_collections = sum(1 for r in self.results if r['data_collection_successful'])
        
        logger.info(f"Total tests run: {total_tests}")
        logger.info(f"Validation passed: {passed_validation}/{total_tests}")
        logger.info(f"Successful searches: {successful_searches}/{total_tests}")
        logger.info(f"Total gyms found: {total_gyms_found}")
        logger.info(f"Data collection successful: {successful_collections}/{total_tests}")
        
        logger.info("\nDetailed Results:")
        logger.info("-" * 60)
        
        for result in self.results:
            status = "✓ PASS" if result['search_successful'] else "✗ FAIL"
            logger.info(f"\n{status} - {result['postcode']} ({result['category']})")
            logger.info(f"  Description: {result['description']}")
            logger.info(f"  Gyms found: {result['gyms_found']}")
            logger.info(f"  Complete records: {result['complete_records']}")
            
            if result['errors']:
                logger.info(f"  Errors:")
                for error in result['errors']:
                    logger.info(f"    - {error}")
        
        logger.info("\n" + "="*60)
        logger.info("TEST EXECUTION COMPLETED")
        logger.info("="*60 + "\n")
        
        # Return summary for programmatic access
        return {
            'total_tests': total_tests,
            'passed_validation': passed_validation,
            'successful_searches': successful_searches,
            'total_gyms_found': total_gyms_found,
            'successful_collections': successful_collections,
            'results': self.results
        }


def main():
    """Main entry point for real postcode tests."""
    runner = PostcodeTestRunner()
    runner.run_all_tests()


if __name__ == "__main__":
    main()
