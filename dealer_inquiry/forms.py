"""Find the vehicle-inquiry form (in the page, an iframe, a modal or a shadow root) and fill it."""
import itertools
import re

from . import js, rules

_token = itertools.count(1)

VEHICLE_CONTEXT = re.compile(r"availab|e-?price|price|this vehicle|vin\b|stock|interested|inquir|request|more info|quote|"
                             r"question|test drive|contact", re.I)
WRONG_CONTEXT = re.compile(r"newsletter|subscribe|sign up for|career|employment|job|credit app|finance application|"
                           r"show my payments|payment calculator|estimate (your|my) payment|"
                           r"trade[- ]?in value|value your trade|service appointment|parts request|log ?in|create account", re.I)

MIN_SCORE = 7


def score_form(f: dict) -> float:
    k = f["kinds"]
    s = 0.0
    s += 3 if k.get("email") else 0
    s += 3 if k.get("phone") else 0
    s += 3 if k.get("first") else 0
    s += 2 if k.get("last") else 0
    s += 3 if k.get("name") else 0
    s += 1 if k.get("comments") else 0
    s += 1 if k.get("zip") else 0
    if not (k.get("first") or k.get("name")):
        s -= 6
    if k.get("password"):
        s -= 30
    if k.get("search"):
        s -= 4
    if not f.get("submit"):
        s -= 8
    elif re.search(r"payment|calculat|trade|financ", f["submit"].get("text", "")):
        s -= 8
    ctx = f.get("context", "")
    if VEHICLE_CONTEXT.search(ctx):
        s += 3
    if WRONG_CONTEXT.search(ctx):
        s -= 6
    if f.get("inDialog"):
        s += 1
    return s


def find_forms(page):
    """All candidate forms across every frame, best first. Each item keeps a reference to its frame."""
    found = []
    for frame in page.frames:
        try:
            if frame.is_detached():
                continue
            tok = f"t{next(_token)}"
            res = frame.evaluate(js.FIND_FORMS, tok) or []
        except Exception:
            continue
        for f in res:
            f["frame"] = frame
            f["frame_url"] = frame.url
            f["score"] = score_form(f)
            found.append(f)
    found.sort(key=lambda f: -f["score"])
    return found


def best_form(page):
    forms = find_forms(page)
    return forms[0] if forms and forms[0]["score"] >= MIN_SCORE else None


