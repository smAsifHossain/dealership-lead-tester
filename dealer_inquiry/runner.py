"""One end-to-end run: homepage -> new inventory -> vehicle page -> inquiry -> verdict."""
import re
import traceback
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

from . import js, browser, forms, inventory, rules, site, verify
from .browser import Blocked
from .evidence import Evidence


class NoInventory(Exception):
    pass


class NoForm(Exception):
    pass


def normalize(url: str) -> str:
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def run_site(url: str, opts) -> dict:
    """Run one site. Mode 'auto' starts with the clean headless browser and, only if a bot wall
    stops it before anything was submitted, tries again once in a visible browser window."""
    url = normalize(url)
    host = urlparse(url).hostname or "site"
    ev = Evidence(Path(opts.out), host, verbose=not opts.quiet)
    modes = ["clean", "headed"] if opts.mode == "auto" else [opts.mode]
    attempts = []
    result = None
    for i, mode in enumerate(modes):
        if i:
            ev.log(f"--- blocked before submitting; escalating to '{mode}' browser mode ---")
        result = _attempt(url, mode, ev, opts)
        attempts.append({"mode": mode, "result": result["result"], "reason": result.get("reason")})
        if result["result"] != verify.BLOCKED or result.get("submit_attempts"):
            break  # never retry once a form has been submitted
    result["mode"] = opts.mode
    result["attempts"] = attempts
    ev.save(result)
    return result


def _attempt(url, mode, ev, opts) -> dict:
    result = {"input_url": url, "browser_mode": mode, "result": None, "reason": None, "platform": None,
              "dealer_zip": None, "zip_source": None, "inventory_url": None, "vehicle_url": None,
              "vehicle_text": None, "form": None, "filled": [], "confirmation_text": None}
    with sync_playwright() as pw:
        b, context = browser.launch(pw, mode)
        ev.log(f"browser mode '{mode}': {getattr(b, '_dli_channel', '?')} {b.version}"
               + (f" (could not start: {b._dli_launch_errors})" if getattr(b, "_dli_launch_errors", None) else ""))
        result["browser"] = f"{getattr(b, '_dli_channel', '?')} {b.version}"
        if opts.trace:
            context.tracing.start(screenshots=True, snapshots=True)
        page = context.new_page()
        page.set_default_timeout(15000)
        try:
            _run(page, context, url, ev, result, opts)
        except Blocked as e:
            result["result"], result["reason"] = verify.BLOCKED, str(e)
        except NoInventory as e:
            result["result"], result["reason"] = verify.NO_INVENTORY, str(e)
        except NoForm as e:
            result["result"], result["reason"] = verify.NO_FORM, str(e)
        except Exception as e:
            result["result"] = verify.ERROR
            result["reason"] = f"{e.__class__.__name__}: {str(e)[:300]}"
            result["traceback"] = traceback.format_exc()
            ev.shot(page, "error")
            ev.html(page, "error")
        finally:
            ev.log(f"RESULT ({mode}) {result['result']}: {result.get('confirmation_text') or result.get('reason') or ''}")
            if opts.trace:
                try:
                    context.tracing.stop(path=str(ev.dir / f"trace-{mode}.zip"))
                except Exception:
                    pass
            context.close()
            b.close()
    return result


def _run(page, context, url, ev, result, opts):
    # 1. homepage (with fallbacks for a broken certificate or a host that only works with/without www)
    _open_homepage(page, url, ev, opts)
    browser.dismiss_overlays(page, ev)
    ev.shot(page, "homepage")
    facts = site.read_facts(page)
    result["platform"] = site.detect_platform(facts)
    z, src = site.find_zip(facts)
    result["dealer_zip"], result["zip_source"] = z, src
    ev.log(f"platform: {result['platform']}; dealer ZIP: {z} ({src})")

    # 2. new-vehicle inventory
    cands = inventory.inventory_candidates(page, page.url, result["platform"])
    ev.log("inventory candidates: " + "; ".join(f"{u} [{s:.0f}, {r}]" for u, s, r in cands[:6]))
    vdps = []
    tried = 0
    for cand_url, score, why in cands:
        if tried >= opts.max_inventory_tries:
            break
        tried += 1
        try:
            resp = browser.goto(page, cand_url, ev, "inventory", opts.timeout)
        except Blocked:
            raise
        except Exception as e:
            ev.log(f"  could not open: {e.__class__.__name__}")
            continue
        if resp is not None and resp.status >= 400:
            continue
        browser.dismiss_overlays(page, ev)
        vdps = inventory.vehicle_links(page, limit=opts.max_vehicles + 2)
        ev.log(f"  found {len(vdps)} vehicle links")
        if vdps:
            result["inventory_url"] = page.url
            result["inventory_reason"] = why
            ev.shot(page, "inventory")
            break
    if not vdps:
        ev.shot(page, "inventory-not-found")
        raise NoInventory(f"no page with new-vehicle listings found after trying {tried} candidates")

    # 3 + 4. vehicle page and inquiry; try another vehicle if a page has no usable form
    last_reason = None
    for href, text, sc in vdps[:opts.max_vehicles]:
        browser.goto(page, href, ev, "vehicle", opts.timeout)
        result["vehicle_url"], result["vehicle_text"] = page.url, text
        browser.dismiss_overlays(page, ev)
        ev.shot(page, "vehicle")
        if not result["dealer_zip"]:
            z, src = site.find_zip(site.read_facts(page))
            if z:
                result["dealer_zip"], result["zip_source"] = z, f"vehicle page {src}"
        try:
            f = open_inquiry_form(page, context, href, ev)
        except NoForm as e:
            last_reason = str(e)
            ev.log(f"  {e}; trying another vehicle")
            ev.html(page, "vehicle-no-form")
            continue
        result["form"] = forms.describe(f)
        ev.log(f"using {result['form']}")
        fpage = f["frame"].page  # the form may live in a new tab
        result["form_page_url"] = fpage.url
        result["filled"] = forms.fill_form(f, result["dealer_zip"], ev)
        ev.shot(fpage, "form-filled")
        if opts.dry_run:
            result["result"], result["reason"] = "DRY_RUN", "form filled, not submitted (--dry-run is for debugging only)"
            return
        out = verify.submit_and_verify(fpage, f, result["dealer_zip"], ev, wait_s=opts.confirm_wait)
        ev.shot(fpage, "after-submit")
        ev.shot(fpage, "after-submit-full", full=True)
        if out["result"] != verify.CONFIRMED:
            ev.html(fpage, "after-submit")
        result.update({k: v for k, v in out.items() if k != "result"})
        result["result"] = out["result"]
        return  # exactly one inquiry per run
    raise NoForm(last_reason or "no usable inquiry form on the vehicle pages tried")


