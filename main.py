"""
Gym Information Collector - Main Entry Point

A command-line application that searches for gyms in a specific postcode area
and collects comprehensive information about each gym.
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import List

from modules.validators import PostcodeValidator
from modules.search_engine import GymSearchEngine
from modules.selenium_search import SeleniumGymSearch
from modules.data_collector import GymDataCollector
from modules.display import ConsoleDisplay
from modules.export_manager import ExportManager
from modules.models import Config, GymData, SearchResult


def setup_logging() -> logging.Logger:
    """
    Configure logging for the application.
    
    Creates output directory if it doesn't exist and sets up logging
    to both file and console with timestamp.
    
    Returns:
        logging.Logger: Configured logger instance
    
    Requirements: 8.5
    """
    # Create output directory if it doesn't exist
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = output_dir / f"gym_collector_{timestamp}.log"
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Log file created: {log_file}")
    
    return logger


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        argparse.Namespace: Parsed arguments
    
    Requirements: 1.1, 7.1
    """
    parser = argparse.ArgumentParser(
        description="Collect gym information for a specific postcode area in Bangladesh",
        epilog="Example: python main.py --postcode '1215'"
    )
    parser.add_argument(
        "-p", "--postcode",
        required=True,
        help="Bangladesh postcode to search for gyms (4 digits, e.g., '1215' for Dhaka)"
    )
    
    return parser.parse_args()


def validate_postcode(postcode: str, validator: PostcodeValidator, display: ConsoleDisplay, logger: logging.Logger) -> str:
    """
    Validate and normalize postcode input.
    
    Args:
        postcode: Raw postcode input from user
        validator: PostcodeValidator instance
        display: ConsoleDisplay instance for user feedback
        logger: Logger instance
    
    Returns:
        str: Normalized postcode
    
    Raises:
        SystemExit: If postcode is invalid after validation
    
    Requirements: 1.1, 1.3, 7.3, 8.1
    """
    try:
        # Validate postcode format
        if not validator.validate(postcode):
            error_msg = f"Invalid postcode format: '{postcode}'. Please provide a valid Bangladesh postcode (4 digits, e.g., '1215')"
            display.show_error(error_msg)
            logger.error(error_msg)
            sys.exit(1)
        
        # Normalize postcode
        normalized_postcode = validator.normalize(postcode)
        logger.info(f"Postcode validated and normalized: {normalized_postcode}")
        return normalized_postcode
        
    except ValueError as e:
        error_msg = f"Postcode validation error: {e}"
        display.show_error(error_msg)
        logger.error(error_msg)
        sys.exit(1)
    except Exception as e:
        error_msg = f"Unexpected error during postcode validation: {e}"
        display.show_error(error_msg)
        logger.error(error_msg)
        sys.exit(1)


def search_for_gyms(postcode: str, search_engine: GymSearchEngine, display: ConsoleDisplay, logger: logging.Logger) -> List[SearchResult]:
    """
    Search for gyms in the specified postcode area.
    
    Args:
        postcode: Normalized postcode
        search_engine: GymSearchEngine instance
        display: ConsoleDisplay instance for user feedback
        logger: Logger instance
    
    Returns:
        List[SearchResult]: List of found gyms
    
    Raises:
        SystemExit: If no gyms are found or search fails
    
    Requirements: 1.2, 1.4, 8.3
    """
    try:
        display.show_info(f"Searching for gyms near {postcode}...")
        logger.info(f"Starting gym search for postcode: {postcode}")
        
        # Execute search
        search_results = search_engine.search_gyms(postcode)
        
        # Handle case where no gyms are found
        if not search_results:
            error_msg = f"No gyms found for postcode: {postcode}"
            display.show_warning(error_msg)
            logger.warning(error_msg)
            sys.exit(0)
        
        # Display count
        display.show_success(f"Found {len(search_results)} gyms")
        logger.info(f"Found {len(search_results)} gyms")
        
        return search_results
        
    except Exception as e:
        error_msg = f"Error during gym search: {e}"
        display.show_error(error_msg)
        logger.error(error_msg, exc_info=True)
        sys.exit(1)


def collect_gym_data(search_results: List[SearchResult], collector: GymDataCollector, display: ConsoleDisplay, logger: logging.Logger) -> tuple[List[GymData], int, int]:
    """
    Collect detailed data for each gym.
    
    Args:
        search_results: List of search results
        collector: GymDataCollector instance
        display: ConsoleDisplay instance for user feedback
        logger: Logger instance
    
    Returns:
        tuple: (list of GymData objects, successful count, failed count)
    
    Requirements: 3.1, 3.2, 8.1, 8.2
    """
    gym_data_list = []
    successful = 0
    failed = 0
    total = len(search_results)
    
    display.show_info(f"\nCollecting detailed information for {total} gyms...\n")
    
    for idx, search_result in enumerate(search_results, 1):
        try:
            # Show progress
            display.show_progress(idx, total, search_result.gym_name)
            
            # Collect gym details
            gym_data = collector.collect_gym_details(search_result)
            
            # Add to list
            gym_data_list.append(gym_data)
            
            # Display gym info
            display.show_gym_info(gym_data)
            
            # Track success
            if gym_data.is_complete():
                successful += 1
            else:
                logger.warning(f"Incomplete data collected for: {search_result.gym_name}")
            
        except Exception as e:
            failed += 1
            error_msg = f"Failed to collect data for {search_result.gym_name}: {e}"
            display.show_warning(error_msg)
            logger.error(error_msg, exc_info=True)
            
            # Continue with next gym
            continue
    
    logger.info(f"Data collection complete. Successful: {successful}, Failed: {failed}")
    
    return gym_data_list, successful, failed


