# Epe and Heerde events scraper

This Python project collects events and attractions from the [VVV Epe website](https://vvvepe.nl/) and events from the [Visit Heerde listing](https://www.visitheerde.com/evenementen). It can save translated results as CSV or text for a local Gradio viewer, or build a bilingual static website for GitHub Pages.

## Requirements

- Python 3.12 or newer
- Internet access to fetch the source pages and, when needed, download the Argos Translate language package
- Python packages: `beautifulsoup4`, `requests`, `argostranslate`, `certifi`, `pandas`, and `gradio`

## Setup and run

From the project directory, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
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
- Source URLs are configured in `UrlSources` in `events.py`. Hattem is not yet implemented.
- Heerde data comes only from the listing page; individual event pages are not fetched. The first listed date and time appear in the description, and the link points to the detail page. Missing descriptions and addresses use placeholders.
- Heerde events with the same title, ignoring case and extra whitespace, are included once; the first occurrence supplies the date and link. Epe retains its own existing deduplication rules.

## GitHub Pages

The public website offers city tabs, per-city search, and an English/Dutch language switch. English is selected initially; when a translation is unavailable, the English view displays the Dutch original with a notice. The site displays the time of its last successful refresh.

To preview the site locally, install the publishing dependencies and build it:

```bash
python -m pip install -r requirements-publish.txt
python publish.py
python -m http.server --directory _site 8000
```

Open `http://localhost:8000/`. Building fetches the configured source pages and may download an Argos language package. A source fetch or parsing failure stops the build; a translation failure uses the original text instead.

To publish on GitHub:

1. Push the workflow and project files to the repository's default branch. The repository and plan must support GitHub Pages.
2. In repository **Settings → Pages**, set the publishing source to **GitHub Actions**.
3. In **Actions → Publish events**, select **Run workflow**. The workflow publishes a new snapshot only when manually triggered.
4. Open the Pages URL shown in the deployment or Pages settings.

If a source fails, the workflow fails before deploying and the previous site remains unchanged. Check the workflow logs for the source error. A first failed run has no previous deployment to show. The generated website and JSON are public; do not put private information in the published data.

## Project layout

- `main.py` — runs local scraping, translation, output, and the viewer.
- `events.py` — configures sources and collects events for local and publishing runs.
- `publish.py` — builds the static site and bilingual data.
- `epe.py` — extracts event and attraction data from the pages' embedded JSON.
- `heerde.py` — extracts event cards from the Heerde listing.
- `web/` — static GitHub Pages interface.
- `utils/make_soup.py` — downloads pages and parses their HTML.
- `utils/translate.py` — manages Argos Translate and translates text.
- `utils/write_file.py` — writes CSV or text output.
- `utils/csv_viewer.py` — provides the Gradio table interface.
- `utils/salut.py` — prints a greeting.

The scraper depends on the structure of the source pages and may need updating if the website changes.