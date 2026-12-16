"""Every heuristic the tool uses lives here, so tuning for a new site pattern is a data change.

Nothing in this file names a specific dealership. The patterns describe how dealer
websites in general (and the big dealer-website platforms) are built.
"""
import re

# The fixed test identity from the assessment brief.
LEAD = {
    "first": "Test",
    "last": "Lead",
    "name": "Test Lead",
    "email": "test@gmail.com",
    "phone": "847-654-3210",
    "phone_digits": "8476543210",
    # Plain words only: some forms reject punctuation such as ':' or '?' in the comments box.
    "comments": "This is a test inquiry about this vehicle",
}

# ---------------------------------------------------------------- platforms
# (platform name, regex matched against the homepage HTML)
PLATFORM_SIGNATURES = [
    ("Dealer.com", re.compile(r"static\.dealer\.com|pictures\.dealer\.com|\bDDC\.|ddc-site|dealer\.com/", re.I)),
    ("DealerInspire", re.compile(r"dealerinspire|dealer inspire", re.I)),
    ("DealerOn", re.compile(r"dealeron\.com|dealeron\b|\bdlron\b", re.I)),
    ("Dealer eProcess", re.compile(r"dealereprocess|dealer eprocess|cdn\.dealereprocess", re.I)),
    ("Team Velocity", re.compile(r"teamvelocity|apollo\.teamvelocitymarketing", re.I)),
    ("Sincro / CDK", re.compile(r"cdkglobal|cobalt\.com|sincro", re.I)),
    ("DealerFire", re.compile(r"dealerfire", re.I)),
    ("Fox Dealer", re.compile(r"foxdealer", re.I)),
    ("Jazel", re.compile(r"jazel", re.I)),
    ("Dealer Spike", re.compile(r"dealerspike", re.I)),
    ("DealerSocket", re.compile(r"dealersocket", re.I)),
    ("Overfuel", re.compile(r"overfuel", re.I)),
]

# Usual new-inventory paths per platform, tried after the homepage links.
PLATFORM_INVENTORY_PATHS = {
    "Dealer.com": ["/new-inventory/index.htm"],
    "DealerInspire": ["/new-vehicles/"],
    "DealerOn": ["/searchnew.aspx"],
    "Dealer eProcess": ["/search/new/"],
    "Team Velocity": ["/inventory/new"],
    "DealerFire": ["/new-cars-for-sale"],
}

# Generic guesses, tried last.
COMMON_INVENTORY_PATHS = [
    "/new-inventory/", "/new-vehicles/", "/searchnew.aspx", "/new-inventory/index.htm",
    "/inventory/new", "/search/new/", "/new/", "/new-cars/", "/vehicles/new/",
]

# ---------------------------------------------------------------- inventory links
INV_TEXT_SCORES = [
    (re.compile(r"\bnew\s+(vehicle\s+)?inventory\b"), 10),
    (re.compile(r"\b(shop|search|browse|view|see)\s+(all\s+)?new\b"), 8),
    (re.compile(r"\ball\s+new\s+(vehicles|cars|inventory|models)\b"), 9),
    (re.compile(r"\bnew\s+(vehicles|cars|trucks|cars\s*(&|and)\s*trucks|suvs)\b"), 8),
    (re.compile(r"^new$"), 6),
    (re.compile(r"\bnew\b"), 2),
]
INV_URL_SCORES = [
    (re.compile(r"new-inventory|searchnew|new-vehicles|/inventory/new|/search/new|new-cars-for-sale"), 8),
    (re.compile(r"(condition|type|stocktype|status|search)=new\b|/new-cars|/new/?$|/vehicles/new"), 6),
    (re.compile(r"inventory|search"), 2),
]
INV_PENALTY = re.compile(
    r"used|pre-?owned|certified|\bcpo\b|special|offer|incentive|lease|financ|credit|service|parts|"
    r"trade|value|research|showroom|compare|review|blog|coupon|rebate|career|about|contact|schedule|"
    r"commercial-fleet|rental|collision|accessor|wholesale|sell", re.I)

# ---------------------------------------------------------------- vehicle detail links
VIN_RE = re.compile(r"(?<![A-Za-z0-9])([A-HJ-NPR-Z0-9]{17})(?![A-Za-z0-9])", re.I)
VDP_PATTERNS = [
    (re.compile(r"/vehicle-?details?/|/vdp/|/viewdetails|/details/|/inventory/[^/]*20\d\d", re.I), 3),
    (re.compile(r"/new/[^/]+/20\d\d-", re.I), 4),                       # Dealer.com style
    (re.compile(r"/new-[a-z-]*20\d\d-[a-z]", re.I), 4),                  # DealerOn style
    (re.compile(r"(^|/)new-20\d\d-[a-z]", re.I), 4),                     # DealerInspire style
    (re.compile(r"\b20\d\d[-_][a-z]+[-_][a-z0-9]", re.I), 1),
]
VDP_EXCLUDE = re.compile(r"used|pre-?owned|certified|\bcpo\b|/specials?/|compare|print|window-sticker|carfax", re.I)
VDP_SKIP_CARD = re.compile(r"\bin[\s-]transit\b|\bsold\b|coming soon|on order|in production", re.I)

