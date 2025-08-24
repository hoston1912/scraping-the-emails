#!/usr/bin/env python3
"""
Quick script to examine the domain file structure
"""

import pandas as pd

def examine_excel_file():
    """Examine the structure of the Excel file."""
    try:
        # Read the Excel file
        df = pd.read_excel('Domains-List.xlsx')
        
        print("=== EXCEL FILE STRUCTURE ===")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print("\n=== FIRST 10 ROWS ===")
        print(df.head(10))
        
        print("\n=== SAMPLE DATA ===")
        for col in df.columns:
            print(f"{col}: {df[col].iloc[0] if len(df) > 0 else 'No data'}")
        
        return df
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return None

if __name__ == "__main__":
    df = examine_excel_file()
