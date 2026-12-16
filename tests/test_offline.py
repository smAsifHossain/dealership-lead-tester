"""End-to-end runs against fake local dealer sites. Run: python -m pytest tests -q"""
import types

import pytest

from dealer_inquiry.runner import run_site
from tests.fake_server import Handler, serve


def opts(tmp_path):
    return types.SimpleNamespace(out=str(tmp_path), mode="auto", timeout=20, confirm_wait=8, max_vehicles=3,
                                 max_inventory_tries=8, trace=False, dry_run=False, quiet=True)


@pytest.mark.parametrize("site,platform_zip", [("site_modal", "62701"), ("site_iframe", "73301")])
def test_full_run_confirms(site, platform_zip, tmp_path):
    srv, url = serve(site)
    try:
        r = run_site(url, opts(tmp_path))
    finally:
        srv.shutdown()
    assert r["result"] == "CONFIRMED", r
    assert r["dealer_zip"] == platform_zip
    assert "used" not in (r["vehicle_url"] or "").lower()
    assert any(s == site for s, _ in Handler.leads)
