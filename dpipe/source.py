from pathlib import Path

import pandas as pd

READERS = {
    "csv": pd.read_csv,
    "parquet": pd.read_parquet,
}


class Source:
    def __init__(self, name, path, format="csv", options=None, parse_dates=None):
        if format not in READERS:
            raise ValueError(f"Unsupported format '{format}' for source '{name}'")
        self.name = name
        self.path = Path(path)
        self.format = format
        self.options = options or {}
        self.parse_dates = parse_dates or {}

    @classmethod
    def from_config(cls, name, config, root):
        return cls(
            name=name,
            path=Path(root) / config["path"],
            format=config.get("format", "csv"),
            options=config.get("options"),
            parse_dates=config.get("parse_dates"),
        )

    def load(self):
        if not self.path.exists():
            raise FileNotFoundError(f"Source '{self.name}' not found at {self.path}")
        df = READERS[self.format](self.path, **self.options)
        for column, fmt in self.parse_dates.items():
            df[column] = pd.to_datetime(df[column], format=fmt)
        return df

    def __repr__(self):
        return f"Source({self.name!r}, {self.format}, {self.path})"
