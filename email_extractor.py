#!/usr/bin/env python3
"""
Email Extractor Script
Extracts general company emails from homepage and contact pages of domains.
Reads domains from Excel file and outputs results in CSV/Excel format.
"""

import requests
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
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmailExtractor:
    def __init__(self, timeout=15, max_workers=5, delay=1.0):
        self.timeout = timeout
        self.max_workers = max_workers
        self.delay = delay
        self.session = self._create_session()
        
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

    def _create_session(self):
        """Create a requests session with retry strategy and proper headers."""
        session = requests.Session()

        # Retry strategy
        retry_strategy = Retry(
            total=2,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        # Set headers to mimic a real browser
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

        # Disable SSL verification to handle problematic certificates
        session.verify = False

        # Suppress SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        return session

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

    def _get_page_content(self, url: str) -> str:
        """Fetch page content with error handling."""
        try:
            response = self.session.get(url, timeout=self.timeout, verify=False)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logger.debug(f"Failed to fetch {url}: {str(e)}")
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

    def _find_contact_page_url(self, domain: str, homepage_content: str) -> str:
        """Find contact page URL from homepage links or try common paths."""
        try:
            soup = BeautifulSoup(homepage_content, 'html.parser')
            
            # Look for contact links in the homepage
            for link in soup.find_all('a', href=True):
                href = link.get('href', '').lower()
                link_text = link.get_text().lower()
                
                if any(contact_word in href or contact_word in link_text 
                       for contact_word in ['contact', 'reach', 'touch', 'about']):
                    if href.startswith('http'):
                        return href
                    elif href.startswith('/'):
                        return f"https://{domain}{href}"
                    else:
                        return f"https://{domain}/{href}"
            
            # Try common contact page paths
            for path in self.contact_paths:
                contact_url = f"https://{domain}{path}"
                try:
                    response = self.session.head(contact_url, timeout=5, verify=False)
                    if response.status_code == 200:
                        return contact_url
                except:
                    continue
                    
        except Exception as e:
            logger.debug(f"Error finding contact page for {domain}: {str(e)}")
        
        return ""

    def extract_emails_from_domain(self, domain: str) -> Tuple[str, List[str]]:
        """Extract emails from a single domain's homepage and contact page."""
        logger.debug(f"Processing domain: {domain}")
        all_emails = set()
        
        try:
            # Try both https and http for homepage
            for protocol in ['https', 'http']:
                homepage_url = f"{protocol}://{domain}"
                homepage_content = self._get_page_content(homepage_url)
                
                if homepage_content:
                    # Extract emails from homepage
                    homepage_emails = self._extract_emails_from_text(homepage_content, domain)
                    all_emails.update(homepage_emails)
                    
                    # Find and process contact page
                    contact_url = self._find_contact_page_url(domain, homepage_content)
                    if contact_url:
                        contact_content = self._get_page_content(contact_url)
                        if contact_content:
                            contact_emails = self._extract_emails_from_text(contact_content, domain)
                            all_emails.update(contact_emails)
                    
                    break  # If we got content, no need to try other protocol
                
                time.sleep(self.delay)  # Respectful delay between requests
                
        except Exception as e:
            logger.debug(f"Error processing domain {domain}: {str(e)}")
        
        return domain, list(all_emails)

    def process_domains(self, domains: List[str], output_file: str = 'extracted_emails.csv') -> List[Dict]:
        """Process multiple domains and save results to CSV."""
        logger.info(f"Starting email extraction for {len(domains)} domains")

        results = []
        processed = 0

        # Process domains with threading for better performance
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

                # Progress update every 50 domains
                if processed % 50 == 0:
                    logger.info(f"Progress: {processed}/{len(domains)} domains processed, {len([r for r in results if r['email']])} emails found")

        # Save results to CSV
        self._save_to_csv(results, output_file)

        # Also save to Excel with all domains
        excel_file = output_file.replace('.csv', '.xlsx')
        self._save_to_excel(results, excel_file)

        logger.info(f"Email extraction completed. Results saved to {output_file} and {excel_file}")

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
    parser = argparse.ArgumentParser(description='Extract company emails from domains')
    parser.add_argument('-i', '--input', default='Domains-List.xlsx', 
                       help='Input Excel file containing domains (default: Domains-List.xlsx)')
    parser.add_argument('-o', '--output', default='extracted_emails.csv', 
                       help='Output CSV file (default: extracted_emails.csv)')
    parser.add_argument('-t', '--timeout', type=int, default=15,
                       help='Request timeout in seconds (default: 15)')
    parser.add_argument('-w', '--workers', type=int, default=5,
                       help='Number of concurrent workers (default: 5)')
    parser.add_argument('-d', '--delay', type=float, default=1.0,
                       help='Delay between requests in seconds (default: 1.0)')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of domains to process (for testing)')
    
    args = parser.parse_args()
    
    # Check if input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found.")
        return
    
    # Create extractor instance
    extractor = EmailExtractor(
        timeout=args.timeout,
        max_workers=args.workers,
        delay=args.delay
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
    print(f"Starting email extraction...")
    print(f"Note: Only domains with valid emails will be included in output")

    # Process domains
    results = extractor.process_domains(domains, args.output)

    # Calculate statistics
    domains_with_emails = len([r for r in results if r['email']])
    total_emails = len([r for r in results if r['email']])

    # Print summary
    print(f"\n=== EXTRACTION SUMMARY ===")
    print(f"Total domains processed: {len(domains)}")
    print(f"Domains with emails found: {domains_with_emails}")
    print(f"Domains with no emails: {len(domains) - domains_with_emails}")
    print(f"Total emails found: {total_emails}")
    print(f"Success rate: {domains_with_emails / len(domains) * 100:.1f}%")
    print(f"Results saved to: {args.output}")
    print(f"Excel file saved to: {args.output.replace('.csv', '.xlsx')}")
    print(f"Only domains with valid emails included in output")

if __name__ == "__main__":
    main()
