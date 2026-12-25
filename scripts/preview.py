"""Local preview with an RSVP relay to the already activated public form."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
import webbrowser

from special import build_special

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
ENDPOINT = "/api/attendance"
PAGES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/undangan/": "undangan/index.html",
    "/undangan/index.html": "undangan/index.html",
}


def attendance_settings():
    source = (PUBLIC / "config.js").read_text(encoding="utf-8")
    block = re.search(r"\battendance\s*:\s*\{(.*?)\}", source, re.S)
    if not block:
        raise ValueError("Attendance settings are missing.")

    def setting(name):
        match = re.search(r"\b" + name + r"""\s*:\s*(['"])(.*?)\1""", block[1])
        if not match:
            raise ValueError("Attendance settings are incomplete.")
        return match[2]

    email, form_url = setting("email"), setting("formUrl")
    if not re.fullmatch(r"[^@\s/]+@[^@\s/]+\.[^@\s/]+", email) or urlsplit(form_url).scheme != "https":
        raise ValueError("Attendance settings are invalid.")
    return email, form_url


class InvitationHandler(SimpleHTTPRequestHandler):
    def _index(self, page, send_body=True):
        html = (PUBLIC / page).read_text(encoding="utf-8")
        # Only this development server injects the relay. Published files stay static.
        script = '<script>window.WEDDING_PREVIEW_ATTENDANCE_ENDPOINT="/api/attendance";</script>'
        content = html.replace("</head>", script + "\n</head>", 1).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if send_body:
            self.wfile.write(content)

    def do_GET(self):
        if page := PAGES.get(urlsplit(self.path).path):
            self._index(page)
        else:
            super().do_GET()

    def do_HEAD(self):
        if page := PAGES.get(urlsplit(self.path).path):
            self._index(page, False)
        else:
            super().do_HEAD()

    def _json(self, status, payload):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        if urlsplit(self.path).path != ENDPOINT:
            self._json(404, {"success": False})
            return
        # This is a loopback-only preview endpoint, not a public/open email relay.
        try:
            origin = urlsplit(self.headers.get("Origin", ""))
            same_origin = (
                origin.scheme == "http"
                and origin.hostname in ["localhost", "127.0.0.1"]
                and origin.port == self.server.server_port
                and origin.netloc == self.headers.get("Host")
            )
        except ValueError:
            same_origin = False
        if not same_origin:
            self._json(403, {"success": False})
            return
        if self.headers.get_content_type() != "application/json":
            self._json(415, {"success": False})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                self._json(413, {"success": False})
                return
            incoming = json.loads(self.rfile.read(size))
            if not isinstance(incoming, dict):
                raise ValueError("Invalid payload")
            name, party = incoming.get("name"), incoming.get("Jumlah_tamu")
            if (
                not isinstance(name, str)
                or not 1 <= len(name.strip()) <= 120
                or type(party) is not int
                or not 1 <= party <= 10
            ):
                raise ValueError("Invalid attendance")
            allowed = [
                "name",
                "Jumlah_tamu",
                "Acara",
                "Tanggal",
                "Waktu",
                "Tempat",
                "Alamat",
                "Waktu_konfirmasi",
                "_subject",
            ]
            payload = {key: incoming[key] for key in allowed if key in incoming}
            if any(
                not isinstance(value, (str, int)) or len(str(value)) > 2000 for value in payload.values()
            ):
                raise ValueError("Invalid field")
        except (ValueError, TypeError, UnicodeError):
            self._json(400, {"success": False})
            return
        try:
            email, form_url = attendance_settings()
            payload.update(
                {
                    "name": name.strip(),
                    "Kehadiran": "Hadir",
                    "_template": "table",
                    "_captcha": "false",
                    "_url": form_url,
                }
            )
            request = Request(
                "https://formsubmit.co/ajax/" + quote(email, safe="@"),
                data=json.dumps(payload).encode("utf-8"),
                method="POST",
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Referer": form_url,
                    "Origin": urlsplit(form_url).scheme + "://" + urlsplit(form_url).netloc,
                    "User-Agent": "Mozilla/5.0",
                },
            )
            with urlopen(request, timeout=18) as response:
                result = json.loads(response.read(65536))
            if not isinstance(result, dict):
                raise ValueError("Invalid service response")
            self._json(200, result)
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
            self.log_error("Attendance relay failed: %s", error)
            self._json(502, {"success": False, "message": "Attendance service unavailable."})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    build_special()
    handler = partial(InvitationHandler, directory=str(PUBLIC))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    except OSError:
        raise SystemExit(
            f"Port {args.port} is busy. Stop the old preview, or use: python scripts/preview.py --port 8001"
        )
    address = f"http://localhost:{server.server_port}/"
    print(f"Invitation: {address}\nReception only: {address}undangan/")
    print("Guest editor: open tools/guests.html\nPress Ctrl+C to stop.")
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
