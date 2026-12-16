# dealership-lead-tester

Command-line tool that submits a test vehicle inquiry on a car dealership website and reports whether the dealer confirmed receipt.

Project page with the live results: https://smasifhossain.github.io/dealership-lead-tester/

Given only a dealership homepage URL, it:

1. locates the new-vehicle inventory page,
2. selects an in-stock new vehicle and opens its vehicle details page (VDP),
3. finds the inquiry form on that page (inline, in a modal, behind a call-to-action button, or inside an iframe),
4. fills it with the test lead: Test / Lead / 847-654-3210 / test@gmail.com, plus the dealer's ZIP code when the form requires one,
5. submits the form once, and
6. reports the outcome with screenshots, the network activity of the submit, and a JSON record.

No dealer-specific URLs, selectors or scripts are used. All site handling comes from general heuristics collected in [`dealer_inquiry/rules.py`](dealer_inquiry/rules.py). The tool makes no LLM or AI calls at runtime; it is Python and Playwright only.

## Requirements

- Python 3.10 or newer
- A Chromium-based browser. Playwright's bundled Chromium is used when installed; otherwise the tool falls back to an installed Google Chrome, then Microsoft Edge.

## Installation

```powershell
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium
```

On macOS or Linux, create the environment with `python3 -m venv .venv && source .venv/bin/activate` and use `python` in place of `.venv\Scripts\python`.

## Usage

```powershell
# single site
.venv\Scripts\python -m dealer_inquiry https://www.example-dealer.com

# batch: one homepage URL per line, lines starting with # are ignored
.venv\Scripts\python -m dealer_inquiry --batch my-sites.txt --no-trace
```