def export_data(gym_data_list: List[GymData], postcode: str, export_manager: ExportManager, display: ConsoleDisplay, logger: logging.Logger) -> tuple[str, str]:
    """
    Export collected data to CSV and PDF formats.
    
    Args:
        gym_data_list: List of GymData objects
        postcode: Postcode used in search
        export_manager: ExportManager instance
        display: ConsoleDisplay instance for user feedback
        logger: Logger instance
    
    Returns:
        tuple: (csv_path, pdf_path) or (None, None) if both fail
    
    Requirements: 4.5, 5.5, 7.2, 7.3, 8.4
    """
    csv_path = None
    pdf_path = None
    
    # Export to CSV
    try:
        display.show_info("\nExporting data to CSV...")
        csv_path = export_manager.export_to_csv(gym_data_list, postcode)
        display.show_success(f"CSV exported: {csv_path}")
        logger.info(f"CSV export successful: {csv_path}")
    except Exception as e:
        error_msg = f"Failed to export CSV: {e}"
        display.show_error(error_msg)
        logger.error(error_msg, exc_info=True)
    
    # Export to PDF
    try:
        display.show_info("Exporting data to PDF...")
        pdf_path = export_manager.export_to_pdf(gym_data_list, postcode)
        display.show_success(f"PDF exported: {pdf_path}")
        logger.info(f"PDF export successful: {pdf_path}")
    except Exception as e:
        error_msg = f"Failed to export PDF: {e}"
        display.show_error(error_msg)
        logger.error(error_msg, exc_info=True)
    
    return csv_path, pdf_path


def main():
    """
    Main entry point for the application.
    
    Orchestrates the complete workflow:
    1. Parse command-line arguments
    2. Set up logging
    3. Validate postcode
    4. Search for gyms
    5. Collect detailed data
    6. Display results
    7. Export to CSV and PDF
    8. Display summary
    
    Requirements: 1.1, 1.2, 1.4, 3.1, 3.2, 3.4, 4.5, 5.5, 7.2, 7.3, 8.1, 8.2, 8.3
    """
    # Initialize components
    logger = None
    display = ConsoleDisplay()
    
    try:
        # Set up logging (subtask 8.4)
        logger = setup_logging()
        logger.info("="*60)
        logger.info("Gym Information Collector started")
        logger.info("="*60)
        
        # Parse command-line arguments (subtask 8.1)
        args = parse_arguments()
        
        # Initialize configuration
        config = Config()
        
        # Initialize all components (subtask 8.2)
        validator = PostcodeValidator()
        # Use Selenium-based search with Chrome profile
        search_engine = SeleniumGymSearch(config, use_profile=True)
        collector = GymDataCollector(config)
        export_manager = ExportManager(config.output_directory)
        
        # Validate postcode (subtask 8.2, 8.3)
        normalized_postcode = validate_postcode(args.postcode, validator, display, logger)
        
        # Search for gyms (subtask 8.2, 8.3)
        search_results = search_for_gyms(normalized_postcode, search_engine, display, logger)
        
        # Collect detailed data for each gym (subtask 8.2, 8.3)
        gym_data_list, successful, failed = collect_gym_data(search_results, collector, display, logger)
        
        # Export to CSV and PDF (subtask 8.2, 8.3)
        csv_path, pdf_path = export_data(gym_data_list, normalized_postcode, export_manager, display, logger)
        
        # Display summary (subtask 8.2)
        display.show_summary(
            total_gyms=len(search_results),
            successful=successful,
            failed=failed,
            csv_path=csv_path,
            pdf_path=pdf_path
        )
        
        logger.info("="*60)
        logger.info("Gym Information Collector completed successfully")
        logger.info("="*60)
        
    except KeyboardInterrupt:
        # Handle user interruption gracefully (subtask 8.3)
        if logger:
            logger.warning("Application interrupted by user")
        display.show_warning("\nApplication interrupted by user")
        sys.exit(130)
        
    except SystemExit:
        # Re-raise SystemExit to allow proper exit codes
        raise
        
    except Exception as e:
        # Catch-all for unexpected errors (subtask 8.3)
        error_msg = f"Unexpected error: {e}"
        if logger:
            logger.critical(error_msg, exc_info=True)
        display.show_error(error_msg)
        display.show_error("Application terminated due to unexpected error")
        sys.exit(1)


if __name__ == "__main__":
    main()
