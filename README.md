# Media Contact Extraction and Structuring

This project automates the process of searching, extracting, and structuring contact information for media outlets in Slovenia, with a focus on preparing press release distribution lists.

## Features
- **Automated Search & Scraping:** Uses Google Gemini to search for and extract editorial contact details (emails, editors, descriptions) for media outlets.
- **Structured Extraction:** Processes unstructured text into standardized CSV files with key metadata fields (region, media type, location, editor, etc.).
- **Smart Email Selection:** Implements logic to prioritize general editorial emails, avoiding unnecessary personal or niche addresses.
- **Batch Processing:** Handles multiple input CSVs and merges results for local, national, and special-interest media.
- **Unique Email List Generation:** Extracts and deduplicates all relevant emails for easy press release distribution.

## Folder Structure
- `media_lists_data/` — Input CSVs with media outlet lists.
- `intermediate_results/` — Raw and processed markdown/text results from scraping.
- `outputs/` — Final structured CSVs and combined email lists.

## Main Scripts
- `search_scrape.py` — Searches for and scrapes contact info for each media outlet.
- `extract_structured.py` — Extracts and formats structured contact data from scraped text.
- `merge_structured.py` — Merges CSVs and generates a deduplicated email list.

## Customization
You can easily adapt the scripts for your own needs:

- **Input/Output Files and Folders:**
  - Change the input CSVs or add new ones in the `media_lists_data/` folder.
  - Adjust the output and intermediate folder names in the script configuration sections (see the `configs` or `files` lists in the Python scripts).

- **Metadata Fields:**
  - Modify which metadata columns are extracted or used by editing the `metadata_fields` lists in `extract_structured.py`.

- **Prompt and Extraction Logic:**
  - Tweak the prompt in `extract_structured.py` to change extraction rules, language, or output format.
  - Adjust the search prompt in `search_scrape.py` to refine what information is scraped or how queries are phrased.

- **Email Filtering Rules:**
  - Update the logic in the prompt (or in the code) to change which emails are prioritized or ignored.

- **Combining and Exporting:**
  - Edit `merge_structured.py` to change how files are merged, or to add new output formats (e.g., Excel, JSON).
  - Add or remove extra email sources in the `extract_unique_emails` function.

- **Language and Regions:**
  - Adjust region names, language, or other domain-specific details in the prompts or input files as needed.

All scripts are written for clarity and can be modified to fit other countries, languages, or media types with minimal changes.

## Usage
1. **Prepare Input:** Place your media lists in `media_lists_data/` (see sample CSVs).
2. **Run Search & Scrape:**
   ```bash
   python search_scrape.py
   ```
3. **Extract Structured Data:**
   ```bash
   python extract_structured.py
   ```
4. **Merge and Export Emails:**
   ```bash
   python merge_structured.py
   ```
5. **Result:** Find combined CSVs and `emails.txt` in the `outputs/` folder.

## Requirements
- Python 3.8+
- `pandas`, `python-dotenv`, `google-generativeai`
- Google Gemini API key (set in `.env` as `GENAI_API_KEY`)