# ---------------------------------------------------------------- calls to action on a vehicle page
CTA_PRIORITY = [
    r"check\s+availability|confirm\s+availability|availability",
    r"request\s+(more\s+)?info|get\s+(more\s+)?(info|details)|request\s+more\s+details|more\s+information|request\s+information|i.?m\s+interested",
    r"e-?price|get\s+(today.?s|our\s+best|best|internet|sale|special|your|my)\s+(price|offer|deal)|today.?s\s+(offer|price)|unlock|get\s+price|reveal|price\s+alert|best\s+offer",
    r"ask\s+a\s+question|ask\s+about|inquire|contact\s+(us|dealer|seller|dealership)|send\s+(a\s+|us\s+a\s+)?message|email\s+us",
    r"request\s+a\s+quote|get\s+a\s+quote|quote",
    r"schedule\s+(a\s+)?test\s+drive|test\s+drive",
]
CTA_EXCLUDE = (r"trade|financ|credit|pre-?qual|apply|buy\s+(online|now)|reserve|start\s+(my\s+)?(deal|purchase)|"
               r"chat|text\s+us|call|direction|print|share|compare|save|sticker|carfax|payment|calculat|lease|"
               r"video|photo|gallery|login|sign\s+in|value\s+your|appraisal|"
               r"(see|view|show)\s+(more|less|all|price)|price\s+details|specs|features|options")

# ---------------------------------------------------------------- confirmation and failure text
CONFIRM_STRONG = re.compile(
    r"thank\s*(you|s)\b[^.!\n]{0,80}(submi|request|inquir|interest|contact|message|reaching|received|lead|in touch|get back|shortly)"
    r"|we('ve|\s+have)\s+received"
    r"|(has|have)\s+been\s+(sent|submitted|received|delivered)"
    r"|(was|were)\s+(sent|submitted|received)\s+successfully"
    r"|successfully\s+(sent|submitted|received)"
    r"|submission\s+(was\s+)?(successful|received|complete)"
    r"|we('ll|\s+will)\s+(be\s+in\s+touch|contact\s+you|get\s+back|reach\s+out|respond|be\s+contacting)"
    r"|will\s+(contact\s+you|be\s+in\s+touch|reach\s+out\s+to\s+you|get\s+back\s+to\s+you)"
    r"|(request|inquiry|message|lead|information)\s+(has\s+been|was|is)\s+(sent|received|submitted)"
    r"|thank\s+you\s+for\s+your\s+(inquiry|request|interest|submission|message)",
    re.I)
CONFIRM_WEAK = re.compile(r"\bthank\s*(you|s)\b|\bsuccess(ful)?\b|\bsubmitted\b|\breceived\b", re.I)
THANKYOU_URL = re.compile(r"thank-?you|thanks|confirmation|success|submitted", re.I)

ERROR_TEXT = re.compile(
    r"is required|required field|this field is required|please (enter|provide|fill|select|complete)|is invalid|not (a\s+)?valid|"
    r"invalid (phone|email|zip)|must be|error occurred|something went wrong|try again|already in use|already exists|"
    r"already registered|choose another|could not be (sent|submitted)|failed to (send|submit)", re.I)

# Bot walls. Only checked against pages with little visible text, so a normal page that
# happens to say "access denied" somewhere in its footer is not misread as a block.
BLOCK_SIGNATURES = [
    ("Akamai", re.compile(r"access denied[\s\S]{0,400}reference\s*#|you don't have permission to access", re.I)),
    ("Cloudflare", re.compile(r"just a moment\.\.\.|attention required!?\s*\|\s*cloudflare|checking (if the site connection is secure|your browser)|cf-error|ray id", re.I)),
    ("Imperva/Incapsula", re.compile(r"request unsuccessful\. incapsula|incapsula incident id|_incapsula_resource", re.I)),
    ("DataDome", re.compile(r"datadome|captcha-delivery\.com", re.I)),
    ("PerimeterX/HUMAN", re.compile(r"press\s*(&|and)\s*hold|px-captcha|perimeterx", re.I)),
    ("Generic bot wall", re.compile(r"pardon our interruption|verify you are (a )?human|are you a robot|unusual traffic|you have been blocked|access to this page has been denied|bot detection", re.I)),
]

# Only the frames that hold an actual puzzle a human must solve. Widgets that pass on their own
# (invisible reCAPTCHA, Cloudflare Turnstile showing "Success!") are not counted as a block.
CAPTCHA_FRAME = re.compile(r"recaptcha/api2/bframe|recaptcha/enterprise/bframe|hcaptcha\.com/captcha/v1/[^?]*\?.*frame=challenge", re.I)

# POSTs to these hosts are analytics/tracking beacons, never the dealer's form handler.
TRACKER_HOSTS = re.compile(
    r"google-analytics|googletagmanager|doubleclick|facebook|fbcdn|bing\.com|clarity\.ms|hotjar|orb\.ee|"
    r"sqs\.[a-z0-9-]+\.amazonaws\.com|segment\.|mixpanel|newrelic|nr-data|datadog|sentry|cdn-cgi/rum|"
    r"pinterest|tiktok|linkedin|snapchat|adsrvr|criteo|taboola|outbrain|quantserve|scorecardresearch|"
    r"cloudflareinsights|akamai.*beacon|/collect\b|/beacon|/analytics|/track|googleapis|googlesyndication|"
    r"/gtm[a-z0-9]*/|/g/c\?|pagead|/ccm/|form-data/\d|/pixel|/events?/|/events?$|/pixall|/log\?", re.I)

# A POST path that looks like a lead/form handler.
FORM_HANDLER = re.compile(r"(^|[/_.=-])(forms?|leads?|submit\w*|contact\w*|inquir\w*|gravity\w*|admin-ajax|crm|adf|"
                          r"eprice|availability|quote)([/_.?=-]|$)", re.I)
