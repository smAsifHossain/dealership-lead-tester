"""Facts about the dealership read from its own pages: website platform and ZIP code."""
import re
from collections import Counter

from . import js, rules

STATES = (r"A[LKZR]|C[AOT]|D[EC]|FL|GA|HI|I[ADLN]|K[SY]|LA|M[ADEINOST]|N[CDEHJMVY]|O[HKR]|PA|RI|S[CD]|T[NX]|UT|V[AT]|W[AIVY]"
          r"|Alabama|Arizona|California|Colorado|Florida|Georgia|Illinois|Indiana|Iowa|Kansas|Kentucky|Michigan|Minnesota"
          r"|Missouri|Nevada|New Jersey|New York|North Carolina|Ohio|Oklahoma|Oregon|Pennsylvania|Tennessee|Texas|Virginia"
          r"|Washington|Wisconsin")
ADDR_ZIP = re.compile(r"\b(?:" + STATES + r")\.?,?\s+(\d{5})(?:-\d{4})?\b")


def read_facts(page) -> dict:
    try:
        return page.evaluate(js.SITE_FACTS) or {}
    except Exception:
        return {}


def detect_platform(facts: dict) -> str:
    html = facts.get("html", "")
    for name, rx in rules.PLATFORM_SIGNATURES:
        if rx.search(html):
            return name
    return "unknown"


def _ld_zips(ld_text: str):
    zips = []
    for m in re.finditer(r'"postalCode"\s*:\s*"?(\d{5})', ld_text):
        zips.append(m.group(1))
    return zips


def find_zip(facts: dict):
    """Return (zip, source) for the dealership, or (None, None)."""
    z = _ld_zips(facts.get("ld", ""))
    if z:
        return Counter(z).most_common(1)[0][0], "structured data (JSON-LD postalCode)"
    for key, label in (("footer", "footer address"), ("body", "page address text")):
        found = ADDR_ZIP.findall(facts.get(key, ""))
        if found:
            return Counter(found).most_common(1)[0][0], label
    m = re.search(r'itemprop="postalCode"[^>]*>\s*(\d{5})', facts.get("html", ""))
    if m:
        return m.group(1), "microdata postalCode"
    return None, None
