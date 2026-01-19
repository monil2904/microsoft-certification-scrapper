# MS Learn Credentials Extractor

This tool extracts credential information (Certifications, Exams, etc.) from Microsoft Learn using their public API.

## Project Structure

- `scraper.py`: Fetches good data from the API and saves individual JSON files to `output/raw/`.
- `normalizer.py`: Reads raw files from `output/raw/`, normalizes fields, and saves to `output/credentials.json`.
- `models.py`: Defines the strictly typed data schema.

## Prerequisites

- Python 3.x
- `requests` library

```bash
python -m pip install requests
```

## Usage

1. **Verify Data Source** (Optional)
   ```bash
   python discover_source.py
   ```

2. **Run Scraper**
   ```bash
   python scraper.py
   ```
   This will:
   1. Fetch all credentials.
   2. Save individual JSON and Text files to `output/raw/`.
   3. Automatically normalize the data.
   4. Generate the final `output/credentials.json` and the consolidated `output/all_credentials.txt` report.

3. **Check Output**
   - Individual files: `output/raw/`
   - Normalized JSON: `output/credentials.json`
   - **Tabular Report**: `output/all_credentials.txt`

## Output Format

The output is a JSON array of objects:

```json
[
  {
    "credential_id": "AZ-800",
    "name": "Administering Windows Server Hybrid Core Infrastructure",
    "credential_type": "Exam",
    "level": "Associate",
    "role": "Administrator",
    "product": "Azure",
    "status": "Active",
    "url": "https://learn.microsoft.com/credentials/certifications/exams/az-800/"
  }
]
```

## compliance Notes

- **Source**: `https://learn.microsoft.com/api/contentbrowser/search/credentials`
- **Legal**: verified `robots.txt` (API path is allowed).
- **Ethics**: Uses low request rate (1 request per second) and respects public API boundaries.
- **Purpose**: Internal research and skill mapping.
