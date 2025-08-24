#!/usr/bin/env python3
"""
Check if domain order matches between Domains-List.xlsx and extracted_emails.csv
"""

import pandas as pd
import csv

def check_domain_order():
    """Compare domain order between Excel file and CSV output."""
    
    print("="*60)
    print("CHECKING DOMAIN ORDER MATCH")
    print("="*60)
    
    # Read domains from Excel file
    try:
        df_excel = pd.read_excel('Domains-List.xlsx')
        
        # Find domain column
        domain_col = None
        for col in df_excel.columns:
            if any(keyword in col.lower() for keyword in ['domain', 'url', 'website', 'site']):
                domain_col = col
                break
        
        if domain_col is None:
            domain_col = df_excel.columns[0]
        
        excel_domains = df_excel[domain_col].dropna().astype(str).tolist()
        
        # Clean domains (same as in email_extractor.py)
        cleaned_excel_domains = []
        for domain in excel_domains:
            domain = str(domain).strip()
            # Remove protocol if present
            domain = domain.replace('https://', '').replace('http://', '')
            # Remove www if present
            domain = domain.replace('www.', '')
            # Remove trailing slash
            domain = domain.rstrip('/')
            
            if domain and '.' in domain and len(domain) > 3:
                cleaned_excel_domains.append(domain)
        
        print(f"✅ Excel file domains: {len(cleaned_excel_domains)}")
        print(f"📋 First 10 Excel domains:")
        for i, domain in enumerate(cleaned_excel_domains[:10], 1):
            print(f"   {i:2d}. {domain}")
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return
    
    # Read domains from CSV file
    try:
        csv_domains = []
        csv_domains_order = []
        
        with open('extracted_emails.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                domain = row['domain'].strip()
                if domain:  # Skip empty domains
                    if domain not in csv_domains_order:
                        csv_domains_order.append(domain)
                    csv_domains.append(domain)
        
        print(f"\n✅ CSV file total entries: {len(csv_domains)}")
        print(f"✅ CSV file unique domains: {len(csv_domains_order)}")
        print(f"📋 First 10 CSV domains (in order):")
        for i, domain in enumerate(csv_domains_order[:10], 1):
            print(f"   {i:2d}. {domain}")
        
    except Exception as e:
        print(f"❌ Error reading CSV file: {e}")
        return
    
    # Compare orders
    print(f"\n" + "="*60)
    print("ORDER COMPARISON")
    print("="*60)
    
    # Check if CSV domains are subset of Excel domains
    excel_set = set(cleaned_excel_domains)
    csv_set = set(csv_domains_order)
    
    missing_in_csv = excel_set - csv_set
    extra_in_csv = csv_set - excel_set
    
    print(f"📊 Excel domains: {len(cleaned_excel_domains)}")
    print(f"📊 CSV unique domains: {len(csv_domains_order)}")
    print(f"📊 Missing in CSV: {len(missing_in_csv)}")
    print(f"📊 Extra in CSV: {len(extra_in_csv)}")
    
    # Check order match for first N domains
    min_length = min(len(cleaned_excel_domains), len(csv_domains_order))
    order_matches = 0
    order_mismatches = []
    
    for i in range(min_length):
        if cleaned_excel_domains[i] == csv_domains_order[i]:
            order_matches += 1
        else:
            order_mismatches.append({
                'position': i + 1,
                'excel': cleaned_excel_domains[i],
                'csv': csv_domains_order[i]
            })
    
    print(f"\n📈 Order matches: {order_matches}/{min_length}")
    print(f"📈 Order match percentage: {order_matches/min_length*100:.1f}%")
    
    if order_mismatches:
        print(f"\n❌ First 10 order mismatches:")
        for mismatch in order_mismatches[:10]:
            print(f"   Position {mismatch['position']:3d}: Excel='{mismatch['excel']}' vs CSV='{mismatch['csv']}'")
    else:
        print(f"\n✅ Perfect order match!")
    
    # Show missing domains
    if missing_in_csv:
        print(f"\n❌ First 10 domains missing in CSV:")
        for i, domain in enumerate(list(missing_in_csv)[:10], 1):
            print(f"   {i:2d}. {domain}")
    
    # Show extra domains
    if extra_in_csv:
        print(f"\n⚠️  Extra domains in CSV (not in Excel):")
        for i, domain in enumerate(list(extra_in_csv)[:10], 1):
            print(f"   {i:2d}. {domain}")
    
    print(f"\n" + "="*60)
    if order_matches == min_length and len(missing_in_csv) == 0:
        print("✅ PERFECT MATCH: Domain order is identical!")
    elif order_matches / min_length > 0.9:
        print("✅ GOOD MATCH: Domain order is mostly correct")
    else:
        print("❌ ORDER MISMATCH: Domain order differs significantly")
    print("="*60)

if __name__ == "__main__":
    check_domain_order()
