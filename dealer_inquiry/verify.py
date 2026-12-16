"""Submit the filled form and decide, from what the site shows, whether it confirmed receipt."""
import re
import time

from . import forms, js, rules

CONFIRMED = "CONFIRMED"
SUBMITTED_UNCONFIRMED = "SUBMITTED_UNCONFIRMED"
REJECTED = "REJECTED"
BLOCKED = "BLOCKED"
NO_INVENTORY = "NO_INVENTORY"
NO_FORM = "NO_FORM"
ERROR = "ERROR"

EXIT_CODES = {CONFIRMED: 0, SUBMITTED_UNCONFIRMED: 2, REJECTED: 3, BLOCKED: 4, NO_INVENTORY: 5, NO_FORM: 6, ERROR: 1}


def all_text(page) -> str:
    parts = []
    for frame in page.frames:
        try:
            if not frame.is_detached():
                parts.append(frame.evaluate(js.DEEP_TEXT) or "")
        except Exception:
            pass
    return "\n".join(parts)


def _matches(rx, text):
    return [m.group(0) for m in rx.finditer(text)]


def _sentence_around(text, phrase):
    i = text.find(phrase)
    if i < 0:
        return phrase
    start = max(text.rfind("\n", 0, i), text.rfind(". ", 0, i - 1), 0)
    end_candidates = [x for x in (text.find("\n", i + len(phrase)), text.find(". ", i + len(phrase))) if x > 0]
    end = min(end_candidates) if end_candidates else min(len(text), i + 200)
    return re.sub(r"\s+", " ", text[start:end + 1]).strip(" .\n")[:300]


def new_confirmation(before: str, after: str):
    """Confirmation phrases that appear more often after the submit than before it."""
    b = _matches(rules.CONFIRM_STRONG, before)
    a = _matches(rules.CONFIRM_STRONG, after)
    for phrase in set(a):
        if a.count(phrase) > b.count(phrase):
            return _sentence_around(after, phrase)
    return None


def new_weak_confirmation(before: str, after: str):
    b = _matches(rules.CONFIRM_WEAK, before.lower())
    a = _matches(rules.CONFIRM_WEAK, after.lower())
    for phrase in set(a):
        if a.count(phrase) > b.count(phrase):
            return _sentence_around(after.lower(), phrase)
    return None


def captcha_visible(page) -> bool:
    for frame in page.frames:
        try:
            if rules.CAPTCHA_FRAME.search(frame.url or "") and frame.frame_element().is_visible():
                el = frame.frame_element()
                box = el.bounding_box()
                if box and box["width"] > 60 and box["height"] > 60:
                    return True
        except Exception:
            pass
    return False


def click_submit(f, page, ev):
    """Click the form's submit button the way a person would. If the click can't land, find out
    why (disabled button, or another element on top of it) and log that before falling back."""
    frame = f["frame"]
    if not f.get("submit"):
        # No visible button: use implicit submission (Enter in a text field), as a keyboard user would.
        email = next((x for x in f["fields"] if x["kind"] == "email"), None)
        if email:
            frame.locator(email["sel"]).first.press("Enter")
            ev.log("  no submit button found; pressed Enter in the email field")
            return "Enter key"
        return None
    sel = f["submit"]["sel"]
    loc = frame.locator(sel).first
    try:
        loc.scroll_into_view_if_needed(timeout=3000)
    except Exception:
        pass
    try:
        loc.click(timeout=6000)
        return "click"
    except Exception as e:
        first = str(e).strip().splitlines()
        ev.log(f"  click on submit did not land: {' / '.join(x.strip() for x in first[:4])[:300]}")
    try:
        cover = frame.evaluate(js.WHAT_COVERS, sel)
    except Exception:
        cover = {}
    ev.log(f"  submit button check: {cover}")
    if cover.get("disabled"):
        ev.log("  the submit button is disabled; waiting a few seconds for the form to enable it")
        try:
            loc.click(timeout=5000)
            return "click"
        except Exception:
            ev.log("  the submit button stayed disabled: the form did not accept the input, so it is not forced")
            return None
    if cover.get("covered") and cover.get("safeToHide"):
        n = frame.evaluate(js.HIDE_COVER)
        ev.log(f"  hid {n} overlay layer(s) sitting on top of the submit button ({cover.get('layer')})")
        try:
            loc.click(timeout=5000)
            return "click (after hiding overlay)"
        except Exception as e:
            ev.log(f"  click still failed: {str(e).splitlines()[0][:200]}")
    # A force-click lands on whatever is on top, so dispatch the click on the button itself instead.
    try:
        if frame.evaluate(js.DOM_CLICK, sel):
            return "DOM click on the button"
    except Exception:
        pass
    try:
        how = frame.evaluate(js.REQUEST_SUBMIT, f["sel"])
        return f"native {how}"
    except Exception as e:
        ev.log(f"  native submit failed: {e}")
        return None


def _form_posts(posts, site_url):
    """Split POSTs into likely form handlers and tracking beacons."""
    from .inventory import same_site
    handlers, beacons = [], []
    for p in posts:
        if rules.TRACKER_HOSTS.search(p["url"]):
            beacons.append(p)
        elif same_site(p["url"], site_url) or rules.FORM_HANDLER.search(p["url"].split("?")[0]):
            handlers.append(p)
        else:
            beacons.append(p)
    return handlers, beacons


