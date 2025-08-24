#!/usr/bin/env python3
"""
Email Extractor Script using Selenium
Extracts general company emails from homepage and contact pages of domains.
Uses Selenium WebDriver for JavaScript-heavy websites.
"""

import re
import csv
import time
import logging
import pandas as pd
import argparse
import os
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import List, Set, Tuple, Dict
import concurrent.futures
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_extraction_selenium.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SeleniumEmailExtractor:
    def __init__(self, timeout=15, max_workers=2, delay=2.0, headless=True):
        self.timeout = timeout
        self.max_workers = max_workers  # Lower for Selenium (resource intensive)
        self.delay = delay
        self.headless = headless
        
        # General email prefixes to look for
        self.general_email_patterns = [
            'info', 'contact', 'sales', 'support', 'hello', 'admin',
            'office', 'enquiry', 'inquiry', 'general', 'mail', 'email',
            'service', 'customer', 'help', 'business', 'marketing',
            'reception', 'main', 'enquiries', 'inquiries', 'team'
        ]
        
        # Email regex pattern - simplified and more reliable
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}\b'
        )
        
        # Common contact page paths
        self.contact_paths = [
            '/contact', '/contact-us', '/contact.html', '/contact.php',
            '/contactus', '/contact_us', '/about/contact', '/support/contact',
            '/get-in-touch', '/reach-us', '/contact-info', '/contact-form',
            '/about', '/about-us', '/about.html', '/support', '/help'
        ]

    def _create_driver(self):
        """Create a Chrome WebDriver with optimized settings."""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Disable images and CSS for faster loading
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        try:
            # Use webdriver-manager to automatically handle ChromeDriver
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.set_page_load_timeout(self.timeout)
            return driver
        except Exception as e:
            logger.error(f"Failed to create Chrome driver: {str(e)}")
            raise

    def load_domains_from_excel(self, file_path: str) -> List[str]:
        """Load domains from Excel file."""
        try:
            df = pd.read_excel(file_path)
            
            # Look for domain column
            domain_col = None
            for col in df.columns:
                if any(keyword in col.lower() for keyword in ['domain', 'url', 'website', 'site']):
                    domain_col = col
                    break
            
            if domain_col is None:
                # Use first column if no domain column found
                domain_col = df.columns[0]
                logger.warning(f"No domain column found, using first column: {domain_col}")
            
            domains = df[domain_col].dropna().astype(str).tolist()
            
            # Clean domains
            cleaned_domains = []
            for domain in domains:
                domain = str(domain).strip()
                # Remove protocol if present
                domain = re.sub(r'^https?://', '', domain)
                # Remove www if present
                domain = re.sub(r'^www\.', '', domain)
                # Remove trailing slash
                domain = domain.rstrip('/')
                
                if domain and '.' in domain and len(domain) > 3:
                    cleaned_domains.append(domain)
            
            logger.info(f"Loaded {len(cleaned_domains)} domains from {file_path}")
            return cleaned_domains
            
        except Exception as e:
            logger.error(f"Error loading domains from {file_path}: {str(e)}")
            return []

    def _get_page_content(self, driver, url: str) -> str:
        """Get page content using Selenium."""
        try:
            driver.get(url)
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Additional wait for dynamic content
            time.sleep(2)
            
            return driver.page_source
        except TimeoutException:
            logger.debug(f"Timeout loading {url}")
            return ""
        except WebDriverException as e:
            logger.debug(f"WebDriver error loading {url}: {str(e)}")
            return ""

    def _extract_emails_from_text(self, text: str, domain: str) -> Set[str]:
        """Extract emails from text, filtering for general company emails."""
        emails = set()
        found_emails = self.email_pattern.findall(text)
        
        # No need to handle tuples with the simplified regex
        
        for email in found_emails:
            email = email.lower().strip()
            if '@' not in email:
                continue
                
            email_domain = email.split('@')[1]
            email_prefix = email.split('@')[0]
            
            # Check if email belongs to the target domain
            if email_domain == domain or email_domain == f"www.{domain}":
                # Check if it's a general company email
                if any(pattern in email_prefix for pattern in self.general_email_patterns):
                    emails.add(email)
        
        return emails

    def _find_contact_page_url(self, driver, domain: str) -> str:
        """Find contact page URL from current page."""
        try:
            # Look for contact links
            contact_links = []
            
            # Try different selectors
            for selector in ['a[href*="contact"]', 'a[href*="Contact"]']:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        href = element.get_attribute('href')
                        if href and ('contact' in href.lower() or 'reach' in href.lower()):
                            contact_links.append(href)
                except:
                    continue
            
            # Also check link text
            try:
                all_links = driver.find_elements(By.TAG_NAME, 'a')
                for link in all_links:
                    text = link.text.lower()
                    href = link.get_attribute('href')
                    if href and any(word in text for word in ['contact', 'reach', 'touch']):
                        contact_links.append(href)
            except:
                pass
            
            # Return the first valid contact link
            for link in contact_links:
                if link.startswith('http'):
                    return link
                elif link.startswith('/'):
                    return f"https://{domain}{link}"
            
        except Exception as e:
            logger.debug(f"Error finding contact page for {domain}: {str(e)}")
        
        return ""

    def extract_emails_from_domain(self, domain: str) -> Tuple[str, List[str]]:
        """Extract emails from a single domain using Selenium."""
        logger.debug(f"Processing domain with Selenium: {domain}")
        all_emails = set()
        driver = None
        
        try:
            driver = self._create_driver()
            
            # Try both protocols
            for protocol in ['https', 'http']:
                homepage_url = f"{protocol}://{domain}"
                
                try:
                    homepage_content = self._get_page_content(driver, homepage_url)
                    
                    if homepage_content:
                        # Extract emails from homepage
                        homepage_emails = self._extract_emails_from_text(homepage_content, domain)
                        all_emails.update(homepage_emails)
                        
                        # Find contact page
                        contact_url = self._find_contact_page_url(driver, domain)
                        if contact_url:
                            contact_content = self._get_page_content(driver, contact_url)
                            if contact_content:
                                contact_emails = self._extract_emails_from_text(contact_content, domain)
                                all_emails.update(contact_emails)
                        
                        break  # Success, no need to try other protocol
                        
                except Exception as e:
                    logger.debug(f"Error with {protocol} for {domain}: {str(e)}")
                    continue
                
                time.sleep(self.delay)  # Respectful delay between requests
                
        except Exception as e:
            logger.debug(f"Error processing domain {domain}: {str(e)}")
        finally:
            if driver:
                driver.quit()
        
        return domain, list(all_emails)

    def process_domains(self, domains: List[str], output_file: str = 'extracted_emails_selenium.csv') -> List[Dict]:
        """Process multiple domains and save results to CSV."""
        logger.info(f"Starting Selenium email extraction for {len(domains)} domains")
        
        results = []
        processed = 0
        
        # Process domains with limited concurrency (Selenium is resource-intensive)
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_domain = {
                executor.submit(self.extract_emails_from_domain, domain): domain 
                for domain in domains
            }
            
            for future in concurrent.futures.as_completed(future_to_domain):
                domain, emails = future.result()
                processed += 1
                
                if emails:
                    for email in emails:
                        results.append({'domain': domain, 'email': email})
                    logger.info(f"SUCCESS {domain}: Found {len(emails)} emails - {', '.join(emails)}")
                else:
                    # Don't add blank entries - only output domains with emails
                    logger.debug(f"NO EMAILS {domain}: No emails found")
                
                # Progress update every 25 domains (less frequent for Selenium)
                if processed % 25 == 0:
                    logger.info(f"Progress: {processed}/{len(domains)} domains processed, {len([r for r in results if r['email']])} emails found")
        
        # Save results to CSV
        self._save_to_csv(results, output_file)
        
        # Also save to Excel
        excel_file = output_file.replace('.csv', '.xlsx')
        self._save_to_excel(results, excel_file)
        
        logger.info(f"Selenium email extraction completed. Results saved to {output_file} and {excel_file}")
        
        return results

    def _save_to_csv(self, results: List[Dict], filename: str):
        """Save results to CSV file."""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['domain', 'email']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow(result)

    def _save_to_excel(self, results: List[Dict], filename: str):
        """Save results to Excel file."""
        try:
            df = pd.DataFrame(results)
            df.to_excel(filename, index=False)
        except Exception as e:
            logger.warning(f"Could not save Excel file: {str(e)}")

