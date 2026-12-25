# Epe and Heerde events scraper

This Python project collects events and attractions from the [VVV Epe website](https://vvvepe.nl/) and events from the [Visit Heerde listing](https://www.visitheerde.com/evenementen). It translates titles and descriptions from Dutch to English and saves the results as CSV or text. The default CSV output can be explored in a searchable browser interface.

## Requirements

- Python 3.12 or newer
- Internet access to fetch the source pages and, when needed, download the Argos Translate language package
- Python packages: `beautifulsoup4`, `requests`, `argostranslate`, `certifi`, `pandas`, and `gradio`

## Setup and run

From the project directory, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install beautifulsoup4 requests argostranslate certifi pandas gradio
```

Run the scraper from the project directory:

```bash
python main.py
```

The script fetches the configured Epe and Heerde listing pages, translates their titles and descriptions, writes `events.csv`, and launches a Gradio viewer in your browser. The first translation may require downloading the Dutch-to-English Argos language package. If the translator remains unavailable or translation fails, the original text is retained; errors during package installation can interrupt the run.

## Output and configuration

- `events.csv` contains one row per item, with `URL`, `Title`, `Link`, `Description`, and `Address` columns. The viewer groups results into city tabs, displays the title, description, address, and link, and searches each tab independently. Sources not configured in `UrlSources` appear under Other.
- Set `file_format` in `main.py` to `"txt"` to write `events.txt` instead; the browser viewer is only launched for CSV output.
- The default call to `write_file` overwrites the output file on each run. Its `"a"` mode can be used to append instead.
- Source URLs are configured in `UrlSources` in `main.py`. Hattem is not yet implemented.
- Heerde data comes only from the listing page; individual event pages are not fetched. The first listed date and time appear in the description, and the link points to the detail page. Missing descriptions and addresses use placeholders.
- Heerde events with the same title, ignoring case and extra whitespace, are included once; the first occurrence supplies the date and link. Epe retains its own existing deduplication rules.

## Project layout

- `main.py` — orchestrates scraping, translation, output, and the viewer.
- `epe.py` — extracts event and attraction data from the pages' embedded JSON.
- `heerde.py` — extracts event cards from the Heerde listing.
- `utils/make_soup.py` — downloads pages and parses their HTML.
- `utils/translate.py` — manages Argos Translate and translates text.
- `utils/write_file.py` — writes CSV or text output.
- `utils/csv_viewer.py` — provides the Gradio table interface.
- `utils/salut.py` — prints a greeting.

The scraper depends on the structure of the source pages and may need updating if the website changes.