| Option | Description |
| --- | --- |
| `--mode` | `auto` (default), `clean`, `headed` or `baseline`. See [Bot protection](#main-blocker-bot-protection-on-the-homepage). |
| `--confirm-wait` | Seconds to wait for a confirmation after submitting (default 25). |
| `--max-vehicles` | Vehicle pages to try when one has no usable form (default 3). |
| `--diagnose` | Loads each homepage with several clients and compares the responses. Submits nothing. |
| `--out` | Output folder (default `runs`). |
| `--no-trace` | Skip the Playwright trace file. |
| `--dry-run` | Fill the form without submitting. Debugging only; never reported as a result. |

### Output

Each run writes to `runs/<host>-<timestamp>/`:

- numbered screenshots of each step (homepage, inventory, vehicle page, filled form, after submit),
- `result.json` with the full step log, detected platform, dealer ZIP, form fields filled, and the requests produced by the submit,
- the page HTML whenever a run does not end in a confirmation.

Batch runs also write `runs/summary-<timestamp>.md` and `.csv`.

### Results and exit codes

| Result | Meaning | Exit code |
| --- | --- | --- |
| `CONFIRMED` | After submitting, the site displayed new confirmation text, redirected to a thank-you page, loaded a thank-you iframe, or replaced the form with a thank-you message. The text or URL is recorded. | 0 |
| `SUBMITTED_UNCONFIRMED` | The form was submitted but no confirmation appeared. The record states whether a request reached a dealer form handler or only analytics endpoints. | 2 |
| `REJECTED` | The site responded with a validation error, which is recorded. | 3 |
| `BLOCKED` | A bot-protection page (Akamai, Cloudflare, Imperva, DataDome, PerimeterX) or a CAPTCHA challenge stopped the run. CAPTCHAs are not solved or bypassed. | 4 |
| `NO_INVENTORY` | No new-vehicle inventory or vehicle page was found. | 5 |
| `NO_FORM` | Vehicle pages were found, but none offered a usable inquiry form. | 6 |
| `ERROR` | Any other failure, such as an invalid certificate or an unreachable site. The traceback is saved. | 1 |

A result is only `CONFIRMED` on evidence that appears after the submit. Confirmation-like text already on the page beforehand is recorded first and excluded.

### Tests

```powershell
.venv\Scripts\pip install pytest
.venv\Scripts\python -m pytest tests -q
```

The offline tests run the full flow against two local mock dealer sites that reproduce problems seen on real sites: a modal form behind a non-standard button, a promotional overlay, a phone input mask that corrupts pasted values, a ZIP field declared as `type=tel`, a date field named `comments`, a lead form inside an iframe, and a chat widget covering the submit button.

## Approach

**Homepage.** Loads the URL, retrying the `www`/non-`www` and `http` variants on certificate or DNS errors. Dismisses cookie banners and promotional pop-ups, identifies the website platform (Dealer.com, DealerInspire, DealerOn, Dealer eProcess, Team Velocity, Jazel and others), and reads the dealer ZIP from structured data or the footer address.

**Inventory.** Scores every homepage link by its text and URL, so that "New Inventory" ranks above "New Specials" and used, certified and service links are penalized. Falls back to platform-specific and common inventory paths.

**Vehicle page.** Scrolls the results to trigger lazy loading and scores links by VIN in the URL and known VDP URL patterns. Listings marked in transit, sold or on order are skipped.

**Form discovery.** Searches the page, all iframes and open shadow roots. Fields are classified from their name, id, placeholder, ARIA label, autocomplete attribute and visible label. If no strong inline form exists, call-to-action buttons are tried in priority order (availability, request information, e-price, contact, quote, test drive), and the tool waits up to eight seconds for a form to appear in the page or a new tab. Buttons drawn as plain elements or images are recognized, as are buttons inside third-party widget iframes. Links that leave the vehicle page for an unrelated page, such as a general contact page, are skipped. Trade-in, financing and payment calculator forms are ranked down.

**Filling.** Handles masked phone inputs (falling back to typing digit by digit), date pickers, required consent checkboxes, required dropdowns and required radio groups (email as the contact preference, otherwise "No").

**Submission.** Clicks the form's submit button. If another element covers it, the tool identifies that element and hides it only when it is a fixed overlay separate from the form. Disabled submit buttons are never forced.

**Verification.** Polls for up to 25 seconds for confirmation text, a thank-you redirect, a new thank-you iframe, a browser dialog, validation errors, or a CAPTCHA. Network requests are separated into dealer form-handler requests and analytics or tracking requests, so that tracking traffic is never reported as a submitted lead.

## Live test results

All live runs were made from a residential connection on Windows, using installed Chrome 158 in headless mode. Each run submits at most one inquiry, and no dealer received more than two test inquiries during development. Batch summaries, diagnostic data and a screenshot of every confirmation are in [`evidence/`](evidence/).

**31 dealer sites tested, 23 confirmed.**

### Initial set

| Site | Platform | First run | Final result |
| --- | --- | --- | --- |
| deansellersford.com | Team Velocity | `CONFIRMED` | `CONFIRMED`: "Thank you, your information has been received…" |
| folsomlakehonda.com | Dealer eProcess | `BLOCKED` (Cloudflare) | `CONFIRMED`: "thank you!" |
| gardenstatehonda.com | DealerInspire | `SUBMITTED_UNCONFIRMED` | `CONFIRMED`: "An experienced Internet Manager will contact you shortly" |
| classichondaofmidland.com | Other | `NO_FORM` | `CONFIRMED`: "Thank you for your submission…" |
| delrayhonda.com | Dealer.com | `BLOCKED` (Akamai) | `CONFIRMED`: "Thank you! We have received your information…" |
| tustintoyota.com | DealerInspire | `BLOCKED` (Cloudflare) | `CONFIRMED`: "Your request has been sent" |
| blackwellford.com | Dealer.com | `BLOCKED` (Akamai) | `CONFIRMED`: "Thank you! We have received your information…" |
| fisherhonda.com | DealerInspire | `BLOCKED` (Cloudflare) | `CONFIRMED`: redirect to a thank-you page |
| lindsaychevrolet.com | DealerOn | `SUBMITTED_UNCONFIRMED` | `CONFIRMED`: thank-you iframe `/thankyou.aspx` |
| hondaoffortworth.com | Dealer.com | `BLOCKED` (Akamai) | `REJECTED`: "That email address is already in use" |
| showcasehonda.com | Dealer.com | `BLOCKED` (Akamai) | `REJECTED`: "That email address is already in use" |
| galpinhonda.com | Jazel | `BLOCKED` (Cloudflare) | `SUBMITTED_UNCONFIRMED`: the vehicle page offers a deal builder rather than a lead form |
| hendrickhondava.com | Dealer.com | `BLOCKED` (Akamai) | `SUBMITTED_UNCONFIRMED` |
| autoparkhonda.com | Unknown | `BLOCKED` (Akamai) | `BLOCKED`, including in a visible browser window |
| tirapelliford.com | Unknown | `ERROR` | `ERROR`: invalid certificate, and the HTTP fallback also fails |

First run: 1 of 15 confirmed. Final: 9 of 15.

### Holdout sets

To check that fixes generalized rather than fitting the initial set, three groups of unseen dealer sites were each run once with the code as it stood at that point.

| Set | Sites | Confirmed on first run |
| --- | --- | --- |
| Holdout 1 | suntrupfordkirkwood, fordofclermont, wildehonda, napletonkia, bobutterkia, phillongkia, cioccafordofyork | 3 of 7 (6 of 7 after later fixes) |
| Holdout 2 | lonestar-chevrolet, davischevrolet, keatinghonda, brunswicktoyota, greenwayhyundaiorlando | 4 of 5 |
| Holdout 3 | pattypeckhonda, bergerchevy, toyotaofnorthcharlotte, auburnhonda | 4 of 4 |

Unseen sites, first run: 11 of 16 confirmed. Every fix made after a holdout was a general rule, for example a new call-to-action phrase or handling of required radio groups, and none is specific to a site.

## How results were checked

- A result is based only on what happened after the submit button was clicked. Confirmation text that was already on the page beforehand is recorded first and does not count.
- For every `CONFIRMED` run, the run record stores the confirmation text or thank-you URL, and I compared it with the screenshot taken after the submit. 21 of the 23 screenshots show the confirmation directly. On cioccafordofyork.com the message is above the visible part of the modal, and on lindsaychevrolet.com the thank-you iframe (`/thankyou.aspx` with a lead ID) had loaded but not yet rendered when the screenshot was taken. Both results are backed by the recorded text or URL.
- For `SUBMITTED_UNCONFIRMED` runs, I checked the network log for a request to a dealer form handler. This is how the request first logged as the hendrickhondava.com form post was identified as a tracking beacon.
- `BLOCKED` and `REJECTED` results record the block page title or the site's error message.
- No result was changed by hand. The tables above are taken from the batch summaries in [`evidence/`](evidence/).

## Main blocker: bot protection on the homepage

The first run used Playwright's default headless browser and confirmed 1 of 15 sites. Ten sites returned HTTP 403 from Akamai ("Access Denied") or Cloudflare ("Just a moment…") before the homepage loaded.

To find the cause before changing anything, I added `--diagnose`. It loads each homepage, without submitting anything, using a plain HTTP request and each browser configuration, and records the status code, page title and `navigator.webdriver`:

| Client | delrayhonda | fisherhonda | galpinhonda |
| --- | --- | --- | --- |
| HTTP request with a Chrome user agent | 403 | 403 | 403 (200 on one attempt) |
| Playwright default headless (`webdriver` true, `HeadlessChrome` user agent) | 403 | 403 | 403 |
| Full browser, new headless mode, standard user agent | 200 | 200 | 200 |
| Visible browser window | 200 | 200 | 200 |

All rows came from the same machine and IP address within the same few minutes, so the blocks were triggered by the automation fingerprint of the default headless browser, not by the network.

The fix is the `clean` mode: the full browser build in the new headless mode, its own user agent with "Headless" removed, automation flags disabled, an `en-US` locale and a real time zone. The default `auto` mode uses `clean` and retries in a visible window only if a site blocks before anything was submitted.

To verify it, I reran the same sites with no other changes. Nine of the ten blocked homepages loaded, and four of those sites confirmed in that same run; the rest progressed to form-level issues that were fixed separately. autoparkhonda.com still returns Akamai's block page even in a visible window and is reported as `BLOCKED`. I did not go further than presenting as a normal browser: no CAPTCHA solving, proxy rotation or anti-detection plugins.

### Other issues found during live testing

| Issue | Resolution |
| --- | --- |
| Two Dealer.com sites reject `test@gmail.com` because a shopper account already uses that address. | The test email is fixed by the requirements, so these are reported as `REJECTED` with the site's message. |
| Analytics requests (Google Translate logging, an SQS analytics queue) were initially taken as the form submission. | Requests are classified as tracking or form handler, and the report states which was observed. |
| A DealerOn site displayed its thank-you message in a new iframe without changing the page text. | Frames created after the submit are inspected. |
| A chat widget covered the submit button and intercepted the click. | The element on top of the button is identified and hidden only if it is a fixed overlay. |
| A `fullName` field matched the last-name pattern, a ZIP field typed as `tel` received the phone number, and a middle-name field received the full name. | Field classification rules were corrected, and the cases are covered by tests. |
| One site rejected punctuation in the comment field; another required a "Do you have a trade?" answer. | The comment is plain text, and unanswered required radio groups are filled. |
| A Dealer.com test-drive form names its required "Best Date" field `comments`. | Date inputs are detected by type, class and placeholder and receive a weekday date a few days ahead. |
| A "Contact Us" button on a vehicle page led to the dealer's general contact page. | Links that leave the vehicle page for an unrelated page are skipped, since the inquiry must come from the VDP. |
| Some call-to-action buttons are plain elements or images with the label only in the alt text. | These are recognized, and the button's link target (for example `/eprice-form.htm`) is used as an additional signal. |

## Limitations

- Sites that block every automated browser (autoparkhonda.com) are reported as `BLOCKED`.
- phillongkia.com: the test-drive form was posted to the dealer's `/form/confirm.htm` endpoint (HTTP 200), but the page showed no confirmation, so the result is `SUBMITTED_UNCONFIRMED`. hendrickhondava.com ended the same way.
- greenwayhyundaiorlando.com: the only vehicle-specific button opens a model-level test-drive page without a usable form, and no visible control opens the e-price form present in the page. Reported as `NO_FORM`.
- Sites whose only path from the vehicle page is a multi-step deal builder (galpinhonda.com) are outside the scope of a single inquiry form.
- Confirmation detection is tuned for English-language sites.

## Project structure

```
dealer_inquiry/
  cli.py        command-line arguments, batch mode, summaries, exit codes
  runner.py     single run: homepage, inventory, vehicle page, form, submit, verify
  browser.py    browser modes, launch fallback (Chromium, Chrome, Edge), block detection
  site.py       platform detection and dealer ZIP lookup
  inventory.py  inventory and vehicle link scoring
  forms.py      form discovery, scoring and filling
  verify.py     submission, confirmation detection, result classification
  diagnose.py   --diagnose mode
  rules.py      all text patterns, URL patterns and scoring weights
  js.py         in-page scripts (shadow DOM aware)
tests/          mock dealer sites and offline tests
sites/          the dealer lists used for live testing
evidence/       summaries, diagnostics and confirmation screenshots from live runs
docs/           static project page served by GitHub Pages
LICENSE         MIT license
```

## License

Released under the [MIT License](LICENSE).

## Author

**S M Asif Hossain**  
GitHub: [@smAsifHossain](https://github.com/smAsifHossain)  
Project page: [smasifhossain.github.io/dealership-lead-tester](https://smasifhossain.github.io/dealership-lead-tester/)
