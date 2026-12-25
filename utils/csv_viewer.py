from collections.abc import Mapping, Sequence
from functools import partial
from pathlib import Path
import gradio as gr
import pandas as pd

VISIBLE_COLUMNS: list[str] = ["Title", "Description", "Address", "Link"]


class Visualizer:
    """Interactive Gradio viewer for text-heavy event CSV tables."""

    def __init__(
        self,
        csv_path: str | Path = "events.csv",
        columns: list[str] | None = None,
        city_sources: Mapping[str, Sequence[str]] | None = None,
    ) -> None:
        self.csv_path = Path(csv_path)
        self.columns = columns if columns is not None else VISIBLE_COLUMNS
        self.city_sources = city_sources if city_sources is not None else {}
        self._df = self._load_table()
        self._city_tables = self._group_by_city()

    def _load_table(self) -> pd.DataFrame:
        """Load requested columns and retain source URLs for grouping."""
        if not self.csv_path.exists():
            return pd.DataFrame(columns=list(dict.fromkeys(["URL", *self.columns])))

        df = pd.read_csv(self.csv_path).fillna("")
        available_cols = [col for col in self.columns if col in df.columns]
        if not available_cols:
            available_cols = self.columns
            df = df.reindex(columns=list(dict.fromkeys([*df.columns, *available_cols])), fill_value="")

        if "URL" not in df.columns:
            df["URL"] = ""
        return df[list(dict.fromkeys(["URL", *available_cols]))]

    def _group_by_city(self) -> dict[str, pd.DataFrame]:
        """Group configured source URLs by city, keeping unknown sources visible."""
        visible_cols = [col for col in self.columns if col in self._df.columns]
        groups: dict[str, pd.DataFrame] = {}
        assigned = pd.Series(False, index=self._df.index)
        for city, urls in self.city_sources.items():
            matches = self._df["URL"].isin(urls) & ~assigned
            if matches.any():
                groups[city] = self._df.loc[matches, visible_cols]
                assigned |= matches
        if (~assigned).any():
            other_city = next((city for city in groups if city.casefold() == "other"), None)
            other_rows = self._df.loc[~assigned, visible_cols]
            if other_city is not None:
                groups[other_city] = pd.concat([groups[other_city], other_rows])
            else:
                groups["Other"] = other_rows
        return groups

    def _filter_rows(self, query: str, *, city: str) -> pd.DataFrame:
        """Search visible columns within a single city."""
        df = self._city_tables[city]
        cleaned_query = (query or "").strip().lower()
        if not cleaned_query or df.empty:
            return df

        mask = pd.Series(False, index=df.index)
        for col in df.columns:
            col_matches = (
                df[col]
                .astype(str)
                .str.lower()
                .str.contains(cleaned_query, na=False, regex=False)
            )
            mask = mask | col_matches

        return df[mask]

    def launch(self, **launch_kwargs) -> None:
        """Build and launch the Gradio interface for this Visualizer instance."""
        with gr.Blocks() as demo:
            gr.Markdown("## Scraped Events Viewer")
            if not self._city_tables:
                gr.Markdown("No events to display.")
            else:
                with gr.Tabs():
                    for city, df in self._city_tables.items():
                        with gr.Tab(city.title()):
                            query_box = gr.Textbox(
                                label="Search events",
                                placeholder="Filter by title, description, address, or link...",
                            )
                            table = gr.Dataframe(
                                value=df,
                                headers=list(df.columns),
                                show_search="filter",
                                show_row_numbers=True,
                                column_widths=['250px', '750px'],
                                buttons=['copy', 'fullscreen'],
                                wrap=True,
                            )
                            query_box.change(
                                fn=partial(self._filter_rows, city=city),
                                inputs=query_box,
                                outputs=table,
                            )

        demo.launch(**launch_kwargs)

    @classmethod
    def show(
        cls,
        csv_path: str | Path = "./events.csv",
        columns: list[str] | None = None,
        city_sources: Mapping[str, Sequence[str]] | None = None,
        **launch_kwargs,
    ) -> None:
        """Create a Visualizer and launch the Gradio table directly."""
        viewer = cls(csv_path=csv_path, columns=columns, city_sources=city_sources)
        viewer.launch(**launch_kwargs)