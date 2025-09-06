"""
Command line version of the earnings call transcript scraper
No GUI dependencies - works on older macOS versions
"""

import sys
from os.path import join
import pandas as pd

def test_basic_functions():
    """Test basic functionality without GUI"""
    print("=== Testing Basic Functions ===")
    
    # Test 1: Check if we can load the S&P 500 data
    print("\n1. Testing S&P 500 data loading...")
    try:
        file = join("..", "data", "constituents.csv")
        spx = pd.read_csv(file)
        sectors = list(set(spx['Sector']))
        print(f"✓ Loaded {len(spx)} companies")
        print(f"✓ Found {len(sectors)} sectors")
        print("Available sectors:", sectors[:5], "..." if len(sectors) > 5 else "")
        return True
    except Exception as e:
        print(f"✗ Error loading S&P data: {e}")
        return False

def main():
    """Main function"""
    print("Earnings Call Transcript Scraper (CLI Version)")
    print("=" * 50)
    
    if test_basic_functions():
        print("\n✅ Basic tests passed!")
        print("Data loading successful. You can now proceed with web scraping.")
        print("\n(Note: The actual web scraping parts may need updates")
        print("due to website changes since 2016)")
    else:
        print("\n❌ Basic tests failed - check your setup")

if __name__ == "__main__":
    main()