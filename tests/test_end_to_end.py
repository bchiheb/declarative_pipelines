import os
import subprocess
import sys

import pandas as pd

from conftest import ROOT
from dpipe.config import Project
from dpipe.dataset import Dataset, build_order


def test_matches_legacy_script(monkeypatch):
    monkeypatch.chdir(ROOT)
    project = Project(ROOT)
    datasets = {n: Dataset(n, project) for n in project.dataset_names()}
    for name in build_order(datasets):
        result = datasets[name].build()

    subprocess.run([sys.executable, "legacy/loss_ratio.py"], check=True, capture_output=True, env={**os.environ})
    legacy = pd.read_parquet(ROOT / "data/output/loss_ratio_legacy.parquet")
    pd.testing.assert_frame_equal(result, legacy, check_dtype=False)
