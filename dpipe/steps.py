import importlib

STEPS = {}


def step(name):
    def register(func):
        STEPS[name] = func
        return func

    return register


def _as_list(value):
    return [value] if isinstance(value, str) else list(value)


@step("rename")
def rename(df, frames, columns):
    return df.rename(columns=columns)


@step("select")
def select(df, frames, columns):
    return df[_as_list(columns)]


@step("filter")
def filter_rows(df, frames, condition):
    return df.query(condition)


@step("cast")
def cast(df, frames, columns):
    return df.astype(columns)


@step("pad")
def pad(df, frames, column, width, fill="0"):
    out = df.copy()
    out[column] = out[column].astype(str).str.rjust(width, str(fill))
    return out


@step("concat")
def concat(df, frames, output, columns, sep=""):
    out = df.copy()
    result = out[columns[0]].astype(str)
    for c in columns[1:]:
        result = result + sep + out[c].astype(str)
    out[output] = result
    return out


@step("compute")
def compute(df, frames, column, expr):
    out = df.copy()
    out[column] = out.eval(expr)
    return out


@step("round")
def round_columns(df, frames, columns, decimals):
    return df.round({c: decimals for c in _as_list(columns)})


@step("fillna")
def fillna(df, frames, columns, value):
    return df.fillna({c: value for c in _as_list(columns)})


@step("join")
def join(df, frames, right, keys, how="left", columns=None, validate=None):
    other = frames[right]
    if columns:
        other = other[columns]
    return df.merge(other, on=keys, how=how, validate=validate)


@step("lookup")
def lookup(df, frames, table, key, fields):
    fields = _as_list(fields)
    out = df.merge(frames[table][[key, *fields]], on=key, how="left", validate="many_to_one")
    missing = out[fields].isna().any(axis=1)
    if missing.any():
        unknown = sorted(out.loc[missing, key].astype(str).unique())
        raise ValueError(f"lookup on '{table}': no match for {key} in {unknown}")
    return out


@step("aggregate")
def aggregate(df, frames, by, metrics):
    named = {name: tuple(spec) for name, spec in metrics.items()}
    return df.groupby(_as_list(by), as_index=False).agg(**named)


@step("sort")
def sort(df, frames, by, ascending=True):
    return df.sort_values(_as_list(by), ascending=ascending).reset_index(drop=True)


@step("custom")
def custom(df, frames, function, args=None):
    module, func = function.split(":")
    return getattr(importlib.import_module(module), func)(df, **(args or {}))


def apply_step(name, df, frames, params):
    if name not in STEPS:
        raise KeyError(f"Unknown step '{name}'. Available: {', '.join(sorted(STEPS))}")
    return STEPS[name](df, frames, **params)
