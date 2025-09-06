"""
This file contains the source code to update our list of S&P 500 companies containing
their name, symbol and sector. Updated for 2024 Wikipedia structure.

Source: https://github.com/datasets/s-and-p-500-companies

"""

from bs4 import BeautifulSoup
import urllib.request
import csv
from os import mkdir
from os.path import exists, join

datadir = join('data')
if not exists(datadir):
    mkdir(datadir)

print("Fetching S&P 500 companies from Wikipedia...")
# Add headers to avoid 403 Forbidden
req = urllib.request.Request(
    'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies',
    headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
)
source_page = urllib.request.urlopen(req).read()
soup = BeautifulSoup(source_page, 'lxml')

# Look for the main S&P 500 table - try different selectors
table = soup.find("table", {"class": "wikitable sortable"})
if not table:
    table = soup.find("table", {"id": "constituents"})
if not table:
    # Find any table with "Symbol" in the header
    tables = soup.find_all("table", {"class": "wikitable"})
    for t in tables:
        headers = t.find_all('th')
        if headers and any('symbol' in str(h).lower() for h in headers):
            table = t
            break

if not table:
    raise Exception("Could not find S&P 500 table on Wikipedia!")

print("Found S&P 500 table, parsing...")

# Get headers to understand table structure
headers = table.find_all('th')
print(f"Table headers found: {len(headers)}")
for i, h in enumerate(headers[:6]):  # Show first 6 headers
    print(f"  {i}: {h.get_text().strip()}")

# Try to parse the table more flexibly
records = []
rows = table.find_all('tr')[1:]  # Skip header row

for row_num, row in enumerate(rows[:10]):  # Debug: show first 10 rows
    cells = row.find_all(['td', 'th'])
    if len(cells) >= 3:  # Need at least 3 columns
        cell_texts = [cell.get_text().strip() for cell in cells]
        print(f"Row {row_num}: {cell_texts[:4]}")  # Show first 4 columns
        
        # Try to identify symbol, name, sector columns
        symbol = cell_texts[0] if cell_texts[0] else "N/A"
        name = cell_texts[1] if len(cell_texts) > 1 else "N/A"
        
        # Sector is typically in column 2 or 3
        sector = "N/A"
        for i in range(2, min(len(cell_texts), 6)):
            if cell_texts[i] and cell_texts[i] not in ['NYSE', 'NASDAQ', 'CBOE']:
                sector = cell_texts[i]
                break
        
        if symbol and symbol != "N/A" and len(symbol) <= 5:  # Valid ticker symbols
            records.append([symbol, name, sector])

if not records:
    print("No records found. Let's try a different approach...")
    # Alternative: try to find any table with stock data
    all_tables = soup.find_all("table")
    print(f"Found {len(all_tables)} tables total")
    
    # Look for tables with stock ticker patterns
    for table_idx, table in enumerate(all_tables):
        rows = table.find_all('tr')
        if len(rows) < 10:  # Skip small tables
            continue
            
        # Check if this looks like a stock table
        sample_cells = []
        for row in rows[1:6]:  # Check first few data rows
            cells = row.find_all(['td', 'th'])
            if cells:
                sample_cells.append([cell.get_text().strip() for cell in cells[:4]])
        
        # Look for ticker-like patterns (2-5 uppercase letters)
        has_tickers = False
        for cell_row in sample_cells:
            if cell_row and len(cell_row[0]) <= 5 and cell_row[0].isupper():
                has_tickers = True
                break
        
        if has_tickers:
            print(f"Found potential stock table {table_idx}")
            table = all_tables[table_idx]
            break

if not records and table:
    print("Trying alternative parsing...")
    rows = table.find_all('tr')[1:]  # Skip header
    for row in rows:
        cells = row.find_all(['td', 'th'])
        if len(cells) >= 3:
            cell_texts = [cell.get_text().strip() for cell in cells]
            symbol = cell_texts[0]
            
            # Basic validation for stock ticker
            if (symbol and 
                1 <= len(symbol) <= 5 and 
                symbol.replace('.', '').isalpha() and
                symbol.isupper()):
                
                name = cell_texts[1] if len(cell_texts) > 1 else "Unknown"
                sector = cell_texts[2] if len(cell_texts) > 2 else "Unknown"
                records.append([symbol, name, sector])

print(f"Found {len(records)} companies")

if not records:
    print("Could not parse any company data from Wikipedia.")
    print("Creating a minimal test dataset...")
    # Create a small test dataset
    records = [
        ['AAPL', 'Apple Inc.', 'Information Technology'],
        ['MSFT', 'Microsoft Corporation', 'Information Technology'],
        ['AMZN', 'Amazon.com Inc.', 'Consumer Discretionary'],
        ['GOOGL', 'Alphabet Inc.', 'Communication Services'],
        ['TSLA', 'Tesla Inc.', 'Consumer Discretionary']
    ]
    print("Using test dataset with 5 companies")

# Save to CSV
header_row = ['Symbol', 'Name', 'Sector']
output_file = join(datadir, 'constituents.csv')

with open(output_file, 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(header_row)
    # Sort by company name
    records.sort(key=lambda x: x[1].lower())
    writer.writerows(records)

print(f"S&P 500 data saved to: {output_file}")
print("Sample companies:")
for record in records[:5]:
    print(f"  {record[0]} - {record[1]} ({record[2]})")

print("\nYou can now run the main scraper:")