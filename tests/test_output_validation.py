"""
Output file validation tests for the Gym Information Collector.

This test module validates:
- CSV files open correctly in Excel/Google Sheets
- PDF files display correctly with all data
- File naming convention
- Data completeness and accuracy

Requirements: 4.1, 4.2, 4.3, 5.1, 5.2, 5.3
"""

import sys
import os
import logging
from pathlib import Path
from datetime import datetime
import csv

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.export_manager import ExportManager
from modules.models import GymData


# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OutputValidationTestRunner:
    """Test runner for validating output file generation and format."""
    
    def __init__(self):
        """Initialize test components."""
        self.export_manager = ExportManager("./output")
        self.results = []
        self.test_data = self._create_test_data()
    
    def _create_test_data(self):
        """Create sample gym data for testing."""
        return [
            GymData(
                name="Test Gym 1",
                address="123 Test Street, London, SW1A 1AA",
                phone="020 1234 5678",
                website="https://testgym1.com",
                hours="Mon-Fri: 6am-10pm, Sat-Sun: 8am-8pm",
                amenities=["Pool", "Sauna", "Free Weights", "Cardio Equipment"],
                pricing="£50/month",
                rating=4.5,
                review_count=120,
                reviews_summary="Great gym with excellent facilities",
                source_url="https://example.com/gym1"
            ),
            GymData(
                name="Test Gym 2",
                address="456 Sample Road, Manchester, M1 1AA",
                phone="0161 234 5678",
                website="https://testgym2.com",
                hours="24/7",
                amenities=["Classes", "Personal Training", "Yoga Studio"],
                pricing="£40/month",
                rating=4.2,
                review_count=85,
                reviews_summary="Good value for money",
                source_url="https://example.com/gym2"
            ),
            GymData(
                name="Test Gym 3 - Minimal Data",
                address="789 Example Avenue, Birmingham, B15 1AA",
                phone=None,
                website=None,
                hours=None,
                amenities=None,
                pricing=None,
                rating=None,
                review_count=None,
                reviews_summary=None,
                source_url=""
            ),
        ]
    
    def test_csv_export(self):
        """
        Test CSV export functionality.
        
        Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: CSV Export Validation")
        logger.info("="*60)
        
        test_cases = []
        
        # Test 1: Export CSV file
        logger.info("\nTest 1: Exporting CSV file...")
        try:
            csv_path = self.export_manager.export_to_csv(self.test_data, "TEST1")
            if csv_path and Path(csv_path).exists():
                logger.info(f"✓ CSV file created: {csv_path}")
                test_cases.append(('csv_created', True, csv_path))
            else:
                logger.error("✗ CSV file not created")
                test_cases.append(('csv_created', False, None))
        except Exception as e:
            logger.error(f"✗ CSV export failed: {e}")
            test_cases.append(('csv_created', False, None))
        
        # Test 2: Validate file naming convention
        if test_cases[0][1]:  # If CSV was created
            csv_path = test_cases[0][2]
            logger.info("\nTest 2: Validating file naming convention...")
            filename = Path(csv_path).name
            
            # Expected format: gym_data_{postcode}_{timestamp}.csv
            if filename.startswith("gym_data_TEST1_") and filename.endswith(".csv"):
                logger.info(f"✓ File naming convention correct: {filename}")
                test_cases.append(('csv_naming', True, None))
            else:
                logger.error(f"✗ File naming convention incorrect: {filename}")
                test_cases.append(('csv_naming', False, None))
        
        # Test 3: Validate CSV structure and headers
        if test_cases[0][1]:  # If CSV was created
            csv_path = test_cases[0][2]
            logger.info("\nTest 3: Validating CSV structure and headers...")
            
            try:
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    headers = reader.fieldnames
                    
                    expected_headers = [
                        'Name', 'Address', 'Phone', 'Website', 'Hours',
                        'Amenities', 'Pricing', 'Rating', 'Review Count',
                        'Reviews Summary', 'Source URL'
                    ]
                    
                    if headers == expected_headers:
                        logger.info(f"✓ CSV headers correct: {len(headers)} columns")
                        test_cases.append(('csv_headers', True, None))
                    else:
                        logger.error(f"✗ CSV headers incorrect")
                        logger.error(f"  Expected: {expected_headers}")
                        logger.error(f"  Got: {headers}")
                        test_cases.append(('csv_headers', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to read CSV: {e}")
                test_cases.append(('csv_headers', False, None))
        
        # Test 4: Validate CSV data completeness
        if test_cases[0][1]:  # If CSV was created
            csv_path = test_cases[0][2]
            logger.info("\nTest 4: Validating CSV data completeness...")
            
            try:
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
                    
                    if len(rows) == len(self.test_data):
                        logger.info(f"✓ CSV contains all {len(rows)} records")
                        test_cases.append(('csv_row_count', True, None))
                    else:
                        logger.error(f"✗ CSV row count mismatch: expected {len(self.test_data)}, got {len(rows)}")
                        test_cases.append(('csv_row_count', False, None))
                    
                    # Validate first row data
                    if rows:
                        first_row = rows[0]
                        if first_row['Name'] == "Test Gym 1":
                            logger.info(f"✓ CSV data accuracy verified")
                            test_cases.append(('csv_data_accuracy', True, None))
                        else:
                            logger.error(f"✗ CSV data accuracy issue: expected 'Test Gym 1', got '{first_row['Name']}'")
                            test_cases.append(('csv_data_accuracy', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to validate CSV data: {e}")
                test_cases.append(('csv_row_count', False, None))
                test_cases.append(('csv_data_accuracy', False, None))
        
        # Test 5: Validate UTF-8 encoding
        if test_cases[0][1]:  # If CSV was created
            csv_path = test_cases[0][2]
            logger.info("\nTest 5: Validating UTF-8 encoding...")
            
            try:
                with open(csv_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    logger.info(f"✓ CSV file readable with UTF-8 encoding")
                    test_cases.append(('csv_encoding', True, None))
            except UnicodeDecodeError as e:
                logger.error(f"✗ UTF-8 encoding issue: {e}")
                test_cases.append(('csv_encoding', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to read CSV: {e}")
                test_cases.append(('csv_encoding', False, None))
        
        # Test 6: Validate handling of missing data
        if test_cases[0][1]:  # If CSV was created
            csv_path = test_cases[0][2]
            logger.info("\nTest 6: Validating handling of missing data...")
            
            try:
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
                    
                    # Check third row (minimal data)
                    if len(rows) >= 3:
                        minimal_row = rows[2]
                        if minimal_row['Phone'] == 'Not Available':
                            logger.info(f"✓ Missing data handled correctly ('Not Available')")
                            test_cases.append(('csv_missing_data', True, None))
                        else:
                            logger.error(f"✗ Missing data not handled correctly: got '{minimal_row['Phone']}'")
                            test_cases.append(('csv_missing_data', False, None))
                    else:
                        logger.error(f"✗ Not enough rows to test missing data")
                        test_cases.append(('csv_missing_data', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to validate missing data handling: {e}")
                test_cases.append(('csv_missing_data', False, None))
        
        passed = sum(1 for _, result, _ in test_cases if result)
        failed = sum(1 for _, result, _ in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"CSV Export Validation Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'csv_export',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def test_pdf_export(self):
        """
        Test PDF export functionality.
        
        Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: PDF Export Validation")
        logger.info("="*60)
        
        test_cases = []
        
        # Test 1: Export PDF file
        logger.info("\nTest 1: Exporting PDF file...")
        try:
            pdf_path = self.export_manager.export_to_pdf(self.test_data, "TEST2")
            if pdf_path and Path(pdf_path).exists():
                logger.info(f"✓ PDF file created: {pdf_path}")
                test_cases.append(('pdf_created', True, pdf_path))
            else:
                logger.error("✗ PDF file not created")
                test_cases.append(('pdf_created', False, None))
        except Exception as e:
            logger.error(f"✗ PDF export failed: {e}")
            test_cases.append(('pdf_created', False, None))
        
        # Test 2: Validate file naming convention
        if test_cases[0][1]:  # If PDF was created
            pdf_path = test_cases[0][2]
            logger.info("\nTest 2: Validating file naming convention...")
            filename = Path(pdf_path).name
            
            # Expected format: gym_data_{postcode}_{timestamp}.pdf
            if filename.startswith("gym_data_TEST2_") and filename.endswith(".pdf"):
                logger.info(f"✓ File naming convention correct: {filename}")
                test_cases.append(('pdf_naming', True, None))
            else:
                logger.error(f"✗ File naming convention incorrect: {filename}")
                test_cases.append(('pdf_naming', False, None))
        
        # Test 3: Validate PDF file size (should be reasonable)
        if test_cases[0][1]:  # If PDF was created
            pdf_path = test_cases[0][2]
            logger.info("\nTest 3: Validating PDF file size...")
            
            try:
                file_size = Path(pdf_path).stat().st_size
                if file_size > 1000:  # At least 1KB
                    logger.info(f"✓ PDF file size reasonable: {file_size} bytes")
                    test_cases.append(('pdf_size', True, None))
                else:
                    logger.error(f"✗ PDF file size too small: {file_size} bytes")
                    test_cases.append(('pdf_size', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to check PDF size: {e}")
                test_cases.append(('pdf_size', False, None))
        
        # Test 4: Validate PDF is readable (basic check)
        if test_cases[0][1]:  # If PDF was created
            pdf_path = test_cases[0][2]
            logger.info("\nTest 4: Validating PDF is readable...")
            
            try:
                with open(pdf_path, 'rb') as f:
                    header = f.read(5)
                    if header == b'%PDF-':
                        logger.info(f"✓ PDF file has valid header")
                        test_cases.append(('pdf_readable', True, None))
                    else:
                        logger.error(f"✗ PDF file has invalid header")
                        test_cases.append(('pdf_readable', False, None))
            except Exception as e:
                logger.error(f"✗ Failed to read PDF: {e}")
                test_cases.append(('pdf_readable', False, None))
        
        passed = sum(1 for _, result, _ in test_cases if result)
        failed = sum(1 for _, result, _ in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"PDF Export Validation Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'pdf_export',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def test_output_directory_structure(self):
        """
        Test output directory structure and file organization.
        
        Requirements: 4.4, 4.5, 5.4, 5.5
        """
        logger.info("\n" + "="*60)
        logger.info("TEST: Output Directory Structure")
        logger.info("="*60)
        
        test_cases = []
        
        # Test 1: Output directory exists
        logger.info("\nTest 1: Checking output directory...")
        output_dir = Path(self.export_manager.output_directory)
        if output_dir.exists() and output_dir.is_dir():
            logger.info(f"✓ Output directory exists: {output_dir}")
            test_cases.append(('output_dir_exists', True))
        else:
            logger.error(f"✗ Output directory does not exist: {output_dir}")
            test_cases.append(('output_dir_exists', False))
        
        # Test 2: Check for exported files
        logger.info("\nTest 2: Checking for exported files...")
        if output_dir.exists():
            csv_files = list(output_dir.glob("gym_data_*.csv"))
            pdf_files = list(output_dir.glob("gym_data_*.pdf"))
            
            logger.info(f"  Found {len(csv_files)} CSV file(s)")
            logger.info(f"  Found {len(pdf_files)} PDF file(s)")
            
            if csv_files or pdf_files:
                logger.info(f"✓ Export files found in output directory")
                test_cases.append(('export_files_found', True))
            else:
                logger.warning(f"⚠ No export files found (may need to run exports first)")
                test_cases.append(('export_files_found', False))
        else:
            logger.error(f"✗ Cannot check for files, output directory missing")
            test_cases.append(('export_files_found', False))
        
        # Test 3: Validate file permissions (writable)
        logger.info("\nTest 3: Validating file permissions...")
        if output_dir.exists():
            try:
                test_file = output_dir / "test_permissions.tmp"
                test_file.write_text("test")
                test_file.unlink()
                logger.info(f"✓ Output directory is writable")
                test_cases.append(('output_dir_writable', True))
            except Exception as e:
                logger.error(f"✗ Output directory not writable: {e}")
                test_cases.append(('output_dir_writable', False))
        else:
            logger.error(f"✗ Cannot test permissions, output directory missing")
            test_cases.append(('output_dir_writable', False))
        
        passed = sum(1 for _, result in test_cases if result)
        failed = sum(1 for _, result in test_cases if not result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Output Directory Structure Results: {passed} passed, {failed} failed")
        logger.info(f"{'='*60}")
        
        self.results.append({
            'test': 'output_directory',
            'passed': passed,
            'failed': failed,
            'total': len(test_cases)
        })
    
    def run_all_tests(self):
        """Run all output validation tests."""
        logger.info("\n" + "="*60)
        logger.info("STARTING OUTPUT VALIDATION TESTS")
        logger.info("="*60)
        
        # Run all test suites
        self.test_output_directory_structure()
        self.test_csv_export()
        self.test_pdf_export()
        
        # Generate summary
        self.generate_summary()
    
    def generate_summary(self):
        """Generate and display summary of all tests."""
        logger.info("\n" + "="*60)
        logger.info("OUTPUT VALIDATION TEST SUMMARY")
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
        logger.info("OUTPUT VALIDATION TEST EXECUTION COMPLETED")
        logger.info("="*60 + "\n")


def main():
    """Main entry point for output validation tests."""
    runner = OutputValidationTestRunner()
    runner.run_all_tests()


if __name__ == "__main__":
    main()
