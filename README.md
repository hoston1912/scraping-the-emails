# Email Extractor for Domains

A Python script to extract general company emails (info@, contact@, sales@, etc.) from the homepage and contact pages of domains listed in an Excel file.

## 🎯 Features

- ✅ **Reads domains from Excel file** - Processes your `Domains-List.xlsx` automatically
- ✅ **Extracts general company emails only** - Filters for info@, contact@, sales@, support@, etc.
- ✅ **Checks homepage and contact pages** - Automatically finds and scrapes contact pages
- ✅ **Clean output** - Only domains with valid emails (no blank entries)
- ✅ **Multiple formats** - Outputs both CSV and Excel files
- ✅ **Robust error handling** - Handles SSL issues, timeouts, and connection problems
- ✅ **Concurrent processing** - Faster execution with configurable threading
- ✅ **Comprehensive logging** - Detailed logs for monitoring and debugging

## 📋 Requirements

- Python 3.7 or higher
- Chrome browser (for Selenium version)
- Internet connection

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Prepare Your Domain List
Place your domain list in `Domains-List.xlsx` (Excel file with domains in first column)

### 3. Run Email Extraction
```bash
# Test with first 50 domains
python email_extractor.py --limit 50

# Process all domains
python email_extractor.py

# Interactive full extraction
python scrape_all_domains.py
```

## 📁 Files Overview

| File | Description |
|------|-------------|
| `email_extractor.py` | Main extraction script (Requests-based) |
| `email_extractor_selenium.py` | Selenium-based version for JS-heavy sites |
| `scrape_all_domains.py` | Interactive script for full extraction |
| `requirements.txt` | Python dependencies |
| `Domains-List.xlsx` | Your input file with domains |

## 🔧 Usage Options

### Basic Usage
```bash
python email_extractor.py
```

### Advanced Options
```bash
python email_extractor.py [OPTIONS]

Options:
  -i, --input FILE     Input Excel file (default: Domains-List.xlsx)
  -o, --output FILE    Output CSV file (default: extracted_emails.csv)
  -t, --timeout SEC    Request timeout in seconds (default: 15)
  -w, --workers NUM    Number of concurrent workers (default: 5)
  -d, --delay SEC      Delay between requests (default: 1.0)
  --limit NUM          Limit domains for testing
```

### Examples
```bash
# Conservative settings (more reliable)
python email_extractor.py --workers 3 --delay 2.0 --timeout 20

# Fast settings (quicker processing)
python email_extractor.py --workers 8 --delay 0.5 --timeout 10

# Test with custom file
python email_extractor.py -i my_domains.xlsx -o results.csv --limit 100
```

## 📊 Output

### Files Generated
- `extracted_emails.csv` - Main results in CSV format
- `extracted_emails.xlsx` - Results in Excel format
- `email_extraction.log` - Detailed processing log

### Output Format
```csv
domain,email
3dtech.com.my,support@3dtech.com.my
3dtech.com.my,sales@3dtech.com.my
1world.com.my,marketing@1world.com.my
99speedmart.com.my,customer_service@99speedmart.com.my
```

**Note:** Only domains with valid emails are included in the output.

## 🎯 Email Patterns Detected

The script looks for emails with these common prefixes:
- **Primary**: info, contact, sales, support, hello
- **Secondary**: admin, office, enquiry, inquiry, general
- **Additional**: mail, email, service, customer, help, business, marketing, reception, main, team

## ⚡ Performance

### Recommended Settings

**For large domain lists (1000+ domains):**
```bash
# Balanced (recommended)
python email_extractor.py --workers 5 --delay 1.0

# Conservative (slower but more reliable)
python email_extractor.py --workers 3 --delay 2.0

# Aggressive (faster but may miss some)
python email_extractor.py --workers 8 --delay 0.5
```

### Expected Results
- **Processing time**: 1-3 hours for 3,000+ domains
- **Success rate**: 15-30% of domains typically have extractable emails
- **Resource usage**: Low to moderate CPU and memory

## 🛠️ Troubleshooting

### Common Issues

1. **No emails found**
   - Some sites may not have public general emails
   - Try the Selenium version for JavaScript-heavy sites

2. **SSL/Connection errors**
   - The script handles most SSL issues automatically
   - Check your internet connection

3. **Slow performance**
   - Reduce `--workers` count
   - Increase `--delay` between requests

4. **Memory issues**
   - Process domains in smaller batches using `--limit`

### Logs
Check `email_extraction.log` for detailed information about:
- Processing progress
- Emails found for each domain
- Connection errors and retries
- Performance statistics

## 🌐 Selenium Version

For JavaScript-heavy websites, use the Selenium version:

```bash
# Requires Chrome browser
python email_extractor_selenium.py --limit 10 --visible
```

**Note**: Update Chrome browser to latest version for Selenium compatibility.

## 📈 Sample Results

Based on testing with Malaysian domains:
```
✅ 3dtech.com.my: Found 2 emails - support@3dtech.com.my, sales@3dtech.com.my
✅ 1world.com.my: Found 1 emails - marketing@1world.com.my
✅ 99speedmart.com.my: Found 1 emails - customer_service@99speedmart.com.my
✅ acasia.com.my: Found 1 emails - sales@acasia.com.my
✅ acotech.my: Found 1 emails - enquiries@acotech.my
```

## 🔒 Ethical Usage

- The script respects websites by adding delays between requests
- Only extracts publicly available email addresses
- Focuses on general company contacts, not personal emails
- Use responsibly and in compliance with applicable laws

## 📞 Support

- Check the log files for detailed error information
- Ensure your domain list is in the correct Excel format
- Test with a small batch first using `--limit` option

## 🎉 Ready to Use!

The script is production-ready and tested. Start with a small batch to verify results, then process your full domain list.

```bash
# Quick test
python email_extractor.py --limit 10

# Full extraction
python email_extractor.py
```
