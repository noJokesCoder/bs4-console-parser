# GitHub Actions and GitHub Pages

```text
Manual trigger → scrape and translate → build website files → deploy to GitHub Pages
```

## 1. How Actions starts

The workflow is defined in `.github/workflows/pages.yml`:

```yaml
on:
  workflow_dispatch:
```

`workflow_dispatch` means **manual trigger only**.

After pushing the workflow to the default branch and selecting **GitHub Actions** under **Settings → Pages**, start it from **Actions → Publish events → Run workflow**.

A push or the passage of time does **not** refresh the site.

## 2. What the workflow builds

GitHub starts a temporary Linux machine and runs `python publish.py`. The script:

1. Uses `events.py` and the city parsers to fetch events.
2. Keeps the original Dutch text and generates English translations.
3. Creates `_site/events.json` with the results and refresh timestamp.
4. Copies the files from `web/` into `_site/`.

The resulting folder looks like:

```text
_site/
├── index.html
├── style.css
├── app.js
└── events.json
```

The workflow uploads `_site/` as a **Pages artifact**—a package of files for deployment. It does not commit the generated data to the repository.

## 3. How Pages knows what to serve

The workflow explicitly selects the folder to publish:

```yaml
- uses: actions/upload-pages-artifact@v4
  with:
    path: _site
```

The subsequent `deploy` job uses `actions/deploy-pages` to publish that artifact. GitHub Pages serves `index.html` when someone opens the site URL.

The browser then loads `style.css` and `app.js`, and the JavaScript fetches `events.json`. It builds the city tabs and table in the browser; searching and switching languages do not trigger another scrape.

**If a source fails**, the build stops and the previous deployment remains online. If a translation fails, the new site can still publish, with the Dutch text marked as a fallback.