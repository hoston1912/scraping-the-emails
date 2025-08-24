#!/usr/bin/env python3
"""
List Only Domains That Have Emails
Shows clean list of domains with their emails, removing blank entries.
"""

import csv

def list_domains_with_emails():
    """Show only domains that have valid emails."""
    
    print("="*60)
    print("DOMAINS WITH EMAILS ONLY")
    print("="*60)
    
    try:
        # Read and filter the CSV file
        domains_with_emails = []
        
        with open('extracted_emails.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                domain = row['domain'].strip()
                email = row['email'].strip()
                
                # Only include rows with valid emails (not blank)
                if domain and email:
                    domains_with_emails.append({
                        'domain': domain,
                        'email': email
                    })
        
        if domains_with_emails:
            print(f"Found {len(domains_with_emails)} domains with valid emails:\n")
            
            # Display the clean list
            for i, entry in enumerate(domains_with_emails, 1):
                print(f"{i:2d}. {entry['domain']} → {entry['email']}")
            
            # Save clean list to new file
            output_file = 'domains_with_emails_only.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['domain', 'email']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for entry in domains_with_emails:
                    writer.writerow(entry)
            
            print(f"\n✅ Clean list saved to: {output_file}")
            
            # Show unique domains count
            unique_domains = set(entry['domain'] for entry in domains_with_emails)
            print(f"✅ Unique domains with emails: {len(unique_domains)}")
            print(f"✅ Total email addresses: {len(domains_with_emails)}")
            
        else:
            print("❌ No domains with valid emails found.")
            
    except FileNotFoundError:
        print("❌ Error: extracted_emails.csv file not found.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    list_domains_with_emails()