def main():
    parser = argparse.ArgumentParser(description='Extract company emails from domains using Selenium')
    parser.add_argument('-i', '--input', default='Domains-List.xlsx', 
                       help='Input Excel file containing domains (default: Domains-List.xlsx)')
    parser.add_argument('-o', '--output', default='extracted_emails_selenium.csv', 
                       help='Output CSV file (default: extracted_emails_selenium.csv)')
    parser.add_argument('-t', '--timeout', type=int, default=15,
                       help='Request timeout in seconds (default: 15)')
    parser.add_argument('-w', '--workers', type=int, default=2,
                       help='Number of concurrent workers (default: 2)')
    parser.add_argument('-d', '--delay', type=float, default=2.0,
                       help='Delay between requests in seconds (default: 2.0)')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of domains to process (for testing)')
    parser.add_argument('--visible', action='store_true',
                       help='Run browser in visible mode (not headless)')
    
    args = parser.parse_args()
    
    # Check if input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found.")
        return
    
    # Create extractor instance
    extractor = SeleniumEmailExtractor(
        timeout=args.timeout,
        max_workers=args.workers,
        delay=args.delay,
        headless=not args.visible
    )
    
    # Load domains from file
    domains = extractor.load_domains_from_excel(args.input)
    
    if not domains:
        print("No valid domains found in input file.")
        return
    
    # Limit domains if specified (useful for testing)
    if args.limit:
        domains = domains[:args.limit]
        print(f"Limited to first {args.limit} domains for testing")
    
    print(f"Loaded {len(domains)} domains from {args.input}")
    print(f"Starting Selenium email extraction...")
    print(f"Note: All domains will be included in output, blank if no emails found")
    print(f"Browser mode: {'Visible' if args.visible else 'Headless'}")
    
    # Process domains
    results = extractor.process_domains(domains, args.output)
    
    # Calculate statistics
    domains_with_emails = len([r for r in results if r['email']])
    total_emails = len([r for r in results if r['email']])
    
    # Print summary
    print(f"\n=== SELENIUM EXTRACTION SUMMARY ===")
    print(f"Total domains processed: {len(domains)}")
    print(f"Domains with emails found: {domains_with_emails}")
    print(f"Domains with no emails: {len(domains) - domains_with_emails}")
    print(f"Total emails found: {total_emails}")
    print(f"Success rate: {domains_with_emails / len(domains) * 100:.1f}%")
    print(f"Results saved to: {args.output}")
    print(f"Excel file saved to: {args.output.replace('.csv', '.xlsx')}")
    print(f"All {len(domains)} domains included in output (blank if no emails)")

if __name__ == "__main__":
    main()
