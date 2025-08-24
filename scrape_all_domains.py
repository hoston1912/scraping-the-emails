#!/usr/bin/env python3
"""
Scrape All Domains Script
Processes all domains from Domains-List.xlsx and includes every domain in output.
Domains with no emails will have blank email field.
"""

from email_extractor import EmailExtractor
import pandas as pd
import logging
import time
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('full_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    print("="*60)
    print("EMAIL EXTRACTION - ALL DOMAINS")
    print("="*60)
    
    # Create extractor with optimized settings for large batch
    extractor = EmailExtractor(
        timeout=15,
        max_workers=5,  # Balanced for stability
        delay=1.0       # Respectful delay
    )
    
    # Load all domains
    print("Loading domains from Domains-List.xlsx...")
    domains = extractor.load_domains_from_excel('Domains-List.xlsx')
    
    if not domains:
        print("No domains found in Excel file!")
        return
    
    print(f"Loaded {len(domains)} domains")
    print(f"Processing ALL domains (no limit)")
    print(f"Estimated time: {len(domains) * 2 / 60:.0f}-{len(domains) * 4 / 60:.0f} minutes")
    print(f"All domains will be included in output (blank if no emails)")
    
    # Confirm before starting
    response = input(f"\nProceed with extracting emails from all {len(domains)} domains? (y/n): ")
    if response.lower() != 'y':
        print(" Extraction cancelled.")
        return
    
    # Record start time
    start_time = datetime.now()
    print(f"\n Starting extraction at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Process all domains
    output_file = f'all_domains_emails_{start_time.strftime("%Y%m%d_%H%M%S")}.csv'
    results = extractor.process_domains(domains, output_file)
    
    # Calculate final statistics
    end_time = datetime.now()
    duration = end_time - start_time
    
    domains_with_emails = len([r for r in results if r['email']])
    domains_without_emails = len(domains) - domains_with_emails
    total_emails = len([r for r in results if r['email']])
    
    # Print final summary
    print("\n" + "="*60)
    print("FINAL EXTRACTION SUMMARY")
    print("="*60)
    print(f"Completed at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total time: {duration}")
    print(f"Total domains processed: {len(domains)}")
    print(f"Domains with emails: {domains_with_emails}")
    print(f"Domains without emails: {domains_without_emails}")
    print(f"Total emails found: {total_emails}")
    print(f"Success rate: {domains_with_emails / len(domains) * 100:.1f}%")
    print(f"Results saved to: {output_file}")
    print(f"Excel file: {output_file.replace('.csv', '.xlsx')}")
    print(f"Log file: full_extraction.log")
    
    # Show sample results
    if total_emails > 0:
        print(f"\n Sample emails found:")
        sample_results = [r for r in results if r['email']][:10]
        for i, result in enumerate(sample_results, 1):
            print(f"   {i}. {result['domain']} → {result['email']}")
        if total_emails > 10:
            print(f"   ... and {total_emails - 10} more emails")
    
    print(f"\n Extraction complete! Check {output_file} for all results.")

if __name__ == "__main__":
    main()
