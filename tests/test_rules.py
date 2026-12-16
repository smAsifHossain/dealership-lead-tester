"""Fast checks of the text rules, built from things real dealer sites showed during live runs."""
from dealer_inquiry import rules
from dealer_inquiry.verify import _form_posts, new_confirmation


def test_confirmation_phrases_from_live_sites():
    for text in ["Thank you, your information has been received and a dealer representative will contact you soon!",
                 "Thank you! We have received your information and a representative will contact you shortly",
                 "An experienced Internet Manager will contact you shortly",
                 "Thank you for your submission. We'll be in touch with you shortly",
                 "Your request has been sent"]:
        assert rules.CONFIRM_STRONG.search(text), text


def test_confirmation_must_be_new():
    header = "Thank you for your inquiry. Please provide your details below and a specialist will call you shortly."
    assert new_confirmation(header, header) is None
    assert new_confirmation("form", "form\nYour request has been sent") is not None


def test_tracking_posts_are_not_form_handlers():
    site = "https://www.example-dealer.com/new/Honda/x.htm"
    posts = [{"url": u, "status": 200} for u in [
        "https://c2.orb.ee/collect",
        "https://sqs.us-east-1.amazonaws.com/123/prod_analytics",
        "https://translate.googleapis.com/element/log?format=json",
        "https://www.example-dealer.com/gtm7x2a/ag/g/c?v=2&tid=G-XXXX",
        "https://www.example-dealer.com/api/lead/save/abc",
    ]]
    handlers, beacons = _form_posts(posts, site)
    assert [h["url"] for h in handlers] == ["https://www.example-dealer.com/api/lead/save/abc"]
    assert len(beacons) == 4


def test_site_errors_are_recognised():
    assert rules.ERROR_TEXT.search("This email address is already in use. Please choose another email.")


def test_passed_turnstile_is_not_a_captcha_block():
    assert not rules.CAPTCHA_FRAME.search("https://challenges.cloudflare.com/cdn-cgi/challenge-platform/turnstile")
    assert rules.CAPTCHA_FRAME.search("https://www.google.com/recaptcha/api2/bframe?hl=en&v=abc")
