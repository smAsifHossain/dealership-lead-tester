"""Find the new-vehicle inventory page and pick vehicle detail pages from it."""
from urllib.parse import urljoin, urlparse

from . import js, rules


def site_key(host: str) -> str:
    """Registered-domain approximation: the last two labels of the host."""
    parts = (host or "").lower().split(".")
    return ".".join(parts[-2:])


def same_site(url: str, base: str) -> bool:
    return site_key(urlparse(url).hostname or "") == site_key(urlparse(base).hostname or "")


def collect_links(page):
    try:
        return page.evaluate(js.COLLECT_LINKS) or []
    except Exception:
        return []


def score_inventory_link(link: dict) -> float:
    href = link["href"]
    if href.startswith(("javascript:", "mailto:", "tel:")):
        return -99
    path_q = urlparse(href).path.lower() + "?" + urlparse(href).query.lower()
    text = f"{link.get('text', '')} {link.get('aria', '')}".lower().strip()
    s = 0.0
    for rx, pts in rules.INV_TEXT_SCORES:
        if rx.search(text):
            s += pts
            break
    for rx, pts in rules.INV_URL_SCORES:
        if rx.search(path_q):
            s += pts
            break
    if rules.INV_PENALTY.search(text) or rules.INV_PENALTY.search(path_q):
        s -= 12
    if len(text) > 40:  # long promotional text, not a nav item
        s -= 3
    # make- or model-filtered results are fine, but the plain listing is better
    if urlparse(href).query:
        s -= 1
    return s


def inventory_candidates(page, home_url: str, platform: str, limit: int = 6):
    """Ranked list of (url, score, reason) to try as the new-inventory page."""
    links = collect_links(page)
    scored = {}
    for link in links:
        href = link["href"].split("#")[0]
        if not href or not same_site(href, home_url):
            continue
        sc = score_inventory_link(link)
        if sc <= 4:
            continue
        if href not in scored or scored[href][0] < sc:
            scored[href] = (sc, f"homepage link '{link.get('text') or link.get('aria')}'")
    ranked = sorted(((u, s, r) for u, (s, r) in scored.items()), key=lambda x: -x[1])[:limit]
    seen = {u.rstrip("/") for u, _, _ in ranked}
    base = f"{urlparse(page.url).scheme}://{urlparse(page.url).netloc}"
    guesses = rules.PLATFORM_INVENTORY_PATHS.get(platform, []) + rules.COMMON_INVENTORY_PATHS
    for path in guesses:
        u = urljoin(base, path)
        if u.rstrip("/") not in seen:
            seen.add(u.rstrip("/"))
            why = f"{platform} default path" if path in rules.PLATFORM_INVENTORY_PATHS.get(platform, []) else "common path guess"
            ranked.append((u, 0, why))
    return ranked


def _looks_like_vin(s: str) -> bool:
    digits = sum(c.isdigit() for c in s)
    letters = sum(c.isalpha() for c in s)
    return digits >= 4 and letters >= 2


def score_vdp_link(link: dict, page_url: str) -> float:
    href = link["href"].split("#")[0]
    u = urlparse(href)
    path = u.path
    if not path or path.rstrip("/") == urlparse(page_url).path.rstrip("/"):
        return -99
    full = path + "?" + u.query
    if rules.VDP_EXCLUDE.search(full):
        return -99
    s = 0.0
    vin = [m for m in rules.VIN_RE.findall(full) if _looks_like_vin(m)]
    if vin:
        s += 5
    for rx, pts in rules.VDP_PATTERNS:
        if rx.search(path):
            s += pts
            break
    if "new" in path.lower():
        s += 2
    card = link.get("card", "")
    if rules.VDP_EXCLUDE.search(link.get("text", "")):
        return -99
    if card and rules.VDP_SKIP_CARD.search(card):
        s -= 3
    if not link.get("visible"):
        s -= 1
    return s


def vehicle_links(page, limit: int = 5):
    """Distinct vehicle detail URLs on an inventory page, best first."""
    try:
        page.evaluate(js.SCROLL_PAGE)
    except Exception:
        pass
    links = collect_links(page)
    best = {}
    for link in links:
        if not same_site(link["href"], page.url):
            continue
        sc = score_vdp_link(link, page.url)
        if sc < 5:
            continue
        key = urlparse(link["href"]).path.rstrip("/").lower()
        if key not in best or best[key][0] < sc:
            best[key] = (sc, link["order"], link["href"].split("#")[0], link.get("text", ""))
    ranked = sorted(best.values(), key=lambda x: (-x[0], x[1]))
    return [(href, text, sc) for sc, _, href, text in ranked[:limit]]
