"""Two small fake dealer websites for offline tests. No real dealership is contacted."""
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"
ROUTES = {
    "site_modal": [(r"^/$", "index.html"), (r"^/new-inventory/index\.htm", "new-inventory.html"),
                   (r"^/new/Honda/.*\.htm", "vdp.html")],
    "site_iframe": [(r"^/$", "index.html"), (r"^/searchnew\.aspx", "searchnew.html"),
                    (r"^/new-Austin-", "vdp.html"), (r"^/leadform\.html", "leadform.html")],
}


class Handler(SimpleHTTPRequestHandler):
    leads = []

    def __init__(self, *a, site=None, **kw):
        self.site = site
        super().__init__(*a, directory=str(FIX / site), **kw)

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        for rx, f in ROUTES[self.site]:
            if re.search(rx, path):
                body = (FIX / self.site / f).read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(body)
                return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        Handler.leads.append((self.site, self.rfile.read(n)))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


def serve(site):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, site=site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"
