# Design Document

## Overview

The Gym Information Collector is a Python-based command-line application that scrapes gym information from publicly available web sources. The system uses a modular architecture with separate components for web scraping, data processing, console display, and export functionality. Since API keys are not available, the application will use web scraping techniques with libraries like BeautifulSoup and Selenium to gather data from search engines and gym websites.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLI Entry Point                          │
│                  (main.py)                                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Input Validator                             │
│              (validates postcode)                            │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Gym Search Engine                           │
│         (searches for gyms in postcode area)                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Data Collector                              │
│        (scrapes detailed info for each gym)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Console Display                             │
│           (shows progress and results)                       │
└──────────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Export Manager                              │
│              (CSV + PDF generation)                          │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Language**: Python 3.8+
- **Web Scraping**: 
  - `requests` - HTTP requests
  - `beautifulsoup4` - HTML parsing
  - `selenium` - Dynamic content handling (if needed)
- **Data Processing**: 
  - `pandas` - Data manipulation and CSV export
- **PDF Generation**: 
  - `reportlab` or `fpdf2` - PDF creation
- **Console Output**: 
  - `rich` or `colorama` - Formatted console output
- **Utilities**:
  - `python-dotenv` - Configuration management
  - `logging` - Error and activity logging

## Components and Interfaces

### 1. CLI Entry Point (`main.py`)

**Responsibility**: Application entry point, orchestrates the workflow

**Interface**:
```python
def main():
    """Main entry point for the application"""
    # Parse command-line arguments
    # Validate postcode
    # Execute search and collection
    # Display results
    # Export data
    # Handle errors
```

**Command-line Usage**:
```bash
python main.py --postcode "SW1A 1AA"
# or
python main.py -p "SW1A 1AA"
```

### 2. Input Validator (`validators.py`)

**Responsibility**: Validates postcode format and normalizes input

**Interface**:
```python
class PostcodeValidator:
    def validate(self, postcode: str) -> bool:
        """Validates postcode format"""
        
    def normalize(self, postcode: str) -> str:
        """Normalizes postcode to standard format"""
```

**Validation Rules**:
- Support UK postcode format (e.g., "SW1A 1AA", "M1 1AA")
- Remove extra spaces and convert to uppercase
- Return normalized format for consistent processing

### 3. Gym Search Engine (`search_engine.py`)

**Responsibility**: Searches for gyms in the specified postcode area

**Interface**:
```python
class GymSearchEngine:
    def search_gyms(self, postcode: str) -> List[Dict[str, str]]:
        """
        Searches for gyms in postcode area
        Returns list of basic gym info (name, url, address)
        """
```

**Search Strategy**:
- Use Google search with query: "gyms near {postcode}"
- Parse search results to extract gym names and URLs
- Alternative: Use Bing or DuckDuckGo as fallback
- Extract initial data: gym name, website URL, snippet address
- Implement rate limiting (2-3 seconds between requests)
- Handle pagination to get all results

### 4. Data Collector (`data_collector.py`)

**Responsibility**: Scrapes detailed information from gym websites and listings

**Interface**:
```python
class GymDataCollector:
    def collect_gym_details(self, gym_basic_info: Dict) -> GymData:
        """
        Collects comprehensive gym information
        Returns GymData object with all fields
        """
    
    def extract_from_website(self, url: str) -> Dict:
        """Extracts data from gym's own website"""
    
    def extract_from_listings(self, gym_name: str) -> Dict:
        """Extracts data from listing sites (Google, Yelp, etc.)"""
```

**Data Collection Strategy**:
- Visit gym's official website (if available)
- Extract structured data (JSON-LD, microdata)
- Parse HTML for contact info, hours, amenities
- Search for gym on review sites for ratings
- Implement retry logic for failed requests
- Use user-agent rotation to avoid blocking

### 5. Console Display (`display.py`)

**Responsibility**: Formats and displays information in the console

**Interface**:
```python
class ConsoleDisplay:
    def show_progress(self, current: int, total: int, gym_name: str):
        """Shows progress bar and current gym being processed"""
    
    def show_gym_info(self, gym_data: GymData):
        """Displays formatted gym information"""
    
    def show_summary(self, total_gyms: int, successful: int, failed: int):
        """Shows final summary"""
```

**Display Format**:
- Progress indicator: "[2/10] Processing: Fitness First..."
- Gym info: Formatted table or card layout
- Color coding: Green for success, yellow for warnings, red for errors
- Summary: Total found, successfully collected, failed

### 6. Export Manager (`export_manager.py`)

**Responsibility**: Exports collected data to CSV and PDF formats

**Interface**:
```python
class ExportManager:
    def export_to_csv(self, gym_data_list: List[GymData], postcode: str) -> str:
        """
        Exports data to CSV file
        Returns file path
        """
    
    def export_to_pdf(self, gym_data_list: List[GymData], postcode: str) -> str:
        """
        Exports data to PDF file
        Returns file path
        """
```