def find_ctas(page):
    """Call-to-action buttons in the page and in its frames (some lead widgets live in an iframe)."""
    out = []
    for i, frame in enumerate(page.frames):
        try:
            tok = f"c{next(_token)}"
            found = frame.evaluate(js.FIND_CTAS, [tok, rules.CTA_PRIORITY, rules.CTA_EXCLUDE]) or []
        except Exception:
            continue
        for c in found:
            c["frame"] = frame
            c["in_frame"] = i > 0
            out.append(c)
    out.sort(key=lambda c: (c["pri"], c["in_frame"], c["top"]))
    seen, uniq = set(), []
    for c in out:
        k = (c["pri"], c["text"].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    return uniq


def describe(f: dict) -> str:
    kinds = ",".join(sorted(k for k in f["kinds"] if k not in ("other",)))
    where = "iframe " + f["frame_url"][:80] if f["frame"].parent_frame else "page"
    return f"form [{kinds}] score={f['score']:.0f} in {where}, submit='{(f.get('submit') or {}).get('text', '')}'"


# ---------------------------------------------------------------- filling
def _type_value(loc, value: str):
    # fill() focuses the field itself, so a chat bubble lying over the field can't swallow a click
    loc.fill(value, timeout=5000)


def _fill_text(frame, field, value, ev):
    loc = frame.locator(field["sel"]).first
    try:
        loc.scroll_into_view_if_needed(timeout=3000)
    except Exception:
        pass
    try:
        _type_value(loc, value)
    except Exception:
        loc.fill(value, force=True)
    try:
        got = loc.input_value(timeout=2000)
    except Exception:
        got = None
    if field["kind"] == "phone":
        digits = re.sub(r"\D", "", got or "")
        if digits[-10:] != rules.LEAD["phone_digits"]:
            # masked phone inputs mangle pasted text: type the digits one by one instead
            loc.focus()
            loc.fill("")
            loc.press_sequentially(rules.LEAD["phone_digits"], delay=60)
            got = loc.input_value()
            ev.log(f"  phone field is masked, typed digits one at a time -> '{got}'")
    elif got is not None and got != value:
        loc.focus()
        loc.fill("")
        loc.press_sequentially(value, delay=25)
        got = loc.input_value()
    try:
        loc.evaluate("el => el.dispatchEvent(new Event('blur', {bubbles: true}))")
    except Exception:
        pass
    return got


def _tick(loc):
    """Tick a checkbox/radio. Styled ones hide the real input, so fall back to its label, then to
    setting it directly with the same events a click would send."""
    try:
        loc.scroll_into_view_if_needed(timeout=2000)
    except Exception:
        pass
    for attempt in (lambda: loc.check(timeout=3000),
                    lambda: loc.evaluate("el => (el.closest('label') || (el.id && document.querySelector('label[for=\"' + el.id + '\"]')) || el).click()"),
                    lambda: loc.evaluate("el => { el.checked = true; el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); }")):
        try:
            attempt()
            if loc.is_checked():
                return True
        except Exception:
            continue
    return False


def _pick_option(options, desc):
    real = [o for o in options if o["value"] and not re.match(r"^\s*(-+|select|choose|please|\*)", o["text"], re.I)]
    if not real:
        return None
    for o in real:
        if re.search(r"e-?mail", o["text"], re.I):
            return o
    return real[0]


def _appointment_value(kind: str, desc: str) -> str:
    """A weekday a few days out, late morning, in the format the field asks for."""
    import datetime as dt
    day = dt.date.today() + dt.timedelta(days=3)
    while day.weekday() >= 5:  # dealers are busiest or closed at weekends
        day += dt.timedelta(days=1)
    if kind == "time_native":
        return "11:00"
    if kind == "date_native":
        return day.isoformat()
    if kind == "datetime_native":
        return day.isoformat() + "T11:00"
    if re.search(r"yyyy-mm-dd", desc):
        return day.isoformat()
    if re.search(r"dd/mm", desc):
        return day.strftime("%d/%m/%Y")
    return day.strftime("%m/%d/%Y")


def fill_form(f: dict, dealer_zip: str, ev):
    """Fill every field we recognise. Returns a list of (field, value) for the report."""
    frame = f["frame"]
    filled = []
    radios_done = set()
    values = {
        "first": rules.LEAD["first"], "last": rules.LEAD["last"], "name": rules.LEAD["name"],
        "email": rules.LEAD["email"], "phone": rules.LEAD["phone"], "comments": rules.LEAD["comments"],
    }
    for field in f["fields"]:
        k = field["kind"]
        try:
            if k in values and field["tag"] != "select":
                if k == "comments" and field["tag"] != "textarea" and not field["required"]:
                    continue
                if field["value"] and k == "comments":
                    continue  # keep a prefilled vehicle message
                got = _fill_text(frame, field, values[k], ev)
                filled.append((k, field["desc"][:50], got))
            elif k in ("date", "date_native", "datetime_native", "time_native"):
                if not field["required"]:
                    continue
                got = _fill_text(frame, field, _appointment_value(k, field["desc"]), ev)
                try:
                    frame.locator(field["sel"]).first.press("Escape", timeout=2000)  # close a date picker pop-up
                except Exception:
                    pass
                filled.append((k, field["desc"][:50], got))
            elif k == "zip":
                if dealer_zip:
                    got = _fill_text(frame, field, dealer_zip, ev)
                    filled.append(("zip", field["desc"][:50], got))
                else:
                    ev.log("  form has a ZIP field but the dealer ZIP is unknown; leaving it empty")
            elif k == "select":
                if field["value"] and not re.match(r"^\s*(-+|select|choose)", field["value"], re.I):
                    continue
                if not field["required"] and not re.search(r"contact|prefer|method|reach", field["desc"]):
                    continue
                o = _pick_option(field.get("options") or [], field["desc"])
                if o:
                    frame.locator(field["sel"]).first.select_option(value=o["value"], timeout=5000)
                    filled.append(("select", field["desc"][:50], o["text"]))
            elif k == "checkbox":
                consent = re.search(r"agree|consent|terms|privacy|acknowledge|accept|authori[sz]e", field["desc"])
                if (field["required"] or consent) and not field["checked"]:
                    _tick(frame.locator(field["sel"]).first)
                    filled.append(("checkbox", field["desc"][:50], "checked"))
            elif k == "radio":
                group = field["name"] or field["sel"]
                if group in radios_done:
                    continue
                group_fields = [x for x in f["fields"] if x["kind"] == "radio" and (x["name"] or x["sel"]) == group]
                if any(x["checked"] for x in group_fields):
                    radios_done.add(group)
                    continue
                # Answer every unanswered radio question; many forms mark the group required only in
                # its legend text. Prefer "email" for contact method and "No" for yes/no questions.
                choice = (next((x for x in group_fields if re.search(r"e-?mail", x["desc"])), None)
                          or next((x for x in group_fields if re.search(r"(^|\s)no(\s|$)", x["desc"])), None)
                          or group_fields[0])
                _tick(frame.locator(choice["sel"]).first)
                radios_done.add(group)
                filled.append(("radio", choice["desc"][:50], "checked"))
            elif k == "other" and field["required"] and not field["value"] and field["tag"] == "input":
                got = _fill_text(frame, field, "Test", ev)
                filled.append(("other(required)", field["desc"][:50], got))
        except Exception as e:
            ev.log(f"  could not fill {k} ({field['desc'][:40]}): {e.__class__.__name__}: {str(e)[:120]}")
    for k, d, v in filled:
        ev.log(f"  filled {k:<16} {d!r:<52} = {v!r}")
    return filled
