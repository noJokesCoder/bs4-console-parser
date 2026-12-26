from typing import TypedDict
from bs4 import BeautifulSoup
import json
# utils
from utils.make_soup import make_soup

# typing
class EpeEventData(TypedDict):
    title: str
    description: str
    website: str
    address: str

class EpeWebsiteData(TypedDict):
    url: str
    events: list[EpeEventData]

def parse_data_epe(soup: BeautifulSoup, *, strict: bool = False) -> list[EpeEventData]:
    # This function will parse the BeautifulSoup object and extract relevant data
    events: list[EpeEventData] = []
    event_list_el = []
    script_tag = soup.find('script', id='__NEXT_DATA__')

    # Process JSON data to extract event information
    if script_tag is not None:
        raw_data = script_tag.string

        if raw_data is not None:
            script_content = json.loads(raw_data)

            if 'atracties' in script_content['props']['pageProps']:
                # for URL: 'https://vvvepe.nl/zien-doen/attracties-bezienswaardigheden'
                event_list_el = script_content['props']['pageProps']['atracties']
            elif 'events' in script_content['props']['pageProps']:
                # for URL: https://vvvepe.nl/evenementen/maand'
                event_list_el = script_content['props']['pageProps']['events']
            elif strict:
                raise ValueError("Epe page is missing its events or atracties list.")
        elif strict:
            raise ValueError("Epe page has an empty __NEXT_DATA__ script.")
    elif strict:
        raise ValueError("Epe page is missing its __NEXT_DATA__ script.")

    if strict and not isinstance(event_list_el, list):
        raise ValueError("Epe event data is not a list.")

    if len(event_list_el) == 0 or not event_list_el:
        print('Aborting mission: No events found on this page!')
        return events

    for event_data in event_list_el:
        # Initialize the actual data!!
        title = 'Untitled Event'
        desc = 'No description available'
        website = 'Unknown Website'
        address = 'Unknown Address'

        title_el = event_data.get('what', {}).get('title', {}).get('value', None)
        desc_el = event_data.get('what', {}).get('shortdescription', {}).get('value', None)
        address_el: str|None = f"{event_data['location']['street']} {event_data['location']
            .get('housenr', '')} {event_data['location']
            .get('zipcode', '')}, {event_data['location']['city']
            .capitalize()}"\
            if 'street' in event_data['location']\
            else None
        website_el = None
        contact_info = event_data.get('contactinformation')

        # get the website!
        if contact_info is not None and isinstance(contact_info, dict):
            urls = contact_info.get('urls', [])
            if urls and isinstance(urls, list) and len(urls) >= 1:
                website_el = urls[0].get('value') if isinstance(urls[0], dict) else None

        if title_el is not None:
            title = title_el.strip()
        if desc_el is not None:
            desc = desc_el.strip()
        if website_el is not None:
            website = website_el.strip()
        if address_el is not None:
            address = address_el.strip()

        events.append({'title': title, 'description': desc, 'website': website, 'address': address})

    return events

UNKNOWN_ADDRESS = "Address is unknown"
DEDUP_FIELDS = ("title", "description", "website", "address")


def _normalize(text: str) -> str:
    """Lowercase and collapse whitespace so trivial differences don't matter."""
    return " ".join(text.casefold().split())


def _event_key(event: EpeEventData) -> tuple[str, ...]:
    """Identity of an event: its normalized values of `DEDUP_FIELDS`."""
    return tuple(_normalize(event[field]) for field in DEDUP_FIELDS)


def process_epe_events(
    url_sources: list[str], is_silent: bool = False, *, strict: bool = False
) -> list[EpeWebsiteData]:
    """Scrape events from the given Epe websites, skipping duplicates.

    For each URL, the page is downloaded and parsed with `make_soup` and
    `parse_data_epe`. Events without an address (missing key, None, or an
    empty string) get the placeholder `UNKNOWN_ADDRESS`. An event is a
    duplicate if its title, description, website and address all match an
    already collected event (ignoring case and extra whitespace). Duplicates
    are dropped across all URLs, so the first URL in `url_sources` that
    contains an event keeps it.

    Args:
        url_sources: URLs of the pages to scrape.
        is_silent: If True, don't print the scraped events to the console.
            Progress messages and the duplicate count are printed regardless.

    Returns:
        One entry per URL, in the order given: {'url': <url>, 'events': [...]},
        where each event is a dict with 'title', 'description', 'website'
        and 'address'. A URL whose events were all duplicates (or that has
        none) gets an empty 'events' list. The list is empty if
        `url_sources` is empty.
    """
    result: list[EpeWebsiteData] = []
    seen: set[tuple[str, ...]] = set()
    duplicates = 0

    print("Start processing events in Epe...")
    print("Scraping data from URLs...")

    for url in url_sources:
        print(f"Processing {url}...")
        soup = make_soup(url, strict=strict)
        events: list[EpeEventData] = []

        for event in parse_data_epe(soup, strict=strict):
            event = {
                **event,
                "address": (event.get("address") or "").strip() or UNKNOWN_ADDRESS,
            }
            key = _event_key(event)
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