from pathlib import Path

import yaml


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


class Project:
    def __init__(self, root="."):
        self.root = Path(root).resolve()
        self.config_dir = self.root / "config"
        self.output_dir = self.root / "data" / "output"
        self.sources = load_yaml(self.config_dir / "sources.yaml")

    def pipeline_config(self, name):
        return load_yaml(self.config_dir / "pipelines" / f"{name}.yaml")

    def schema_config(self, name):
        path = self.config_dir / "schemas" / f"{name}.yaml"
        return load_yaml(path) if path.exists() else None

    def dataset_names(self):
        return sorted(p.stem for p in (self.config_dir / "pipelines").glob("*.yaml"))

    def output_path(self, name):
        return self.output_dir / f"{name}.parquet"
