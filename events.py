from typing import Literal

from epe import EpeWebsiteData, process_epe_events
from heerde import process_heerde_events


class UrlSources:
    """Provide the configured listing URLs for each city."""

    _cities: dict[Literal["epe", "hattem", "heerde"], list[str]] = {
        "epe": [
            "https://vvvepe.nl/evenementen/maand",
            "https://vvvepe.nl/zien-doen/attracties-bezienswaardigheden",
        ],
        "hattem": [],
        "heerde": ["https://www.visitheerde.com/evenementen"],
    }

    def get_city(self, city: Literal["epe", "hattem", "heerde"]) -> list[str]:
        return list(self._cities.get(city, []))

    def get_cities(self) -> dict[str, list[str]]:
        return {city: list(urls) for city, urls in self._cities.items()}


def collect_events(
    sources: UrlSources, *, is_silent: bool = False, strict: bool = False
) -> list[EpeWebsiteData]:
    """Collect configured events before translation or output."""
    unsupported = [
        city for city, urls in sources.get_cities().items()
        if urls and city not in {"epe", "heerde"}
    ]
    if unsupported:
        raise ValueError(f"No event parser configured for: {', '.join(unsupported)}")
    results = process_epe_events(sources.get_city("epe"), is_silent, strict=strict)
    results.extend(process_heerde_events(sources.get_city("heerde"), is_silent, strict=strict))
    return results
