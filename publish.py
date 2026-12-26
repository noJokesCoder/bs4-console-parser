import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from events import UrlSources, collect_events
from utils.translate import get_translator, translate_with_status

WEB_DIR = Path(__file__).parent / "web"


def build_site(output_dir: Path) -> None:
    """Scrape all sources and prepare a self-contained static Pages artifact."""
    sources = UrlSources()
    websites = collect_events(sources, is_silent=True, strict=True)
    city_by_url = {
        url: city for city, urls in sources.get_cities().items() for url in urls
    }

    try:
        translator = get_translator("nl", "en")
        if translator is None:
            print("Warning: Dutch-to-English translator unavailable; using Dutch text.")
    except Exception as exc:
        print(f"Warning: Unable to set up Dutch-to-English translation ({exc}); using Dutch text.")
        translator = None

    events = []
    for website in websites:
        for event in website["events"]:
            title_en, title_fallback = translate_with_status(event["title"], translator)
            description_en, description_fallback = translate_with_status(
                event["description"], translator
            )
            events.append({
                "city": city_by_url.get(website["url"], "other"),
                "source_url": website["url"],
                "website": event["website"],
                "address": event["address"],
                "title": {
                    "nl": event["title"],
                    "en": title_en,
                    "en_fallback": title_fallback,
                },
                "description": {
                    "nl": event["description"],
                    "en": description_en,
                    "en_fallback": description_fallback,
                },
            })

    data = {"updated_at": datetime.now(timezone.utc).isoformat(), "events": events}
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename in ("index.html", "style.css", "app.js"):
        shutil.copyfile(WEB_DIR / filename, output_dir / filename)
    with (output_dir / "events.json").open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)
    print(f"Prepared {len(events)} events in {output_dir}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the static events website.")
    parser.add_argument("--output-dir", type=Path, default=Path("_site"))
    build_site(parser.parse_args().output_dir)
