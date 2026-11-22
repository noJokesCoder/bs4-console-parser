from typing import Literal

from epe import process_epe_events
from utils.write_file import write_file

class UrlSources:
    _epe: list[str] = [
        'https://vvvepe.nl/evenementen/maand',
        'https://vvvepe.nl/zien-doen/attracties-bezienswaardigheden',
    ]
    _hattem: list[str] = []

    def get_city(self, city: Literal['epe', 'hattem']) -> list[str]:
        city_name = f"_{city.strip()}"

        return getattr(self, city_name, [])


def preparation_script(name: str) -> None:
    print(f'Hi, {name}')
    print(f'This is a beautifulSoup project that scrapes URLs for fun events nearby!')


if __name__ == '__main__':
    sources = UrlSources()
    epe_url_sources = sources.get_city(city='epe')
    preparation_script('Jeka')
    str_lines: list[str] = process_epe_events(epe_url_sources, is_silent=True)
    print(str_lines)
    write_file(str_lines, 'x', 'csv')



# See PyCharm help at https://www.jetbrains.com/help/pycharm/
