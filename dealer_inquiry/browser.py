"""Browser launch, page settling, overlay dismissal and bot-wall detection."""
import os
import platform

from . import js, rules


class Blocked(Exception):
    """The site refused the automated browser (bot wall, access denied, CAPTCHA)."""


MODES = ("baseline", "clean", "headed")


def _desktop_ua(version: str) -> str:
    """A normal desktop Chrome user agent (used by --diagnose for the plain HTTP probe)."""
    major = (version or "130").split(".")[0]
    osys = platform.system()
    if osys == "Windows":
        plat = "Windows NT 10.0; Win64; x64"
    elif osys == "Darwin":
        plat = "Macintosh; Intel Mac OS X 10_15_7"
    else:
        plat = "X11; Linux x86_64"
    return f"Mozilla/5.0 ({plat}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{major}.0.0.0 Safari/537.36"


def _launch_real_browser(pw, headless: bool):
    """Launch a full browser build (not Playwright's headless shell). Tries Playwright's Chromium,
    then an installed Google Chrome, then Microsoft Edge (always present on Windows). Some locked-down
    Windows setups refuse to start an unsigned chrome.exe, while the signed Chrome/Edge builds start fine."""
    forced = os.environ.get("DLI_CHANNEL")
    channels = [forced] if forced else ["chromium", "chrome", "msedge"]
    errors = []
    for ch in channels:
        try:
            b = pw.chromium.launch(headless=headless, channel=ch,
                                   args=["--disable-blink-features=AutomationControlled"])
            return b, ch, errors
        except Exception as e:
            errors.append(f"{ch}: {str(e).splitlines()[0][:120]}")
    raise RuntimeError("could not start a full browser build; " + " | ".join(errors))


def launch(pw, mode: str):
    """Start a browser in one of three modes.

    baseline  Playwright defaults (version 1). Headless runs Playwright's 'headless shell',
              whose user agent says HeadlessChrome and which sets navigator.webdriver.
    clean     A full browser build in its new headless mode, with its own user agent minus the
              'Headless' marker, US locale/time zone and the automation flag off.
    headed    Same as clean, in a visible window.
    """
    if mode == "baseline":
        browser = pw.chromium.launch(headless=True, channel=os.environ.get("DLI_CHANNEL") or None)
        context = browser.new_context(viewport={"width": 1366, "height": 900})
        browser._dli_channel = "headless-shell"
        return browser, context
    browser, channel, errors = _launch_real_browser(pw, headless=(mode != "headed"))
    browser._dli_channel = channel
    browser._dli_launch_errors = errors
    # Ask the browser for its real user agent and drop only the 'Headless' marker, so the
    # UA, the browser version and the client-hint headers all agree with each other.
    probe = browser.new_context()
    ua = probe.new_page().evaluate("() => navigator.userAgent")
    probe.close()
    ua = ua.replace("HeadlessChrome", "Chrome")
    context = browser.new_context(
        viewport={"width": 1366, "height": 900},
        user_agent=ua,
        locale="en-US",
        timezone_id="America/Chicago",
        extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
    )
    context.add_init_script("Object.defineProperty(Navigator.prototype, 'webdriver', {get: () => undefined})")
    return browser, context


def settle(page, idle_ms: int = 8000):
    """Wait for a JavaScript-heavy page to finish rendering, without hanging on chatty sites."""
    try:
        page.wait_for_load_state("load", timeout=15000)
    except Exception:
        pass
    try:
        page.wait_for_load_state("networkidle", timeout=idle_ms)
    except Exception:
        pass
    page.wait_for_timeout(1200)


def page_text(page) -> str:
    try:
        return page.evaluate("() => document.body ? document.body.innerText : ''") or ""
    except Exception:
        return ""


def detect_block(page, response=None):
    """Return a short description if the page is a bot wall, else None."""
    status = response.status if response is not None else None
    title = ""
    try:
        title = page.title() or ""
    except Exception:
        pass
    body = page_text(page)
    sample = f"{title}\n{body[:4000]}"
    short = len(body.strip()) < 2500
    for vendor, rx in rules.BLOCK_SIGNATURES:
        if short and rx.search(sample):
            return f"{vendor} bot wall (HTTP {status}, title '{title.strip()[:80]}')"
    if status in (403, 429) and short:
        return f"HTTP {status} with a near-empty page (title '{title.strip()[:80]}')"
    try:
        html = page.content()[:200000]
        if short and any(rx.search(html) for _, rx in rules.BLOCK_SIGNATURES[:5]):
            return f"bot-wall script on a near-empty page (HTTP {status})"
    except Exception:
        pass
    return None


def goto(page, url: str, ev, label: str, timeout_s: int = 45, check_block: bool = True):
    ev.log(f"open {label}: {url}")
    resp = page.goto(url, wait_until="domcontentloaded", timeout=timeout_s * 1000)
    settle(page)
    status = resp.status if resp else None
    ev.log(f"  -> HTTP {status}, landed on {page.url}")
    if check_block:
        blk = detect_block(page, resp)
        if blk:
            ev.shot(page, f"{label}-blocked")
            ev.html(page, f"{label}-blocked")
            raise Blocked(f"{label}: {blk}")
    return resp


def dismiss_overlays(page, ev):
    closed = []
    for frame in [page.main_frame]:
        try:
            closed += frame.evaluate(js.DISMISS_OVERLAYS) or []
        except Exception:
            pass
    if closed:
        ev.log(f"  closed overlays: {closed}")
        page.wait_for_timeout(600)
    return closed
