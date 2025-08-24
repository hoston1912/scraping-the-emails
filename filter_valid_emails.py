#!/usr/bin/env python3
"""
Filter Valid Emails Only
Removes blank entries and outputs only domains with valid emails.
"""

import pandas as pd
import csv

def filter_valid_emails():
    """Filter extracted_emails.csv to show only valid emails."""
    
    print("="*50)
    print("FILTERING VALID EMAILS ONLY")
    print("="*50)
    
    try:
        # Read the CSV file
        results = []
        with open('extracted_emails.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                domain = row['domain'].strip()
                email = row['email'].strip()
                
                # Only include rows with valid emails (not blank)
                if domain and email:
                    results.append({'domain': domain, 'email': email})
        
        print(f"✅ Total entries in original file: {sum(1 for line in open('extracted_emails.csv')) - 1}")
        print(f"✅ Valid emails found: {len(results)}")
        
        if results:
            # Save filtered results to new CSV
            output_file = 'valid_emails_only.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['domain', 'email']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for result in results:
                    writer.writerow(result)
            
            # Also save to Excel
            df = pd.DataFrame(results)
            excel_file = 'valid_emails_only.xlsx'
            df.to_excel(excel_file, index=False)
            
            print(f"✅ Filtered results saved to: {output_file}")
            print(f"✅ Excel file saved to: {excel_file}")
            
            # Show sample results
            print(f"\n📧 Sample valid emails:")
            for i, result in enumerate(results[:10], 1):
                print(f"   {i:2d}. {result['domain']} → {result['email']}")
            
            if len(results) > 10:
                print(f"   ... and {len(results) - 10} more emails")
            
            # Show statistics by domain
            domain_counts = {}
            for result in results:
                domain = result['domain']
                domain_counts[domain] = domain_counts.get(domain, 0) + 1
            
            multiple_emails = {d: c for d, c in domain_counts.items() if c > 1}
            if multiple_emails:
                print(f"\n📊 Domains with multiple emails:")
                for domain, count in sorted(multiple_emails.items(), key=lambda x: x[1], reverse=True)[:5]:
                    print(f"   {domain}: {count} emails")
        
        else:
            print("❌ No valid emails found in the file.")
            
    except FileNotFoundError:
        print("❌ Error: extracted_emails.csv file not found.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    filter_valid_emails()
