from typing import Literal

from epe import process_epe_events, EpeWebsiteData
from heerde import process_heerde_events
from utils.write_file import write_file
from utils.translate import translate_text
from utils.salut import salut_script
from utils.csv_viewer import Visualizer

class UrlSources:
    """Provides links for the data-parser"""
    # TODO: add urls for Hattem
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


if __name__ == '__main__':
    sources = UrlSources()
    file_format: Literal['csv', 'txt'] = "csv"
    epe_url_sources: list[str] = sources.get_city(city='epe')
    heerde_url_sources: list[str] = sources.get_city(city='heerde')
    salut_script('Jeka')
    str_lines: list[EpeWebsiteData] = process_epe_events(url_sources=epe_url_sources, is_silent=True)
    str_lines.extend(process_heerde_events(url_sources=heerde_url_sources, is_silent=True))
    # print(str_lines)

    for website in str_lines:
        print(f"URL: {website.get("url", "Unknown")}")
        events = website.get("events", [])
        for event in events:
            translated_title = translate_text(event["title"])
            translated_description = translate_text(event["description"])
            event["title"] = translated_title
            event["description"] = translated_description

    write_file(str_lines, 'x', file_format)
    # Show the events table in browser!
    if file_format == 'csv':
        Visualizer.show(
            "events.csv", city_sources=sources.get_cities(), inbrowser=True, pwa=True
        )



# See PyCharm help at https://www.jetbrains.com/help/pycharm/
