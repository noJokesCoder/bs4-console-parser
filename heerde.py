from urllib.parse import urljoin

from bs4 import BeautifulSoup

from epe import EpeEventData, EpeWebsiteData, UNKNOWN_ADDRESS
from utils.make_soup import make_soup

HeerdeEventData = EpeEventData
HeerdeWebsiteData = EpeWebsiteData


def parse_data_heerde(
    soup: BeautifulSoup, source_url: str, *, strict: bool = False
) -> list[HeerdeEventData]:
    """Extract event cards from the Heerde listing without fetching detail pages."""
    events: list[HeerdeEventData] = []
    cards = soup.select(".events__top > a")

    if not cards:
        if strict and soup.select_one(".events__top") is None:
            raise ValueError(f"Heerde page has no recognized event listing: {source_url}")
        print(f"No events found on {source_url}.")
        return events

    for card in cards:
        title_element = card.select_one("h3")
        title = title_element.get_text(" ", strip=True) if title_element else ""
        if not title:
            if strict:
                raise ValueError(f"Heerde event is missing its title: {source_url}")
            print(f"Skipping an event without a title on {source_url}.")
            continue

        dates = [
            label.get_text(" ", strip=True)
            for label in card.select(".events__label-date")
            if label.get_text(" ", strip=True)
        ]
        description_element = card.select_one("p")
        description = (
            description_element.get_text(" ", strip=True)
            if description_element else ""
        ) or "No description available"
        if dates:
            description = f"{' '.join(dates)} - {description}"

        href = card.get("href")
        website = urljoin(source_url, href) if isinstance(href, str) and href else "Unknown Website"
        events.append({
            "title": title,
            "description": description,
            "website": website,
            "address": UNKNOWN_ADDRESS,
        })

    return events


def process_heerde_events(
    url_sources: list[str], is_silent: bool = False, *, strict: bool = False
) -> list[HeerdeWebsiteData]:
    """Collect Heerde events, keeping the first occurrence of each title."""
    result: list[HeerdeWebsiteData] = []
    seen: set[str] = set()
    duplicates = 0

    print("Start processing events in Heerde...")
    for url in url_sources:
        print(f"Processing {url}...")
        events: list[HeerdeEventData] = []
        for event in parse_data_heerde(make_soup(url, strict=strict), url, strict=strict):
            key = " ".join(event["title"].casefold().split())
            if key in seen:
                duplicates += 1
                continue
            seen.add(key)
            events.append(event)
        result.append({"url": url, "events": events})

    print(f"Scraping completed! Skipped {duplicates} duplicate event(s).")
    if not is_silent:
        print("Results:")
        for website in result:
            print(f"URL: {website['url']}")
            for event in website["events"]:
                print(f"  Title: {event['title']}")
                print(f"  Description: {event['description']}")
                print(f"  Website: {event['website']}")
                print(f"  Address: {event['address']}")
                print("---")
    return result
