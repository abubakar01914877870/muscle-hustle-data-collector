"""
Import gym data from Facebook pages listed in CSV file.

This script reads gym Facebook page URLs from 'gym_facebook_pages.csv'
and collects publicly available information from each page.
"""

import csv
import sys
import logging
from pathlib import Path
from datetime import datetime

from modules.facebook_collector import FacebookCollector
from modules.export_manager import ExportManager
from modules.display import ConsoleDisplay
from modules.models import Config, GymData


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def read_facebook_csv(csv_file: str = 'gym_facebook_pages.csv') -> list:
    """
    Read gym Facebook pages from CSV file.
    
    Args:
        csv_file: Path to CSV file with Facebook page URLs
        
    Returns:
        list: List of dictionaries with gym information
    """
    gyms = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                gyms.append(row)
        
        logger.info(f"Read {len(gyms)} gyms from {csv_file}")
        return gyms
        
    except FileNotFoundError:
        logger.error(f"File not found: {csv_file}")
        logger.info("Please create 'gym_facebook_pages.csv' with columns:")
        logger.info("  gym_name,facebook_url,postcode,area")
        return []
    except Exception as e:
        logger.error(f"Error reading CSV: {e}")
        return []


def collect_gym_data(gym_info: dict, collector: FacebookCollector) -> GymData:
    """
    Collect data for a single gym from its Facebook page.
    
    Args:
        gym_info: Dictionary with gym basic info from CSV
        collector: FacebookCollector instance
        
    Returns:
        GymData: Collected gym data
    """
    # Start with basic info from CSV
    gym_data = GymData(
        name=gym_info.get('gym_name', 'Unknown Gym'),
        address=gym_info.get('area', 'Not Available'),
        source_url=gym_info.get('facebook_url', '')
    )
    
    # Try to extract additional info from Facebook page
    facebook_url = gym_info.get('facebook_url', '')
    if facebook_url:
        try:
            fb_data = collector.extract_page_info(facebook_url)
            
            if fb_data:
                # Update gym data with Facebook info
                if fb_data.get('name'):
                    gym_data.name = fb_data['name']
                if fb_data.get('phone'):
                    gym_data.phone = fb_data['phone']
                if fb_data.get('address'):
                    gym_data.address = fb_data['address']
                if fb_data.get('website'):
                    gym_data.website = fb_data['website']
                if fb_data.get('description'):
                    gym_data.reviews_summary = fb_data['description']
                
                logger.info(f"✓ Collected data for: {gym_data.name}")
            else:
                logger.warning(f"⚠ Limited data for: {gym_data.name}")
                
        except Exception as e:
            logger.error(f"✗ Failed to collect data for {gym_data.name}: {e}")
    
    return gym_data


def main():
    """Main entry point for Facebook gym import."""
    display = ConsoleDisplay()
    
    display.show_info("="*60)
    display.show_info("Facebook Gym Data Importer")
    display.show_info("="*60)
    
    # Read gyms from CSV
    display.show_info("\nReading gym list from CSV...")
    gyms = read_facebook_csv()
    
    if not gyms:
        display.show_error("No gyms found in CSV file")
        display.show_info("\nTo use this tool:")
        display.show_info("1. Create 'gym_facebook_pages.csv' with columns:")
        display.show_info("   gym_name,facebook_url,postcode,area")
        display.show_info("2. Add gym Facebook page URLs")
        display.show_info("3. Run this script again")
        sys.exit(1)
    
    display.show_success(f"Found {len(gyms)} gyms in CSV")
    
    # Initialize components
    config = Config()
    collector = FacebookCollector(config)
    export_manager = ExportManager(config.output_directory)
    
    # Collect data for each gym
    display.show_info(f"\nCollecting data for {len(gyms)} gyms...")
    gym_data_list = []
    successful = 0
    failed = 0
    
    for idx, gym_info in enumerate(gyms, 1):
        display.show_progress(idx, len(gyms), gym_info.get('gym_name', 'Unknown'))
        
        try:
            gym_data = collect_gym_data(gym_info, collector)
            gym_data_list.append(gym_data)
            
            if gym_data.is_complete():
                successful += 1
            
            # Display collected info
            display.show_gym_info(gym_data)
            
            # Rate limiting
            import time
            time.sleep(config.request_delay)
            
        except Exception as e:
            failed += 1
            display.show_error(f"Failed to process {gym_info.get('gym_name')}: {e}")
    
    # Export results
    if gym_data_list:
        display.show_info("\nExporting results...")
        
        # Use first gym's postcode or 'facebook_import'
        postcode = gyms[0].get('postcode', 'facebook_import')
        
        try:
            csv_path = export_manager.export_to_csv(gym_data_list, postcode)
            display.show_success(f"CSV exported: {csv_path}")
        except Exception as e:
            display.show_error(f"CSV export failed: {e}")
        
        try:
            pdf_path = export_manager.export_to_pdf(gym_data_list, postcode)
            display.show_success(f"PDF exported: {pdf_path}")
        except Exception as e:
            display.show_error(f"PDF export failed: {e}")
        
        # Display summary
        display.show_summary(
            total_gyms=len(gyms),
            successful=successful,
            failed=failed,
            csv_path=csv_path if 'csv_path' in locals() else None,
            pdf_path=pdf_path if 'pdf_path' in locals() else None
        )
    else:
        display.show_warning("No gym data collected")
    
    display.show_info("\n" + "="*60)
    display.show_success("Import completed!")
    display.show_info("="*60)


if __name__ == "__main__":
    main()
