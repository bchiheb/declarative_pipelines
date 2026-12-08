
from dpipe.pipeline import Pipeline
from dpipe.source import Source

TYPES = {
    "string": "string",
    "int": "Int64",
    "float": "float64",
    "date": "datetime64[ns]",
    "bool": "boolean",
}


class Dataset:
    def __init__(self, name, project):
        self.name = name
        self.project = project
        config = project.pipeline_config(name)
        self.description = config.get("description", "")
        self.inputs = config["inputs"]
        self.pipeline = Pipeline(config["steps"], start=config.get("start"))
        self.schema = project.schema_config(name)
        self.output_path = project.output_path(name)

    @property
    def upstream(self):
        return [name for name in self.inputs if name not in self.project.sources]

    def _source(self, name):
        if name in self.project.sources:
            return Source.from_config(name, self.project.sources[name], self.project.root)
        if name in self.project.dataset_names():
            return Source(name, self.project.output_path(name), format="parquet")
        raise KeyError(f"{self.name}: input '{name}' is neither a source nor a dataset")

    def read(self):
        return {name: self._source(name).load() for name in self.inputs}

    def process(self, frames):
        return self.pipeline.run(frames)

    def apply_schema(self, df):
        if not self.schema:
            return df
        columns = self.schema["columns"]
        missing = [c for c in columns if c not in df.columns]
        if missing:
            raise ValueError(f"{self.name}: missing output columns {missing}")
        df = df[list(columns)].copy()
        for column, kind in columns.items():
            df[column] = df[column].astype(TYPES[kind])
        return df

    def write(self, df):
        df = self.apply_schema(df)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(self.output_path, index=False)
        return df

    def build(self):
        return self.write(self.process(self.read()))

    def __repr__(self):
        return f"Dataset({self.name!r})"


def build_order(datasets):
    order, seen = [], set()

    def visit(name, path=()):
        if name in seen:
            return
        if name in path:
            raise ValueError(f"Circular dependency: {' -> '.join(path + (name,))}")
        for dep in datasets[name].upstream:
            visit(dep, path + (name,))
        seen.add(name)
        order.append(name)

    for name in datasets:
        visit(name)
    return order
