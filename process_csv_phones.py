"""
Process existing CSV files to extract phone numbers from address field.

This script:
1. Reads CSV files from output folder
2. Extracts phone numbers from Address column
3. Moves phone numbers to Phone column
4. Cleans up Address column
5. Saves updated CSV
"""

import pandas as pd
import re
import os
from pathlib import Path


def extract_phone_from_text(text):
    """
    Extract Bangladesh phone number from text.
    
    Args:
        text: Text that may contain a phone number
        
    Returns:
        tuple: (phone_number, cleaned_text)
    """
    if not isinstance(text, str):
        return None, text
    
    # Bangladesh phone number patterns
    patterns = [
        r'Phone:\s*(\+?880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3})',  # Phone: +880 1XXX-XXX-XXX
        r'Phone:\s*(01[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3})',          # Phone: 01XXX-XXX-XXX
        r'\+880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',              # +880 1XXX-XXX-XXX
        r'880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',                # 880 1XXX-XXX-XXX
        r'01[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',                     # 01XXX-XXX-XXX
        r'01[3-9]\d{8}',                                           # 01XXXXXXXXX
    ]
    
    phone = None
    cleaned_text = text
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            phone = match.group(1) if match.lastindex else match.group(0)
            # Remove the phone number from text
            cleaned_text = re.sub(r'\s*\|\s*Phone:\s*[^\|]+\|?', '', text)
            cleaned_text = cleaned_text.replace(phone, '').strip()
            # Clean up extra pipes and spaces
            cleaned_text = re.sub(r'\s*\|\s*\|', ' |', cleaned_text)
            cleaned_text = re.sub(r'^\s*\|\s*', '', cleaned_text)
            cleaned_text = re.sub(r'\s*\|\s*$', '', cleaned_text)
            cleaned_text = cleaned_text.strip()
            break
    
    return phone, cleaned_text


def process_csv_file(csv_path):
    """
    Process a single CSV file to extract phone numbers.
    
    Args:
        csv_path: Path to CSV file
    """
    print(f"\nProcessing: {csv_path}")
    
    try:
        # Read CSV
        df = pd.read_csv(csv_path)
        
        print(f"  Found {len(df)} rows")
        
        # Check if Address and Phone columns exist
        if 'Address' not in df.columns or 'Phone' not in df.columns:
            print(f"  ✗ Skipping - missing Address or Phone column")
            return
        
        # Process each row
        phones_extracted = 0
        for idx, row in df.iterrows():
            address = row['Address']
            current_phone = row['Phone']
            
            # Only extract if Phone is "Not Available" and Address contains phone
            if (current_phone == 'Not Available' or pd.isna(current_phone)) and isinstance(address, str):
                phone, cleaned_address = extract_phone_from_text(address)
                
                if phone:
                    df.at[idx, 'Phone'] = phone
                    df.at[idx, 'Address'] = cleaned_address
                    phones_extracted += 1
                    print(f"  ✓ Row {idx + 1}: Extracted {phone}")
        
        if phones_extracted > 0:
            # Save updated CSV
            output_path = csv_path.replace('.csv', '_cleaned.csv')
            df.to_csv(output_path, index=False, encoding='utf-8', quoting=1)
            print(f"  ✓ Saved cleaned CSV: {output_path}")
            print(f"  ✓ Extracted {phones_extracted} phone numbers")
        else:
            print(f"  ℹ No phone numbers to extract")
        
    except Exception as e:
        print(f"  ✗ Error: {e}")


def main():
    """Main function to process all CSV files in output folder."""
    print("="*60)
    print("CSV Phone Number Extractor")
    print("="*60)
    
    # Find all CSV files in output folder
    output_dir = Path("output")
    
    if not output_dir.exists():
        print("\n✗ Output folder not found!")
        return
    
    csv_files = list(output_dir.glob("gym_data_*.csv"))
    
    # Exclude already cleaned files
    csv_files = [f for f in csv_files if '_cleaned' not in f.name]
    
    if not csv_files:
        print("\n✗ No CSV files found in output folder")
        return
    
    print(f"\nFound {len(csv_files)} CSV file(s) to process")
    
    # Process each CSV file
    for csv_file in csv_files:
        process_csv_file(str(csv_file))
    
    print("\n" + "="*60)
    print("Processing Complete!")
    print("="*60)
    print("\nCleaned files are saved with '_cleaned' suffix")
    print("Example: gym_data_1212_*.csv → gym_data_1212_*_cleaned.csv")
    print("="*60)


if __name__ == "__main__":
    main()