def submit_and_verify(page, f, dealer_zip, ev, wait_s: int = 25):
    """Submit and watch for confirmation. Returns a result dict fragment."""
    out = {"submit_attempts": [], "network": [], "dialogs": [], "confirmation_text": None, "errors": []}
    posts = []

    def on_response(resp):
        try:
            if resp.request.method in ("POST", "PUT"):
                posts.append({"url": resp.url[:200], "status": resp.status, "t": round(time.time(), 1)})
        except Exception:
            pass

    def on_dialog(d):
        out["dialogs"].append(d.message)
        try:
            d.accept()
        except Exception:
            pass

    page.on("response", on_response)
    page.on("dialog", on_dialog)
    url_before = page.url
    try:
        for step in range(4):
            before = all_text(page)
            pre_errors = set(_form_state(f)["errors"])
            how = click_submit(f, page, ev)
            t_click = time.time()
            btn = (f.get("submit") or {}).get("text", "")
            out["submit_attempts"].append({"step": step + 1, "how": how, "button": btn})
            if how is None:
                out["result"] = REJECTED
                out["reason"] = "the form could not be submitted (its submit button stayed disabled or was missing)"
                ev.log(f"  could not submit: {out['reason']}")
                return out
            ev.log(f"  submitted (step {step + 1}) via {how} on button '{btn}'")
            verdict = None
            frames_before = {fr.url for fr in page.frames}
            deadline = time.time() + wait_s
            while time.time() < deadline:
                page.wait_for_timeout(1000)
                after = all_text(page)
                conf = new_confirmation(before, after)
                if conf:
                    verdict = ("confirmed", conf)
                    break
                for msg in out["dialogs"]:
                    if rules.CONFIRM_STRONG.search(msg) or rules.CONFIRM_WEAK.search(msg):
                        verdict = ("confirmed", f"browser dialog: {msg}")
                        break
                if verdict:
                    break
                ty = [fr for fr in page.frames if fr.url not in frames_before and rules.THANKYOU_URL.search(fr.url or "")]
                if ty and time.time() - t_click > 3:
                    try:
                        ty_text = ty[0].evaluate(js.DEEP_TEXT) or ""
                    except Exception:
                        ty_text = ""
                    m = rules.CONFIRM_STRONG.search(ty_text) or rules.CONFIRM_WEAK.search(ty_text)
                    shown = _sentence_around(ty_text, m.group(0)) if m else "(page text not readable)"
                    verdict = ("confirmed", f"site opened its thank-you page {ty[0].url[:120]}: {shown}")
                    break
                if page.url != url_before and rules.THANKYOU_URL.search(page.url):
                    weak = new_weak_confirmation(before, after)
                    if weak:
                        verdict = ("confirmed", f"{weak} (redirected to {page.url})")
                        break
                state = _form_state(f)
                fresh = [e for e in state["errors"] if e not in pre_errors and rules.ERROR_TEXT.search(e)]
                if not state["gone"] and (fresh or state["invalid"]) and time.time() - t_click > 4:
                    verdict = ("errors", fresh or [f"fields marked invalid: {state['invalid']}"])
                    break
                if (state["gone"] or not state["visible"]) and time.time() - t_click > 2:
                    weak = new_weak_confirmation(before, after)
                    if weak:
                        verdict = ("confirmed", weak)
                        break
                if captcha_visible(page) and time.time() - t_click > 4:
                    verdict = ("captcha", None)
                    break
            out["network"] = [p for p in posts if p["t"] >= t_click - 1]
            if verdict and verdict[0] == "confirmed":
                out["result"] = CONFIRMED
                out["confirmation_text"] = verdict[1]
                ev.log(f"  CONFIRMED: \"{verdict[1]}\"")
                return out
            if verdict and verdict[0] == "captcha":
                out["result"] = BLOCKED
                out["reason"] = "a CAPTCHA challenge appeared after submit (the tool does not solve CAPTCHAs)"
                return out
            if verdict and verdict[0] == "errors":
                out["errors"] = verdict[1]
                ev.log(f"  site showed errors: {verdict[1]}")
                out["result"] = REJECTED
                out["reason"] = "the form showed validation errors: " + " | ".join(verdict[1])[:300]
                return out
            # No confirmation yet. A multi-step form shows new empty fields: fill them and continue.
            # Only follow a multi-step form when the button we pressed was a "next step" button.
            # A different form popping up after a real submit (a chat or promo pop-up) is not a next step.
            stepped = re.search(r"next|continue|proceed|step|get started", btn or "", re.I)
            nxt = forms.best_form(page) if stepped else None
            if nxt and nxt["submit"] and _has_unfilled(nxt):
                ev.log(f"  form moved to another step: {forms.describe(nxt)}")
                forms.fill_form(nxt, dealer_zip, ev)
                f = nxt
                continue
            break
        handlers, beacons = _form_posts(out["network"], page.url)
        out["form_posts"], out["tracking_posts"] = handlers, beacons
        ok = [p for p in handlers if 200 <= p["status"] < 400]
        out["result"] = SUBMITTED_UNCONFIRMED
        if ok:
            out["reason"] = (f"the form posted to the dealer ({ok[-1]['status']} from {ok[-1]['url'][:80]}) "
                             "but no confirmation text appeared")
        elif handlers:
            out["reason"] = f"the form post failed ({handlers[-1]['status']} from {handlers[-1]['url'][:80]})"
        else:
            out["reason"] = ("the submit was triggered but no request reached a form handler and no confirmation appeared"
                             + (f" (only tracking beacons: {', '.join(sorted({b['url'].split('/')[2] for b in beacons}))[:120]})" if beacons else ""))
        return out
    finally:
        try:
            page.remove_listener("response", on_response)
            page.remove_listener("dialog", on_dialog)
        except Exception:
            pass


def _form_state(f):
    try:
        return f["frame"].evaluate(js.FORM_ERRORS, f["sel"])
    except Exception:
        return {"gone": True, "visible": False, "errors": [], "invalid": []}


def _has_unfilled(f):
    for fld in f["fields"]:
        if fld["kind"] in ("first", "last", "name", "email", "phone") and not fld["value"]:
            return True
    return False
