from typing import Literal

from epe import EpeWebsiteData
from events import UrlSources, collect_events
from utils.write_file import write_file
from utils.translate import translate_text
from utils.salut import salut_script
from utils.csv_viewer import Visualizer


if __name__ == '__main__':
    sources = UrlSources()
    file_format: Literal['csv', 'txt'] = "csv"
    salut_script('Jeka')
    str_lines: list[EpeWebsiteData] = collect_events(sources, is_silent=True)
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
