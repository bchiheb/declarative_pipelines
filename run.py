import argparse
import time

from dpipe.config import Project
from dpipe.dataset import Dataset, build_order


def main():
    parser = argparse.ArgumentParser(description="Build datasets from YAML configs")
    parser.add_argument("datasets", nargs="*", help="datasets to build (default: all)")
    parser.add_argument("--plan", action="store_true", help="print the steps without running")
    args = parser.parse_args()

    project = Project()
    datasets = {name: Dataset(name, project) for name in project.dataset_names()}
    order = build_order(datasets)
    if args.datasets:
        wanted = set(args.datasets)
        order = [n for n in order if n in wanted]

    for name in order:
        ds = datasets[name]
        if args.plan:
            print(f"\n{name}  <- {', '.join(ds.inputs)}\n{ds.pipeline.describe()}")
            continue
        t0 = time.perf_counter()
        df = ds.build()
        print(f"{name:<16} {len(df):>6} rows  {time.perf_counter() - t0:.2f}s  -> {ds.output_path.relative_to(project.root)}")


if __name__ == "__main__":
    main()
