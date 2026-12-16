"""--diagnose: find out *why* a site blocks us, without submitting anything.

Loads the homepage several ways and prints what the site returned for each, so a block can be
pinned on a cause (the network/IP, the automation fingerprint, or headless mode) instead of guessed.
"""
import json
import re
import ssl
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

from . import browser, rules
from .runner import normalize

PROBE_JS = """() => ({ua: navigator.userAgent, webdriver: navigator.webdriver === true,
  plugins: navigator.plugins.length, languages: navigator.languages.join(','),
  title: document.title, textLen: (document.body ? document.body.innerText : '').length})"""


def _http(url, ua):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,*/*", "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            body = r.read(400000).decode("utf-8", "replace")
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, e.read(400000).decode("utf-8", "replace")
    except Exception as e:
        return None, f"{e.__class__.__name__}: {e}"


def _verdict(status, title, text):
    sample = f"{title}\n{text[:4000]}"
    for vendor, rx in rules.BLOCK_SIGNATURES:
        if len(text) < 2500 and rx.search(sample):
            return f"BLOCKED ({vendor})"
    if status in (403, 429):
        return f"BLOCKED (HTTP {status})"
    if status and status < 400:
        return "OK"
    return f"? (HTTP {status})"


def diagnose(url, opts):
    url = normalize(url)
    rows = []
    chrome_ua = browser._desktop_ua("131")
    for label, ua in (("plain HTTP, python-urllib UA", "Python-urllib/3"), ("plain HTTP, desktop Chrome UA", chrome_ua)):
        status, body = _http(url, ua)
        title = (re.search(r"<title[^>]*>(.*?)</title>", body or "", re.I | re.S) or [None, ""])[1].strip()[:70]
        text = re.sub(r"<[^>]+>", " ", body or "")
        rows.append({"how": label, "status": status, "title": title, "verdict": _verdict(status, title, text if status != 200 else "x" * 3000)})
    with sync_playwright() as pw:
        for mode in browser.MODES:
            try:
                b, ctx = browser.launch(pw, mode)
                page = ctx.new_page()
                resp = page.goto(url, wait_until="domcontentloaded", timeout=opts.timeout * 1000)
                browser.settle(page, idle_ms=5000)
                probe = page.evaluate(PROBE_JS)
                text = browser.page_text(page)
                status = resp.status if resp else None
                rows.append({"how": f"browser: {mode} ({getattr(b, '_dli_channel', '?')})", "status": status, "title": probe["title"][:70],
                             "ua": probe["ua"], "webdriver": probe["webdriver"],
                             "verdict": _verdict(status, probe["title"], text)})
                ctx.close()
                b.close()
            except Exception as e:
                rows.append({"how": f"browser: {mode}", "status": None, "title": "", "verdict": f"error: {e.__class__.__name__}: {str(e)[:80]}"})
    host = urlparse(url).hostname
    print(f"\nDiagnosis for {url}")
    print(f"{'how':<34} {'HTTP':<5} {'verdict':<26} title / user agent")
    for r in rows:
        extra = r.get("title", "")
        if "ua" in r:
            extra += f"  | UA: {r['ua'][:70]}  | webdriver={r['webdriver']}"
        print(f"{r['how']:<34} {str(r['status']):<5} {r['verdict']:<26} {extra}")
    out = Path(opts.out) / "diagnose"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{host}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps({"url": url, "rows": rows}, indent=2), encoding="utf-8")
    print(f"saved: {path}")
    return rows
