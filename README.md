# Kerala SEC Voters List Scraper

A comprehensive web scraping solution for extracting voter data from the Kerala State Election Commission (SEC) website.

## Features

- **Hierarchical Data Extraction**: Automatically navigates through District → Local Body → Ward → Polling Station hierarchy
- **Pagination Support**: Handles multi-page results automatically
- **Progress Tracking**: Saves progress after each district to prevent data loss
- **Robust Error Handling**: Retry mechanisms and graceful error recovery
- **Multiple Output Formats**: CSV and JSON export options
- **Comprehensive Logging**: Detailed logs for debugging and monitoring
- **Anti-blocking Measures**: Configurable delays and user agent rotation

## Prerequisites

- Python 3.8 or higher
- Chrome browser installed
- Internet connection

## Installation

1. **Clone or download the project files**

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation**:
   ```bash
   python test_scraper.py
   ```

## Quick Start

### 1. Test the Scraper
First, run the test script to ensure everything works:
```bash
python test_scraper.py
```

### 2. Run Full Scraping
```bash
python kerala_voters_scraper.py
```

### 3. Custom Configuration
Edit `config.py` to customize settings:
```python
# Set headless mode for background operation
HEADLESS_MODE = True

# Adjust delays to avoid overwhelming the server
DELAY_BETWEEN_REQUESTS = 3.0

# Start from a specific district
TEST_DISTRICT = "Thiruvananthapuram"
```

## Configuration Options

### Scraper Settings
- `HEADLESS_MODE`: Run browser in background (True/False)
- `DELAY_BETWEEN_REQUESTS`: Delay between requests in seconds
- `TIMEOUT`: Element wait timeout in seconds

### Browser Settings
- `BROWSER_WINDOW_SIZE`: Browser window dimensions
- `USER_AGENT`: Custom user agent string

### Output Settings
- `OUTPUT_FILENAME`: Name of the output CSV file
- `JSON_BACKUP`: Create JSON backup (True/False)
- `ENCODING`: File encoding (default: utf-8)

### Progress Tracking
- `SAVE_PROGRESS_AFTER_DISTRICT`: Save progress after each district
- `PROGRESS_FILENAME_PATTERN`: Pattern for progress file names

## Usage Examples

### Basic Usage
```python
from kerala_voters_scraper import KeralaVotersScraper

# Initialize scraper
scraper = KeralaVotersScraper(headless=False, delay=2.0)
scraper.setup_driver()

# Scrape all data
scraper.scrape_all_data()

# Save results
scraper.save_final_data("my_voters_data.csv")
scraper.close()
```

### Scrape Specific District
```python
# Start from a specific district
scraper.scrape_all_data(start_district="Thiruvananthapuram")
```

### Test Mode
```python
# Test with a single polling station
scraper = KeralaVotersScraper(headless=False, delay=1.0)
scraper.setup_driver()
scraper.navigate_to_page()

# Test specific path
voters = scraper.scrape_polling_station(
    "Thiruvananthapuram", "Thiruvananthapuram Corporation", 
    "Ward 1", "Polling Station 1"
)
```

## Output Data Structure

The scraper extracts the following fields for each voter:

| Field | Description |
|-------|-------------|
| `district` | District name |
| `local_body` | Local body name |
| `ward` | Ward number/name |
| `polling_station` | Polling station name |
| `serial_no` | Serial number in the list |
| `name` | Voter's name |
| `guardian_name` | Guardian's name |
| `old_ward_no` | Old ward number or house number |
| `house_name` | House name |
| `gender` | Gender (M/F) |
| `id_card_no` | ID card number |

## File Structure

```
kerala-voters-scraper/
├── kerala_voters_scraper.py    # Main scraper script
├── test_scraper.py             # Test script
├── config.py                   # Configuration file
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── scraper.log                 # Log file (generated)
├── test_scraper.log           # Test log file (generated)
└── output/                     # Output directory (generated)
    ├── kerala_voters_data.csv  # Main output file
    ├── kerala_voters_data.json # JSON backup
    └── progress_*.csv          # Progress files
```

## Troubleshooting

### Common Issues

1. **Chrome Driver Issues**
   ```
   Error: ChromeDriver not found
   ```
   **Solution**: The script automatically downloads ChromeDriver. Ensure Chrome browser is installed.

2. **Page Not Loading**
   ```
   Error: Failed to navigate to page
   ```
   **Solution**: Check internet connection and verify the URL is accessible.

3. **Dropdown Elements Not Found**
   ```
   Error: Failed to get options from district
   ```
   **Solution**: The website structure may have changed. Update dropdown IDs in `config.py`.

4. **No Data Extracted**
   ```
   Warning: No voter data extracted
   ```
   **Solution**: 
   - Check if the website requires authentication
   - Verify table selectors in `config.py`
   - Run in non-headless mode to see what's happening

### Debug Mode

Enable debug logging by modifying the logging level in the script:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Manual Inspection

If the scraper fails, manually inspect the website:
1. Open the target URL in Chrome
2. Open Developer Tools (F12)
3. Check the Network tab for AJAX requests
4. Inspect dropdown elements for correct IDs
5. Verify table structure

## Performance Optimization

### For Large-Scale Scraping

1. **Increase Delays**: Set `DELAY_BETWEEN_REQUESTS = 3.0` or higher
2. **Use Headless Mode**: Set `HEADLESS_MODE = True`
3. **Resume from Checkpoint**: Use `start_district` parameter
4. **Monitor Resources**: Check memory usage for long-running scrapes

### Memory Management

- Progress files are saved after each district
- Data is stored in memory during scraping
- Consider processing data in chunks for very large datasets

## Legal and Ethical Considerations

- **Respect Robots.txt**: Check the website's robots.txt file
- **Rate Limiting**: Use appropriate delays to avoid overwhelming the server
- **Terms of Service**: Ensure compliance with the website's terms of service
- **Data Usage**: Use extracted data responsibly and in accordance with applicable laws

## Support

### Logs
- Check `scraper.log` for detailed execution logs
- Check `test_scraper.log` for test execution logs

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `WebDriverException` | Browser/driver issue | Reinstall Chrome or update ChromeDriver |
| `TimeoutException` | Page loading slowly | Increase timeout in config |
| `NoSuchElementException` | Page structure changed | Update selectors in config |
| `StaleElementReferenceException` | Dynamic content | Increase delays between actions |

## Contributing

1. Test your changes with `test_scraper.py`
2. Update documentation for any new features
3. Follow the existing code style
4. Add appropriate error handling

## License

This project is for educational and research purposes. Please ensure compliance with applicable laws and website terms of service.

## Disclaimer

This scraper is provided as-is. Users are responsible for ensuring compliance with website terms of service and applicable laws. The authors are not responsible for any misuse of this tool. 