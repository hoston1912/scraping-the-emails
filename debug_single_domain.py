#!/usr/bin/env python3
"""
Debug script to test a single domain in detail using Selenium
"""

import re
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import time

def test_single_domain(domain):
    """Test a single domain with detailed output."""
    print(f"=== Testing domain: {domain} ===")
    
    # Email patterns
    general_email_patterns = [
        'info', 'contact', 'sales', 'support', 'hello', 'admin',
        'office', 'enquiry', 'inquiry', 'general', 'mail', 'email',
        'service', 'customer', 'help', 'business', 'marketing'
    ]
    
    email_pattern = re.compile(
        r'\b[A-Za-z0-9][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}\b'
    )
    
    # Create Chrome driver with options
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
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

    # Use webdriver-manager to automatically handle ChromeDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Try both protocols
        for protocol in ['https', 'http']:
            url = f"{protocol}://{domain}"
            print(f"\nTrying {url}...")

            try:
                driver.get(url)

                # Wait for page to load
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )

                # Additional wait for dynamic content
                time.sleep(2)

                content = driver.page_source
                print(f"✅ Page loaded successfully")
                print(f"Content length: {len(content)} characters")

                # Look for emails
                found_emails = email_pattern.findall(content)
                # No need to handle tuples with the simplified regex

                print(f"All emails found: {found_emails}")

                # Filter for general emails
                general_emails = []
                for email in found_emails:
                    email = email.lower().strip()
                    if '@' not in email:
                        continue

                    email_domain = email.split('@')[1]
                    email_prefix = email.split('@')[0]

                    if email_domain == domain or email_domain == f"www.{domain}":
                        if any(pattern in email_prefix for pattern in general_email_patterns):
                            general_emails.append(email)

                print(f"General company emails: {general_emails}")

                # Look for contact links
                soup = BeautifulSoup(content, 'html.parser')
                contact_links = []
                for link in soup.find_all('a', href=True):
                    href = link.get('href', '').lower()
                    link_text = link.get_text().lower()

                    if any(contact_word in href or contact_word in link_text
                           for contact_word in ['contact', 'reach', 'touch', 'about']):
                        contact_links.append(href)

                print(f"Contact links found: {contact_links[:5]}")  # Show first 5

                return general_emails

            except TimeoutException:
                print(f"❌ Timeout loading {url}")
                continue
            except WebDriverException as e:
                print(f"❌ WebDriver error loading {url}: {str(e)}")
                continue
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                continue

    finally:
        driver.quit()

    return []

if __name__ == "__main__":
    # Test a few domains
    domains = ['99speedmart.com.my', '988.com.my', 'google.com']
    
    for domain in domains:
        emails = test_single_domain(domain)
        print(f"\n{'='*50}")
        if emails:
            print(f"SUCCESS: Found {len(emails)} emails for {domain}")
        else:
            print(f"NO EMAILS: No general company emails found for {domain}")
        print(f"{'='*50}\n")
