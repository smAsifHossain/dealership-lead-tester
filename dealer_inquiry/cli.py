"""Command line: one or more dealership homepage URLs in, one verdict per site out."""
import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

from . import __version__, verify
from .runner import run_site


def build_parser():
    p = argparse.ArgumentParser(
        prog="dealer_inquiry",
        description="Open a dealership website, find a new vehicle, submit a test inquiry and report whether the site confirmed it.")
    p.add_argument("urls", nargs="*", help="dealership homepage URL(s)")
    p.add_argument("--batch", metavar="FILE", help="text file with one homepage URL per line (# for comments)")
    p.add_argument("--mode", default="auto", choices=["auto", "baseline", "clean", "headed"],
                   help="browser mode: baseline = version 1 Playwright defaults; clean = full Chromium, new headless, "
                        "normal user agent; headed = clean in a visible window; auto = clean, then headed only if a bot "
                        "wall blocks before submitting (default: %(default)s)")
    p.add_argument("--diagnose", action="store_true",
                   help="do not submit anything: load each homepage with a plain HTTP request and each browser mode, "
                        "and compare what the site returns")
    p.add_argument("--out", default="runs", help="folder for evidence (default: %(default)s)")
    p.add_argument("--timeout", type=int, default=45, help="page load timeout in seconds (default: %(default)s)")
    p.add_argument("--confirm-wait", type=int, default=25, help="seconds to wait for confirmation after submit")
    p.add_argument("--max-vehicles", type=int, default=3, help="vehicle pages to try for a form (default: %(default)s)")
    p.add_argument("--max-inventory-tries", type=int, default=8, help="inventory URL candidates to try")
    p.add_argument("--no-trace", dest="trace", action="store_false", help="skip the Playwright trace file")
    p.add_argument("--dry-run", action="store_true", help="debug only: fill the form but do not submit")
    p.add_argument("--quiet", action="store_true", help="print only the result lines")
    p.add_argument("--version", action="version", version=__version__)
    return p


def read_batch(path):
    urls = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            urls.append(line)
    return urls


def one_line(r):
    detail = r.get("confirmation_text") or r.get("reason") or ""
    return f"{r['result']:<22} {r['input_url']:<45} {detail[:140]}"


def write_summary(results, out_dir):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cols = ["input_url", "result", "platform", "dealer_zip", "inventory_url", "vehicle_url", "confirmation_text", "reason", "evidence_dir"]
    csv_path = out / f"summary-{stamp}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in results:
            w.writerow(r)
    md = ["| Site | Platform | Result | Evidence / confirmation |", "| --- | --- | --- | --- |"]
    for r in results:
        detail = (r.get("confirmation_text") or r.get("reason") or "").replace("|", "/")[:160]
        md.append(f"| {r['input_url']} | {r.get('platform') or ''} | {r['result']} | {detail} |")
    confirmed = sum(r["result"] == verify.CONFIRMED for r in results)
    md.append("")
    md.append(f"**{confirmed} of {len(results)} confirmed.**")
    md_path = out / f"summary-{stamp}.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    return csv_path, md_path


def main(argv=None):
    args = build_parser().parse_args(argv)
    urls = list(args.urls)
    if args.batch:
        urls += read_batch(args.batch)
    if not urls:
        build_parser().print_usage()
        print("error: give at least one homepage URL or --batch FILE", file=sys.stderr)
        return 64
    if args.diagnose:
        from .diagnose import diagnose
        for u in urls:
            diagnose(u, args)
        return 0
    results = []
    for u in urls:
        print(f"\n=== {u} ===", flush=True)
        r = run_site(u, args)
        results.append(r)
        print(one_line(r), flush=True)
        print(f"evidence: {r['evidence_dir']}", flush=True)
    if len(results) > 1:
        csv_path, md_path = write_summary(results, args.out)
        print("\n" + "\n".join(one_line(r) for r in results))
        confirmed = sum(r["result"] == verify.CONFIRMED for r in results)
        print(f"\n{confirmed}/{len(results)} confirmed. Summary: {md_path}")
    return verify.EXIT_CODES.get(results[-1]["result"], 1) if len(results) == 1 else 0
