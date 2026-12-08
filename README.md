# declarative_pipelines

A small example of declarative data pipelines with pandas: the transformations live in YAML files, and a thin Python engine executes them.

The example uses fake data: an insurer computing its loss ratio (claims / premiums) by product line and region.

## Layout

```
config/
  sources.yaml          where the raw data is and how to read it
  pipelines/*.yaml      one file per output dataset: inputs + steps
  schemas/*.yaml        output columns and their types
dpipe/
  source.py             Source: loads a file from its config
  dataset.py            Dataset: read -> process -> write, applies the schema
  pipeline.py           Pipeline: turns a list of YAML steps into pandas calls
  steps.py              the available steps
legacy/loss_ratio.py    the same job written as a plain script, for comparison
```

## Run

```bash
pip install -r requirements.txt
python run.py              # build everything, in dependency order
python run.py --plan       # show the steps of each dataset
python run.py loss_ratio   # build one dataset (its inputs must exist)
pytest
```

Outputs are written to `data/output/*.parquet`.

## A pipeline

```yaml
inputs:
  - claims
  - fx_rates
  - policies_clean        # output of another pipeline

start: claims

steps:
  - name: lookup
    table: fx_rates
    key: currency
    fields: [rate_to_eur]

  - name: compute
    column: amount_eur
    expr: amount * rate_to_eur

  - name: join
    right: policies_clean
    keys: [policy_id]
    how: inner
```

An input is either a source from `sources.yaml` or another dataset, in which case it is built first.

Each step has a `name` (the function to call) and its parameters. By default it works on the result of the previous step; `input:` picks another frame and `as:` stores the result under a name so later steps can use it (see `loss_ratio.yaml`).

Available steps: `rename`, `select`, `filter`, `cast`, `pad`, `concat`, `compute`, `round`, `fillna`, `join`, `lookup`, `aggregate`, `sort`, and `custom` to call your own Python function when YAML is not enough.

Adding a step means writing a function in `steps.py` with the `@step("name")` decorator; its arguments are the step's parameters.