def _host_variants(url):
    u = urlparse(url)
    host = u.hostname or ""
    alt = host[4:] if host.startswith("www.") else "www." + host
    yield url
    yield u._replace(netloc=alt).geturl()
    yield u._replace(scheme="http").geturl()
    yield u._replace(scheme="http", netloc=alt).geturl()


def _open_homepage(page, url, ev, opts):
    last = None
    for variant in _host_variants(url):
        try:
            return browser.goto(page, variant, ev, "homepage", opts.timeout)
        except Blocked:
            raise
        except Exception as e:
            msg = str(e)
            if not re.search(r"ERR_CERT|ERR_NAME_NOT_RESOLVED|ERR_SSL|ERR_CONNECTION|ERR_TIMED_OUT|SEC_ERROR|chrome-error|interrupted by another navigation", msg):
                raise
            last = e
            ev.log(f"  {msg.splitlines()[0][:120]}; trying another form of the address")
    raise last



VEHICLE_HINT = re.compile(r"vin|vehicle|itemid|stock|model|inventory|/new/|eprice|e-price", re.I)


def _cta_stays_with_vehicle(cta, vdp_url, ev, tried) -> bool:
    """A plain link to another page (a general Contact Us page) is not an inquiry about this vehicle."""
    href = cta.get("href") or ""
    if not href or href.startswith(("#", "javascript")) or cta.get("target") == "dialog":
        return True
    u, v = urlparse(href), urlparse(vdp_url)
    if not u.scheme.startswith("http") or (u.path == v.path and u.netloc == v.netloc):
        return True
    if VEHICLE_HINT.search(href) or rules.VIN_RE.search(href):
        return True
    if cta["text"].lower() not in tried:
        ev.log(f"  skipping '{cta['text']}': it leads to {u.path or '/'}, a page not about this vehicle")
        tried.add(cta["text"].lower())
    return False

def open_inquiry_form(page, context, vdp_url, ev):
    """Return a fillable lead form for this vehicle: inline, or behind a call-to-action button."""
    inline = forms.find_forms(page)
    inline_best = inline[0] if inline else None
    if inline_best:
        ev.log(f"  inline candidate: {forms.describe(inline_best)}")
    if inline_best and inline_best["score"] >= forms.MIN_SCORE + 3:
        return inline_best

    ctas = forms.find_ctas(page)
    ev.log("  calls to action: " + ", ".join(f"'{c['text']}'" for c in ctas[:8]) if ctas else "  no calls to action found")
    tried = set()
    for i in range(6):
        # look again each time: going back to the vehicle page re-renders it and old button marks are gone
        ctas = [c for c in (forms.find_ctas(page) if i else ctas) if c["text"].lower() not in tried]
        ctas = [c for c in ctas if _cta_stays_with_vehicle(c, vdp_url, ev, tried)]
        if not ctas:
            break
        cta = ctas[0]
        tried.add(cta["text"].lower())
        n_pages = len(context.pages)
        frame = cta["frame"]
        loc = frame.locator(cta["sel"]).first
        try:
            loc.scroll_into_view_if_needed(timeout=3000)
            loc.click(timeout=5000)
        except Exception as e:
            # something lies over the button (chat bubble, cookie bar, half-closed modal): let the page click it
            try:
                if not frame.evaluate(js.DOM_CLICK, cta["sel"]):
                    raise RuntimeError("button went away")
            except Exception as e2:
                ev.log(f"  could not click '{cta['text']}': {e.__class__.__name__}, then {e2.__class__.__name__}")
                continue
        ev.log(f"  clicked '{cta['text']}'" + (" (inside an iframe)" if cta.get("in_frame") else ""))
        target, f = page, None
        # forms behind a button often load late (modal fetch, iframe), so poll instead of one fixed wait
        for _ in range(8):
            page.wait_for_timeout(1000)
            if len(context.pages) > n_pages:  # opened in a new tab
                target = context.pages[-1]
                browser.settle(target)
            f = forms.best_form(target)
            if f:
                break
        if f:
            if target is not page:
                ev.log(f"  the form opened in a new tab: {target.url}")
            return f
        ev.shot(target, f"cta-{i + 1}-no-form")
        # not this one: close whatever opened and go back to the vehicle page
        if target is not page:
            try:
                target.close()
            except Exception:
                pass
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
        if page.url.split("#")[0] != vdp_url.split("#")[0]:
            page.goto(vdp_url, wait_until="domcontentloaded")
            browser.settle(page)
    if inline_best and inline_best["score"] >= forms.MIN_SCORE:
        return inline_best
    raise NoForm("no usable inquiry form found on the vehicle page")
