# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create project directory structure (main.py, modules folder, output folder)
  - Create requirements.txt with all necessary dependencies (requests, beautifulsoup4, pandas, reportlab, rich)
  - Create .gitignore file to exclude output files and virtual environment
  - Set up basic logging configuration
  - _Requirements: 7.1, 7.3_

- [x] 2. Implement data models and configuration





  - [x] 2.1 Create GymData dataclass with all fields (name, address, phone, website, hours, amenities, pricing, rating, reviews)


    - Implement to_dict() method for export functionality
    - Implement is_complete() method to validate essential fields
    - Add proper type hints and optional field handling
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_
  

  - [x] 2.2 Create SearchResult dataclass for initial gym discovery

    - Define fields for gym_name, url, snippet, and source
    - _Requirements: 1.2_
  
  - [x] 2.3 Create Config dataclass for application settings

    - Define request delays, timeouts, retry limits
    - Set output directory path and log level
    - _Requirements: 6.3, 8.1_

- [x] 3. Implement input validation module




  - [x] 3.1 Create PostcodeValidator class


    - Implement validate() method with UK postcode regex pattern
    - Implement normalize() method to standardize postcode format (uppercase, proper spacing)
    - Handle edge cases (extra spaces, lowercase, missing spaces)
    - _Requirements: 1.1, 1.3_
  
  - [x] 3.2 Write unit tests for postcode validation


    - Test valid UK postcode formats
    - Test invalid formats and error handling
    - Test normalization with various input formats
    - _Requirements: 1.3_

- [x] 4. Implement gym search engine





  - [x] 4.1 Create GymSearchEngine class with search_gyms() method


    - Construct search query with postcode: "gyms near {postcode}"
    - Implement HTTP request with proper headers and user-agent
    - Parse search results HTML to extract gym names and URLs
    - Handle pagination to retrieve all results
    - Implement rate limiting between requests (2-3 seconds)
    - _Requirements: 1.2, 1.5, 6.1, 6.3_
  
  - [x] 4.2 Implement search result parsing


    - Extract gym name, URL, and address snippet from search results
    - Create SearchResult objects for each gym found
    - Handle cases where no gyms are found
    - _Requirements: 1.2, 1.4, 8.3_
  
  - [x] 4.3 Add error handling for network issues


    - Implement retry logic with exponential backoff
    - Handle connection timeouts and HTTP errors
    - Log errors and continue processing
    - _Requirements: 6.3, 8.1_

- [x] 5. Implement data collector module





  - [x] 5.1 Create GymDataCollector class


    - Implement collect_gym_details() method that orchestrates data collection
    - Handle both gym websites and listing sites as data sources
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_
  
  - [x] 5.2 Implement website scraping functionality


    - Create extract_from_website() method to scrape gym's official website
    - Parse HTML for contact information (phone, email)
    - Extract operating hours from common HTML patterns
    - Extract amenities list from website content
    - Extract pricing information where available
    - Look for structured data (JSON-LD, microdata)
    - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6, 2.7_
  
  - [x] 5.3 Implement listing site scraping


    - Create extract_from_listings() method for review sites
    - Extract ratings and review counts
    - Extract review summaries or snippets
    - Handle different listing site structures
    - _Requirements: 2.8_
  

  - [x] 5.4 Add data collection error handling

    - Handle missing or unavailable data fields (set to "Not Available")
    - Implement retry logic for failed requests
    - Log parsing errors and continue with partial data
    - Handle encoding issues and malformed HTML
    - _Requirements: 2.9, 8.1, 8.2_

- [x] 6. Implement console display module





  - [x] 6.1 Create ConsoleDisplay class with rich formatting


    - Implement show_progress() method with progress bar
    - Display current gym being processed and count (e.g., "[2/10] Processing: Fitness First")
    - Use color coding for different message types
    - _Requirements: 3.1, 3.4_
  
  - [x] 6.2 Implement gym information display

    - Create show_gym_info() method to display collected data
    - Format output as readable table or card layout
    - Display all collected fields with clear labels
    - Handle missing data gracefully in display
    - _Requirements: 3.2, 3.3_
  
  - [x] 6.3 Implement summary display

    - Create show_summary() method for final statistics
    - Display total gyms found, successfully collected, and failed
    - Show export file paths
    - _Requirements: 3.4_

