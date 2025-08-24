#!/usr/bin/env python3
"""
Test the clean output functionality
"""

from email_extractor import EmailExtractor

def test_clean_output():
    """Test that only domains with emails are output."""
    
    print("Testing clean output (only domains with emails)...")
    
    extractor = EmailExtractor(timeout=10, max_workers=2, delay=0.5)
    
    # Test with a few domains
    test_domains = [
        '3dtech.com.my',    # Should have emails
        '1world.com.my',    # Should have emails  
        '180.com.my',       # Likely no emails
        '1utama.com.my',    # Likely no emails
        '3pu.gov.my'        # Likely no emails (gov site)
    ]
    
    print(f"Testing {len(test_domains)} domains...")
    
    results = extractor.process_domains(test_domains, 'clean_output_test.csv')
    
    print(f"\nResults: {len(results)} entries (only domains with emails)")
    
    # Show the results
    for result in results:
        print(f"✅ {result['domain']} → {result['email']}")

if __name__ == "__main__":
    test_clean_output()
