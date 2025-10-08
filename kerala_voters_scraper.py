import time
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from tqdm import tqdm

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class VoterData:
    """Data class to store voter information"""
    district: str
    local_body: str
    ward: str
    polling_station: str
    serial_no: str
    name: str
    guardian_name: str
    old_ward_no: str
    house_name: str
    gender: str
    id_card_no: str

class KeralaVotersScraper:
    """Main scraper class for Kerala SEC voters list"""
    # Centralized dropdown IDs
    DROPDOWN_IDS = {
        'district': 'view_voters_list_district',
        'local_body': 'view_voters_list_localBody',
        'ward': 'view_voters_list_ward',
        'polling_station': 'view_voters_list_pollingStation',
        'language': 'view_voters_list_language',
    }
    
    def __init__(self, headless: bool = False, delay: float = 2.0):
        self.url = "https://sec.kerala.gov.in/public/voters/list"
        self.headless = headless
        self.delay = delay
        self.driver = None
        self.wait = None
        self.data: List[VoterData] = []
        
    def setup_driver(self):
        """Initialize Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            # service = Service(ChromeDriverManager().install())
            service = Service(r"E:\scraping\chromedriver-win64\chromedriver.exe")
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 20)
            
            logger.info("WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def navigate_to_page(self):
        """Navigate to the target page"""
        try:
            logger.info(f"Navigating to {self.url}")
            self.driver.get(self.url)
            
            # Wait for page to load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(3)
            
            logger.info("Page loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to navigate to page: {e}")
            raise
    
    def get_dropdown_options(self, dropdown_key: str) -> List[str]:
        """Get all options from a dropdown by logical key (e.g., 'district')"""
        dropdown_id = self.DROPDOWN_IDS[dropdown_key]
        try:
            dropdown = self.wait.until(
                EC.presence_of_element_located((By.ID, dropdown_id))
            )
            select = Select(dropdown)
            options = [option.text.strip() for option in select.options if option.text.strip()]
            # Remove default/placeholder options
            options = [opt for opt in options if opt not in ['Select', '--Select--', '']]
            logger.debug(f"Found {len(options)} options in {dropdown_id}")
            return options
        except Exception as e:
            logger.error(f"Failed to get options from {dropdown_id}: {e}")
            # Save page source for debugging
            if self.driver:
                debug_file = f"debug_{dropdown_id}_not_found.html"
                try:
                    with open(debug_file, 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                    logger.error(f"Saved current page source to {debug_file} for debugging.")
                except Exception as file_e:
                    logger.error(f"Failed to save debug page source: {file_e}")
            raise
    
    def select_dropdown_option(self, dropdown_key: str, option_text: str):
        """Select an option from dropdown by logical key (e.g., 'district')"""
        dropdown_id = self.DROPDOWN_IDS[dropdown_key]
        try:
            dropdown = self.wait.until(
                EC.element_to_be_clickable((By.ID, dropdown_id))
            )
            select = Select(dropdown)
            select.select_by_visible_text(option_text)
            # Wait for any AJAX calls to complete
            time.sleep(self.delay)
            logger.debug(f"Selected '{option_text}' from {dropdown_id}")
        except Exception as e:
            logger.error(f"Failed to select '{option_text}' from {dropdown_id}: {e}")
            raise
    
    def wait_for_table_load(self) -> bool:
        """Wait for the results table to load"""
        try:
            # Wait for table to appear
            table = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "table.table, .table-responsive table"))
            )
            
            # Wait for rows to load
            rows = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "table tbody tr"))
            )
            
            if len(rows) > 0:
                logger.debug(f"Table loaded with {len(rows)} rows")
                return True
            else:
                logger.warning("Table loaded but no data rows found")
                return False
                
        except TimeoutException:
            logger.warning("Table did not load within timeout")
            return False
        except Exception as e:
            logger.error(f"Error waiting for table: {e}")
            return False
    
    def extract_table_data(self, district: str, local_body: str, ward: str, polling_station: str) -> List[VoterData]:
        """Extract data from the current table"""
        voters = []
        
        try:
            # Get table HTML
            table = self.driver.find_element(By.CSS_SELECTOR, "table.table, .table-responsive table")
            soup = BeautifulSoup(table.get_attribute('outerHTML'), 'html.parser')
            
            # Find all rows
            rows = soup.find_all('tr')
            
            for row in rows[1:]:  # Skip header row
                cells = row.find_all(['td', 'th'])
                
                if len(cells) >= 7:  # Ensure we have enough columns
                    try:
                        voter = VoterData(
                            district=district,
                            local_body=local_body,
                            ward=ward,
                            polling_station=polling_station,
                            serial_no=cells[0].get_text(strip=True) if len(cells) > 0 else "",
                            name=cells[1].get_text(strip=True) if len(cells) > 1 else "",
                            guardian_name=cells[2].get_text(strip=True) if len(cells) > 2 else "",
                            old_ward_no=cells[3].get_text(strip=True) if len(cells) > 3 else "",
                            house_name=cells[4].get_text(strip=True) if len(cells) > 4 else "",
                            gender=cells[5].get_text(strip=True) if len(cells) > 5 else "",
                            id_card_no=cells[6].get_text(strip=True) if len(cells) > 6 else ""
                        )
                        voters.append(voter)
                        
                    except Exception as e:
                        logger.warning(f"Failed to parse row: {e}")
                        continue
            
            logger.info(f"Extracted {len(voters)} voter records")
            return voters
            
        except Exception as e:
            logger.error(f"Failed to extract table data: {e}")
            return []
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")
    
    def handle_pagination(self, district: str, local_body: str, ward: str, polling_station: str) -> List[VoterData]:
        """Handle pagination if present"""
        all_voters = []
        page_num = 1
        
        while True:
            logger.info(f"Processing page {page_num}")
            
            # Wait for table to load
            if not self.wait_for_table_load():
                break
            
            # Extract data from current page
            page_voters = self.extract_table_data(district, local_body, ward, polling_station)
            all_voters.extend(page_voters)
            
            # Check for next page
            try:
                next_button = self.driver.find_element(By.CSS_SELECTOR, 
                    "a[aria-label='Next'], .pagination .next a, button:contains('Next')")
                
                if 'disabled' in next_button.get_attribute('class') or not next_button.is_enabled():
                    logger.info("Reached last page")
                    break
                
                next_button.click()
                time.sleep(self.delay)
                page_num += 1
                
            except NoSuchElementException:
                logger.info("No pagination found or reached last page")
                break
            except Exception as e:
                logger.warning(f"Error handling pagination: {e}")
                break
        
        return all_voters
    
    def scrape_polling_station(self, district: str, local_body: str, ward: str, polling_station: str) -> List[VoterData]:
        """Scrape data for a specific polling station"""
        try:
            logger.info(f"Scraping: {district} > {local_body} > {ward} > {polling_station}")
            
            # Select polling station
            self.select_dropdown_option("polling_station", polling_station)
            
            # Look for search/view button if needed
            try:
                search_button = self.driver.find_element(By.CSS_SELECTOR, 
                    "button[type='submit'], input[type='submit'], .btn-primary")
                search_button.click()
                time.sleep(self.delay)
            except NoSuchElementException:
                logger.debug("No search button found, proceeding with dropdown selection")
            
            # Handle pagination and extract all data
            voters = self.handle_pagination(district, local_body, ward, polling_station)
            
            return voters
            
        except Exception as e:
            logger.error(f"Failed to scrape polling station {polling_station}: {e}")
            return []
    
    def scrape_ward(self, district: str, local_body: str, ward: str) -> List[VoterData]:
        """Scrape data for a specific ward"""
        ward_voters = []
        
        try:
            logger.info(f"Processing ward: {ward}")
            
            # Select ward
            self.select_dropdown_option("ward", ward)
            
            # Get polling stations for this ward
            polling_stations = self.get_dropdown_options("polling_station")
            
            for polling_station in polling_stations:
                station_voters = self.scrape_polling_station(district, local_body, ward, polling_station)
                ward_voters.extend(station_voters)
                
                # Add delay between polling stations
                time.sleep(self.delay)
            
            return ward_voters
            
        except Exception as e:
            logger.error(f"Failed to scrape ward {ward}: {e}")
            return []
    
    def scrape_local_body(self, district: str, local_body: str) -> List[VoterData]:
        """Scrape data for a specific local body"""
        local_body_voters = []
        
        try:
            logger.info(f"Processing local body: {local_body}")
            
            # Select local body
            self.select_dropdown_option("local_body", local_body)
            
            # Get wards for this local body
            wards = self.get_dropdown_options("ward")
            
            for ward in wards:
                ward_voters = self.scrape_ward(district, local_body, ward)
                local_body_voters.extend(ward_voters)
                
                # Add delay between wards
                time.sleep(self.delay)
            
            return local_body_voters
            
        except Exception as e:
            logger.error(f"Failed to scrape local body {local_body}: {e}")
            return []
    
    def scrape_district(self, district: str) -> List[VoterData]:
        """Scrape data for a specific district"""
        district_voters = []
        try:
            logger.info(f"Processing district: {district}")
            # Select district
            self.select_dropdown_option('district', district)
            # Get local bodies for this district
            local_bodies = self.get_dropdown_options('local_body')
            for local_body in local_bodies:
                local_body_voters = self.scrape_local_body(district, local_body)
                district_voters.extend(local_body_voters)
                # Add delay between local bodies
                time.sleep(self.delay)
            return district_voters
        except Exception as e:
            logger.error(f"Failed to scrape district {district}: {e}")
            return []
    
    def scrape_all_data(self, start_district: Optional[str] = None) -> List[VoterData]:
        """Scrape only the currently visible table after manual search and save to CSV, using BeautifulSoup for accuracy."""
        import csv
        from bs4 import BeautifulSoup
        try:
            self.navigate_to_page()
            logger.info("Page loaded. You may now solve the captcha, select dropdowns, and click the search button in the browser.")
            input("When the data table is visible and you are ready for the script to scrape, press Enter here...")

            # Save current HTML source for debugging/analysis
            html_source = self.driver.page_source
            with open('last_search.html', 'w', encoding='utf-8') as f:
                f.write(html_source)
            logger.info("Saved current page source to last_search.html")

            # Prepare CSV file
            csv_filename = "voters_data.csv"
            csv_header = [
                "District", "Local Body", "Ward", "Polling Station", "Serial No", "Name", "Guardian's Name", "OldWard No/ House No.", "House Name", "Gender / Age", "ID Card No."
            ]
            with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(csv_header)

            # Parse the HTML using BeautifulSoup
            soup = BeautifulSoup(html_source, 'html.parser')
            
            # Extract summary information from the first table
            summary_table = soup.find('table', style='margin: 0 auto;')
            district = local_body = ward = polling_station = ""
            if summary_table:
                rows = summary_table.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    for i, cell in enumerate(cells):
                        text = cell.get_text(strip=True)
                        if 'DISTRICT:' in text and i + 1 < len(cells):
                            district = cells[i + 1].get_text(strip=True)
                        elif 'LOCAL BODY:' in text and i + 1 < len(cells):
                            local_body = cells[i + 1].get_text(strip=True)
                        elif 'WARD:' in text and i + 1 < len(cells):
                            ward = cells[i + 1].get_text(strip=True)
                        elif 'POLLING STATION:' in text and i + 1 < len(cells):
                            polling_station = cells[i + 1].get_text(strip=True)
            
            # Extract voter data from the main table
            main_table = soup.find('table', class_='table table-hover table-sm table-bordered')
            if not main_table:
                logger.error("No main voter data table found in the page source.")
                return []
            
            rows = main_table.find('tbody', class_='voters-list').find_all('tr')
            for row in rows:
                cols = row.find_all(['td', 'th'])
                if len(cols) < 7:
                    continue  # Skip incomplete rows
                
                serial_no = cols[0].get_text(strip=True)
                name = cols[1].get_text(strip=True)
                guardian_name = cols[2].get_text(strip=True)
                oldward_house = cols[3].get_text(strip=True)
                house_name = cols[4].get_text(strip=True)
                gender_age = cols[5].get_text(strip=True)
                id_card = cols[6].get_text(strip=True)
                
                # Write to CSV with all context
                with open(csv_filename, 'a', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow([
                        district, local_body, ward, polling_station, serial_no, name, guardian_name, oldward_house, house_name, gender_age, id_card
                    ])
            
            logger.info(f"Scraping completed. Data saved to {csv_filename}")
            logger.info(f"Summary: District: {district}, Local Body: {local_body}, Ward: {ward}, Polling Station: {polling_station}")
        except Exception as e:
            logger.error(f"Scraping failed: {e}")
            raise
    
    def save_progress(self, filename: str):
        """Save current progress to CSV"""
        try:
            if self.data:
                df = pd.DataFrame([vars(voter) for voter in self.data])
                df.to_csv(filename, index=False, encoding='utf-8')
                logger.info(f"Progress saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save progress: {e}")
    
    def save_final_data(self, filename: str = "kerala_voters_data.csv"):
        """Save final data to CSV"""
        try:
            if self.data:
                df = pd.DataFrame([vars(voter) for voter in self.data])
                df.to_csv(filename, index=False, encoding='utf-8')
                logger.info(f"Final data saved to {filename}")
                
                # Also save as JSON for backup
                json_filename = filename.replace('.csv', '.json')
                with open(json_filename, 'w', encoding='utf-8') as f:
                    json.dump([vars(voter) for voter in self.data], f, indent=2, ensure_ascii=False)
                logger.info(f"Data also saved as JSON to {json_filename}")
            else:
                logger.warning("No data to save")
                
        except Exception as e:
            logger.error(f"Failed to save final data: {e}")

def main():
    """Main function to run the scraper"""
    scraper = None
    
    try:
        # Initialize scraper
        scraper = KeralaVotersScraper(headless=False, delay=2.0)
        scraper.setup_driver()
        
        # Start scraping (you can specify a starting district)
        # scraper.scrape_all_data(start_district="Thiruvananthapuram")
        scraper.scrape_all_data()
        
        # Save final data
        scraper.save_final_data()
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        if scraper:
            scraper.save_progress("interrupted_progress.csv")
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        if scraper:
            scraper.save_progress("error_progress.csv")
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    main() 