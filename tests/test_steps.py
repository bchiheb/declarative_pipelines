import pandas as pd
import pytest

from dpipe.pipeline import Pipeline
from dpipe.steps import apply_step


@pytest.fixture
def df():
    return pd.DataFrame({"id": [1, 2, 3], "code": [7, 42, 123], "amount": [10.0, 20.0, 30.0], "ccy": ["EUR", "USD", "EUR"]})


def test_pad(df):
    out = apply_step("pad", df, {}, {"column": "code", "width": 4})
    assert out["code"].tolist() == ["0007", "0042", "0123"]


def test_concat(df):
    out = apply_step("concat", df, {}, {"output": "ref", "columns": ["ccy", "id"], "sep": "-"})
    assert out["ref"].tolist() == ["EUR-1", "USD-2", "EUR-3"]


def test_lookup(df):
    rates = pd.DataFrame({"ccy": ["EUR", "USD"], "rate": [1.0, 0.5]})
    out = apply_step("lookup", df, {"rates": rates}, {"table": "rates", "key": "ccy", "fields": ["rate"]})
    assert out["rate"].tolist() == [1.0, 0.5, 1.0]


def test_lookup_fails_on_unknown_key(df):
    rates = pd.DataFrame({"ccy": ["EUR"], "rate": [1.0]})
    with pytest.raises(ValueError, match="USD"):
        apply_step("lookup", df, {"rates": rates}, {"table": "rates", "key": "ccy", "fields": ["rate"]})


def test_aggregate(df):
    out = apply_step("aggregate", df, {}, {"by": ["ccy"], "metrics": {"total": ["amount", "sum"]}})
    assert dict(zip(out["ccy"], out["total"])) == {"EUR": 40.0, "USD": 20.0}


def test_unknown_step(df):
    with pytest.raises(KeyError, match="Unknown step"):
        apply_step("explode", df, {}, {})


def test_pipeline_named_frames(df):
    steps = [
        {"name": "aggregate", "input": "main", "by": ["ccy"], "metrics": {"n": ["id", "count"]}, "as": "counts"},
        {"name": "filter", "input": "main", "condition": "amount > 15"},
        {"name": "join", "right": "counts", "keys": ["ccy"]},
    ]
    out = Pipeline(steps, start="main").run({"main": df})
    assert out[["id", "n"]].values.tolist() == [[2, 1], [3, 2]]


def test_step_without_name_is_rejected():
    with pytest.raises(ValueError):
        Pipeline([{"condition": "a > 1"}])