- [x] 7. Implement export manager module






  - [x] 7.1 Create ExportManager class

    - Set up file naming convention with postcode and timestamp
    - Create output directory if it doesn't exist
    - _Requirements: 4.4, 4.5, 5.4, 5.5_
  

  - [x] 7.2 Implement CSV export functionality

    - Create export_to_csv() method using pandas
    - Define column headers for all data fields
    - Handle list fields (amenities) by joining with semicolons
    - Use UTF-8 encoding and proper quoting
    - Return file path after successful export
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [x] 7.3 Implement PDF export functionality


    - Create export_to_pdf() method using reportlab
    - Design PDF layout with header (title, postcode, date)
    - Create sections for each gym with all fields
    - Add page numbers and footer
    - Handle multi-page content properly
    - Return file path after successful export
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [x] 7.4 Add export error handling

    - Handle file write permission errors
    - Handle disk space issues
    - Display specific error messages for each export format
    - Log export failures
    - _Requirements: 4.5, 5.5, 8.4_

- [x] 8. Implement main CLI entry point





  - [x] 8.1 Create main.py with argument parsing


    - Set up argparse for --postcode/-p argument
    - Display help message with usage instructions
    - _Requirements: 1.1, 7.1_
  

  - [x] 8.2 Implement main workflow orchestration

    - Validate postcode input
    - Initialize all components (search engine, collector, display, export)
    - Execute gym search and display count
    - Loop through each gym to collect detailed data
    - Display progress and results in console
    - Export to CSV and PDF
    - Display summary and file paths
    - _Requirements: 1.1, 1.2, 1.4, 3.1, 3.2, 3.4, 4.5, 5.5, 7.2, 7.3_
  


  - [x] 8.3 Implement comprehensive error handling

    - Wrap main workflow in try-except blocks
    - Handle validation errors with re-prompt or exit
    - Handle network errors gracefully
    - Handle export errors with specific messages
    - Ensure application terminates properly
    - _Requirements: 7.3, 8.1, 8.2, 8.3, 8.4_
  

  - [x] 8.4 Set up logging system

    - Configure logging to file with timestamp
    - Log all errors, warnings, and info messages
    - Create log file in output directory
    - _Requirements: 8.5_

- [x] 9. Create documentation and setup files





  - [x] 9.1 Create README.md with usage instructions


    - Document installation steps
    - Provide usage examples with different postcodes
    - List all dependencies
    - Include troubleshooting section
    - _Requirements: 7.1_
  

  - [x] 9.2 Create requirements.txt

    - List all Python dependencies with version constraints
    - _Requirements: 7.1_
  

  - [x] 9.3 Create example output samples

    - Generate sample CSV with mock data
    - Generate sample PDF with mock data
    - Include in documentation folder
    - _Requirements: 4.1, 5.1_

- [x] 10. Testing and validation





  - [x] 10.1 Test with real postcodes


    - Test with various UK postcodes (urban, suburban, rural)
    - Verify data accuracy against known gyms
    - Test with postcodes having no gyms
    - Test with postcodes having many gyms (>20)
    - _Requirements: 1.2, 1.5, 8.3_
  
  - [x] 10.2 Test error scenarios


    - Test with invalid postcode formats
    - Test with network disconnected
    - Test with inaccessible gym websites
    - Verify graceful error handling and logging
    - _Requirements: 1.3, 8.1, 8.2, 8.4_
  

  - [x] 10.3 Validate output files

    - Verify CSV opens correctly in Excel/Google Sheets
    - Verify PDF displays correctly with all data
    - Check file naming convention
    - Verify data completeness and accuracy
    - _Requirements: 4.1, 4.2, 4.3, 5.1, 5.2, 5.3_
