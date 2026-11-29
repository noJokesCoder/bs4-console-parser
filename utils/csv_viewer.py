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
    ) -> None:
        self.csv_path = Path(csv_path)
        self.columns = columns if columns is not None else VISIBLE_COLUMNS
        self._df = self._load_table()

    def _load_table(self) -> pd.DataFrame:
        """Load the CSV and keep only the requested visible columns."""
        if not self.csv_path.exists():
            return pd.DataFrame(columns=self.columns)

        df = pd.read_csv(self.csv_path).fillna("")
        available_cols = [col for col in self.columns if col in df.columns]
        if not available_cols:
            return pd.DataFrame(columns=self.columns)

        return df[available_cols]

    def _filter_rows(self, query: str) -> pd.DataFrame:
        """Return rows matching a case-insensitive search query across visible columns."""
        cleaned_query = (query or "").strip().lower()
        if not cleaned_query or self._df.empty:
            return self._df

        mask = pd.Series(False, index=self._df.index)
        for col in self._df.columns:
            col_matches = (
                self._df[col]
                .astype(str)
                .str.lower()
                .str.contains(cleaned_query, na=False)
            )
            mask = mask | col_matches

        return self._df[mask]

    def launch(self, **launch_kwargs) -> None:
        """Build and launch the Gradio interface for this Visualizer instance."""
        with gr.Blocks() as demo:
            gr.Markdown("## Scraped Events Viewer")
            query_box = gr.Textbox(
                label="Search events",
                placeholder="Filter by title, description, address, or link...",
            )
            table = gr.Dataframe(
                value=self._df,
                headers=list(self._df.columns),
                show_search="filter",
                show_row_numbers=True,
                column_widths=['250px', '750px'],
                buttons=['copy', 'fullscreen'],
                wrap=True,
            )
            query_box.change(fn=self._filter_rows, inputs=query_box, outputs=table)

        demo.launch(**launch_kwargs)

    @classmethod
    def show(
        cls,
        csv_path: str | Path = "./events.csv",
        columns: list[str] | None = None,
        **launch_kwargs,
    ) -> None:
        """Create a Visualizer and launch the Gradio table directly."""
        viewer = cls(csv_path=csv_path, columns=columns)
        viewer.launch(**launch_kwargs)