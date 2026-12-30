from pathlib import Path

import pandas as pd


class CSVExporter:
    @staticmethod
    def export_rows_to_csv(*, rows: list[dict], output_path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(out, index=False)
        return out
