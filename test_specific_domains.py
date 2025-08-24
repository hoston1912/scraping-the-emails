#!/usr/bin/env python3
"""
Test script for specific domains that are more likely to work
"""

from email_extractor import EmailExtractor
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

def test_specific_domains():
    """Test extraction on specific domains that should work."""
    print("Testing email extraction on specific domains...")
    
    extractor = EmailExtractor(timeout=10, max_workers=1, delay=0.5)
    
    # Test with domains that are more likely to work
    test_domains = [
        '180.com.my',
        '1utama.com.my',
        '1world.com.my',
        '3dtech.com.my',
        '3pu.gov.my',
        '3s.com.my',
        '7eleven.com.my',
        '988.com.my',
        '99speedmart.com.my',
        'aaasec.com.my',

    ]
    
    print(f"Testing {len(test_domains)} domains: {', '.join(test_domains)}")
    
    results = extractor.process_domains(test_domains, 'test_specific_results.csv')
    
    print(f"\nTest completed. Found {len(results)} emails total.")
    
    # Group results by domain
    domain_results = {}
    for result in results:
        domain = result['domain']
        if domain not in domain_results:
            domain_results[domain] = []
        domain_results[domain].append(result['email'])
    
    # Display results
    for domain, emails in domain_results.items():
        print(f"✅ {domain}: {len(emails)} emails found")
        for email in emails:
            print(f"   📧 {email}")
    
    # Show domains with no results
    for domain in test_domains:
        if domain not in domain_results:
            print(f"❌ {domain}: No emails found")

if __name__ == "__main__":
    test_specific_domains()
