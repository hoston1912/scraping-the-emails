#!/usr/bin/env python3
"""
Start Full Extraction - All 3,784 Domains
This script will process all domains and include every domain in the output.
"""

import subprocess
import sys
from datetime import datetime

def main():
    print("="*60)
    print("STARTING FULL EMAIL EXTRACTION")
    print("="*60)
    print(f"📅 Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 Processing: ALL 3,784 domains")
    print(f"📝 Output: Every domain included (blank if no emails)")
    print(f"⏱️  Estimated time: 2-4 hours")
    print("="*60)
    
    # Create output filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"all_domains_emails_{timestamp}.csv"
    
    print(f"📁 Output file: {output_file}")
    print(f"📁 Excel file: {output_file.replace('.csv', '.xlsx')}")
    print(f"📁 Log file: email_extraction.log")
    print("\n🚀 Starting extraction...")
    print("💡 You can monitor progress in the log file or terminal output")
    print("="*60)
    
    # Run the extraction
    try:
        cmd = [
            sys.executable, 
            "email_extractor.py",
            "--output", output_file,
            "--workers", "5",
            "--delay", "1.0",
            "--timeout", "15"
        ]
        
        print(f"Running command: {' '.join(cmd)}")
        print("\n" + "="*60)
        
        # Start the process
        result = subprocess.run(cmd, capture_output=False, text=True)
        
        if result.returncode == 0:
            print("\n" + "="*60)
            print("✅ EXTRACTION COMPLETED SUCCESSFULLY!")
            print(f"📁 Check {output_file} for results")
            print("="*60)
        else:
            print("\n" + "="*60)
            print("❌ EXTRACTION FAILED!")
            print(f"Return code: {result.returncode}")
            print("="*60)
            
    except KeyboardInterrupt:
        print("\n" + "="*60)
        print("⏹️  EXTRACTION INTERRUPTED BY USER")
        print("="*60)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