**File Naming Convention**:
- CSV: `gym_data_{postcode}_{timestamp}.csv`
- PDF: `gym_data_{postcode}_{timestamp}.pdf`
- Timestamp format: `YYYYMMDD_HHMMSS`

**CSV Structure**:
- Columns: Name, Address, Phone, Website, Hours, Amenities, Pricing, Rating, Reviews
- UTF-8 encoding
- Comma-separated with quoted fields

**PDF Structure**:
- Header: Title, postcode, generation date
- Each gym: Separate section with all fields
- Footer: Page numbers, total gyms

## Data Models

### GymData Class

```python
@dataclass
class GymData:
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
    
    def to_dict(self) -> Dict:
        """Converts to dictionary for export"""
    
    def is_complete(self) -> bool:
        """Checks if essential fields are populated"""
```

### SearchResult Class

```python
@dataclass
class SearchResult:
    gym_name: str
    url: str
    snippet: str
    source: str  # 'google', 'bing', etc.
```

### Configuration Class

```python
@dataclass
class Config:
    request_delay: float = 2.0  # seconds between requests
    max_retries: int = 3
    timeout: int = 10  # request timeout
    user_agents: List[str] = field(default_factory=list)
    output_directory: str = "./output"
    log_level: str = "INFO"
```

## Error Handling

### Error Categories

1. **Network Errors**
   - Connection timeout
   - DNS resolution failure
   - HTTP errors (404, 503, etc.)
   - **Handling**: Retry with exponential backoff, log error, continue with next gym

2. **Parsing Errors**
   - Invalid HTML structure
   - Missing expected elements
   - Encoding issues
   - **Handling**: Log warning, mark fields as "Not Available", continue

3. **Validation Errors**
   - Invalid postcode format
   - Empty search results
   - **Handling**: Display error message, prompt for re-entry or exit

4. **Export Errors**
   - File write permission denied
   - Disk space full
   - **Handling**: Display specific error, attempt alternative location

### Logging Strategy

- **Log File**: `gym_collector_{timestamp}.log`
- **Log Levels**:
  - INFO: Progress updates, successful operations
  - WARNING: Partial data collection, retries
  - ERROR: Failed requests, export failures
  - DEBUG: Detailed scraping information (optional)

### Graceful Degradation

- If gym website is inaccessible, try listing sites
- If no pricing found, mark as "Contact for pricing"
- If hours not available, mark as "Check website"
- Continue processing even if individual gyms fail

## Testing Strategy

### Unit Tests

- **Input Validation**: Test postcode validation with valid/invalid formats
- **Data Parsing**: Test HTML parsing with mock HTML samples
- **Data Models**: Test GymData serialization and validation
- **Export Functions**: Test CSV and PDF generation with sample data

### Integration Tests

- **Search Flow**: Test complete search with mock HTTP responses
- **Data Collection**: Test scraping with saved HTML pages
- **Export Flow**: Test end-to-end export with sample data

### Manual Testing

- **Real Postcodes**: Test with various UK postcodes
- **Edge Cases**: Test with postcodes having no gyms, many gyms
- **Output Validation**: Manually verify CSV and PDF content
- **Error Scenarios**: Test with network disconnected, invalid URLs

## Performance Considerations

### Rate Limiting

- Implement 2-3 second delays between requests
- Use exponential backoff for retries
- Respect robots.txt where applicable

### Optimization

- Parallel processing: Consider using threading for multiple gym data collection (with rate limiting)
- Caching: Cache search results to avoid re-scraping during development
- Timeout: Set reasonable timeouts (10 seconds) to avoid hanging

### Scalability

- For large numbers of gyms (>50), implement progress saving
- Consider batch processing for very large datasets
- Memory management: Process gyms one at a time, don't load all in memory

## Security Considerations

- **User-Agent**: Use realistic user-agent strings
- **No Credentials**: No API keys or passwords stored
- **Data Privacy**: Only collect publicly available information
- **Legal Compliance**: Respect website terms of service and robots.txt
- **Input Sanitization**: Validate and sanitize postcode input

## Deployment

### Requirements File

```
requests>=2.31.0
beautifulsoup4>=4.12.0
pandas>=2.0.0
reportlab>=4.0.0
rich>=13.0.0
selenium>=4.15.0  # optional, for dynamic content
python-dotenv>=1.0.0
```

### Installation Steps

1. Clone repository
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment
4. Install dependencies: `pip install -r requirements.txt`
5. Run script: `python main.py --postcode "SW1A 1AA"`

### Configuration

- Optional `.env` file for custom settings
- Command-line arguments for postcode input
- Default output directory: `./output`

## Future Enhancements

- Support for multiple countries/postcode formats
- GUI interface option
- Database storage for historical data
- Comparison features between gyms
- Map visualization of gym locations
- Email report delivery
- Scheduled automated runs
