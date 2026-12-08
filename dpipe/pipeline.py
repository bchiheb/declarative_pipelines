from dpipe.steps import apply_step


class Pipeline:
    def __init__(self, steps, start=None):
        self.steps = [self._parse(s) for s in steps]
        self.start = start

    @staticmethod
    def _parse(raw):
        if "name" not in raw:
            raise ValueError(f"Step without a name: {raw}")
        params = {k: v for k, v in raw.items() if k not in ("name", "input", "as")}
        return {"name": raw["name"], "params": params, "input": raw.get("input"), "as": raw.get("as")}

    def run(self, frames):
        frames = dict(frames)
        current = frames[self.start] if self.start else next(iter(frames.values()))
        for i, s in enumerate(self.steps, start=1):
            df = frames[s["input"]] if s["input"] else current
            try:
                current = apply_step(s["name"], df, frames, s["params"])
            except Exception as exc:
                raise RuntimeError(f"Step {i} ({s['name']}) failed: {exc}") from exc
            if s["as"]:
                frames[s["as"]] = current
        return current

    def describe(self):
        lines = []
        for i, s in enumerate(self.steps, start=1):
            src = f" on {s['input']}" if s["input"] else ""
            dst = f" -> {s['as']}" if s["as"] else ""
            lines.append(f"{i:>2}. {s['name']}{src}{dst}")
        return "\n".join(lines)
