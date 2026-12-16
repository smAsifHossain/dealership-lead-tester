"""Per-run evidence folder: screenshots, HTML at failure points, a step log and result.json."""
import json
import re
import time
from datetime import datetime
from pathlib import Path


class Evidence:
    def __init__(self, root: Path, host: str, verbose: bool = True):
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        safe = re.sub(r"[^a-z0-9.-]+", "-", host.lower())
        self.dir = Path(root) / f"{safe}-{stamp}"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.t0 = time.time()
        self.n = 0
        self.verbose = verbose
        self.steps = []

    def log(self, msg: str):
        t = time.time() - self.t0
        line = f"[{t:6.1f}s] {msg}"
        self.steps.append(line)
        if self.verbose:
            print(line, flush=True)

    def shot(self, page, name: str, full: bool = False):
        self.n += 1
        path = self.dir / f"{self.n:02d}-{name}.png"
        try:
            page.screenshot(path=str(path), full_page=full, timeout=15000)
            return str(path)
        except Exception as e:  # a screenshot must never break a run
            self.log(f"screenshot '{name}' failed: {e.__class__.__name__}")
            return None

    def html(self, page, name: str):
        path = self.dir / f"{name}.html"
        try:
            path.write_text(page.content(), encoding="utf-8")
            return str(path)
        except Exception:
            return None

    def save(self, result: dict):
        result["steps"] = self.steps
        result["evidence_dir"] = str(self.dir)
        (self.dir / "result.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
