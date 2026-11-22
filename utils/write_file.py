from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Sequence

if TYPE_CHECKING:
    from epe import EpeWebsiteData  # adjust; only needed for type hints

FileFormat = Literal["txt", "csv"]
WriteMode = Literal["x", "a"]

CSV_HEADER = ("URL", "Title", "Link", "Description", "Address")
EMPTY_TXT_MESSAGE = "Empty file \n"
TXT_SEPARATOR = "- - - - - - - - - - - - - - - - - - - - - - \n"


def write_file(
    websites: Sequence[EpeWebsiteData],
    mode: WriteMode = "x",
    file_format: FileFormat = "txt",
    base_name: str = "events",
) -> None:
    """Save scraped events to `<base_name>.<file_format>`.

    Args:
        websites: Output of `epe_events.process_epe_events`.
        mode: 'x' - create the file, overwriting it if it already exists;
            'a' - append to the file (created if missing).
        file_format: 'txt' - events grouped under their source URL;
            'csv' - one row per event with the columns
            URL, Title, Link, Description, Address.
        base_name: File name without extension.

    Raises:
        ValueError: If `file_format` is not 'txt' or 'csv'.

    If there are no events, a TXT file gets an "Empty file" message and a
    CSV file gets only the header row (when a header is needed).
    """
    if file_format not in ("txt", "csv"):
        raise ValueError(f"Unsupported file format: {file_format!r}")

    path = Path(f"{base_name}.{file_format}")
    open_mode = "a" if mode == "a" else "w"  # 'x' with overwrite fallback == 'w'
    has_events = any(site["events"] for site in websites)

    # The CSV header is written once: on (over)write, or on first append.
    needs_header = open_mode == "w" or not path.exists() or path.stat().st_size == 0

    with path.open(open_mode, encoding="utf-8", newline="") as file:
        if file_format == "csv":
            _write_csv(file, websites, needs_header)
        else:
            _write_txt(file, websites, has_events)

    print("Events saved" if has_events else "Nothing to save to file...")


def _write_txt(file, websites: Sequence[EpeWebsiteData], has_events: bool) -> None:
    if not has_events:
        file.write(EMPTY_TXT_MESSAGE)
        return

    for site in websites:
        file.write(f"URL: {site['url']}\n")
        for event in site["events"]:
            file.write(f"  Title: {event['title']}\n")
            file.write(f"  Description: {event['description']}\n")
            file.write(f"  Website: {event['website']}\n")
            file.write(f"  Address: {event['address']}\n")
            file.write(f"\n{TXT_SEPARATOR}\n")


def _write_csv(file, websites: Sequence[EpeWebsiteData], needs_header: bool) -> None:
    writer = csv.writer(file)
    if needs_header:
        writer.writerow(CSV_HEADER)
    for site in websites:
        for event in site["events"]:
            writer.writerow(
                (
                    site["url"],
                    event["title"],
                    event["website"],  # "Link" column
                    event["description"],
                    event["address"],
                )
            )