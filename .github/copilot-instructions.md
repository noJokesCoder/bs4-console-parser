# Copilot instructions

## Project and setup

- This is a Python 3 web scraper for VVV Epe events and attractions and the Visit Heerde event listing. It translates Dutch text to English, writes `events.csv` or `events.txt`, and can launch a Gradio CSV viewer.
- Run commands from the repository root. Relative output paths and the CSV viewer assume the current directory is the project root.
- README.md is the source for the intended environment and dependencies:

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install beautifulsoup4 requests argostranslate certifi pandas gradio
  ```

## Run, build, and validation

- Run the application entry point:

  ```bash
  python main.py
  ```

- This is a live-network script and fetches the configured Epe and Heerde listing URLs. CSV mode writes `events.csv` and starts a browser-based Gradio viewer; TXT mode writes `events.txt` and does not launch the viewer.
- There is no package manifest, test suite, linter configuration, or build step in the repository.
- Use Python compilation as the available syntax check:

  ```bash
  python -m compileall -q main.py epe.py heerde.py utils
  ```

- To validate one utility module or function directly, use its module with a focused Python one-liner instead of a full application run. For example:

  ```bash
  python -c "from utils.write_file import write_file; print(callable(write_file))"
  ```

  No test framework or single-test command is configured.

## Architecture

- `main.py` is the only application entry point. It selects source URLs, calls `process_epe_events`, translates each title and description in place, writes output, and optionally launches `Visualizer`.
- `epe.py` owns Epe-specific extraction and result shaping:
  - `parse_data_epe` reads the `script#__NEXT_DATA__` element and selects the `atracties` or `events` array from `props.pageProps`.
  - `process_epe_events` iterates source URLs, normalizes missing addresses, removes duplicates across all URLs, and returns `list[EpeWebsiteData]`.
- `heerde.py` reads event cards from the Heerde listing without fetching detail pages. It uses the same event shape as Epe, puts the first date/time in the description, and preserves the detail URL in `website`.
- `utils/make_soup.py` performs HTTP retrieval and returns a BeautifulSoup document. Request failures return an empty document, not an exception.
- `utils/translate.py` installs and loads Argos Dutch-to-English packages and provides fallback-to-original behavior when translation is unavailable or throws.
- `utils/write_file.py` converts the shared typed result shape to CSV or text. CSV column names are `URL`, `Title`, `Link`, `Description`, and `Address`; the event's `website` field is placed in the `Link` column.
- `utils/csv_viewer.py` loads the CSV with pandas and groups rows into Gradio city tabs using the source URL mapping passed by `main.py`. Each tab searches its visible columns independently; unconfigured sources appear under Other.

## Repository conventions

- Preserve the TypedDict data flow:

  ```python
  EpeEventData = title, description, website, address
  EpeWebsiteData = url, events
  ```

- Source URLs belong in `UrlSources._cities`; Hattem currently has no implementation.
- Change Epe page parsing carefully around the embedded JSON structure. Data may come from either the `atracties` or `events` key, and missing location/title/description values should retain explicit placeholders rather than failing extraction.
- Duplicate identity in `process_epe_events` is based on normalized `title`, `description`, `website`, and `address`; keep first occurrence semantics when editing deduplication.
- Heerde deduplicates separately by normalized title, retaining the first listing's date/time and link. Do not fetch event detail pages.
- Missing or empty addresses become `UNKNOWN_ADDRESS` in `process_epe_events`.
- Translation mutates event dictionaries after scraping. `translate_text` must continue to return the original text if package setup or translation fails.
- `write_file(..., mode="x")` is implemented as overwrite mode; `"a"` appends. For CSV, append only adds a header if the file is missing or empty.
- `file_format` is a `Literal["csv", "txt"]` in `main.py`; the Gradio viewer is only applicable to CSV output.
