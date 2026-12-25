"""Preview relay checks. No request is sent to the real email service."""

from functools import partial
from http.server import ThreadingHTTPServer
from io import BytesIO
import json
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import preview


class QuietHandler(preview.InvitationHandler):
    def log_message(self, *_):
        pass


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        preview.build_special()
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(preview.PUBLIC))
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def post(self, payload, origin=None, path="/api/attendance"):
        request = Request(
            self.base + path,
            data=json.dumps(payload).encode(),
            method="POST",
            headers={"Content-Type": "application/json", "Origin": origin or self.base},
        )
        try:
            with urlopen(request) as response:
                return response.status, json.load(response)
        except HTTPError as response:
            return response.code, json.load(response)

    def test_index_injects_preview_endpoint_only(self):
        for path, file in preview.PAGES.items():
            with urlopen(self.base + path + "?guest=example") as response:
                html = response.read().decode()
            self.assertIn('window.WEDDING_PREVIEW_ATTENDANCE_ENDPOINT="/api/attendance"', html)
            self.assertNotIn(
                "WEDDING_PREVIEW_ATTENDANCE_ENDPOINT",
                (preview.PUBLIC / file).read_text(encoding="utf-8"),
            )

    def test_relay_uses_activated_form_and_strips_unapproved_fields(self):
        payload = {
            "name": "  Preview Test  ",
            "Jumlah_tamu": 2,
            "_subject": "TEST",
            "_cc": "someone@example.com",
            "_webhook": "https://example.com",
            "_url": "https://wrong.example/",
        }
        with patch.object(preview, "urlopen", return_value=BytesIO(b'{"success":"true"}')) as service:
            status, body = self.post(payload)
        self.assertEqual((status, body["success"]), (200, "true"))
        request = service.call_args.args[0]
        email, form_url = preview.attendance_settings()
        self.assertEqual(request.get_header("Referer"), form_url)
        self.assertEqual(request.full_url, "https://formsubmit.co/ajax/" + email)
        forwarded = json.loads(request.data)
        self.assertEqual(forwarded["name"], "Preview Test")
        self.assertEqual(forwarded["Jumlah_tamu"], 2)
        self.assertEqual(forwarded["_url"], form_url)
        self.assertNotIn("_cc", forwarded)
        self.assertNotIn("_webhook", forwarded)

    def test_invalid_attendance_and_foreign_origin_never_reach_service(self):
        with patch.object(preview, "urlopen") as service:
            self.assertEqual(
                self.post({"name": "Test", "Jumlah_tamu": 1}, origin="https://example.com")[0], 403
            )
            for payload in [
                {},
                [],
                {"name": " ", "Jumlah_tamu": 1},
                {"name": "Test", "Jumlah_tamu": 11},
                {"name": "Test", "Jumlah_tamu": True},
            ]:
                self.assertEqual(self.post(payload)[0], 400)
            self.assertEqual(self.post({"name": "Test", "Jumlah_tamu": 1}, path="/other")[0], 404)
            service.assert_not_called()

    def test_provider_rejection_and_network_failure_are_not_success(self):
        payload = {"name": "Preview Test", "Jumlah_tamu": 1}
        with patch.object(
            preview,
            "urlopen",
            return_value=BytesIO(b'{"success":"false","message":"Activation required"}'),
        ):
            status, body = self.post(payload)
            self.assertEqual((status, body["success"]), (200, "false"))
        with patch.object(preview, "urlopen", side_effect=URLError("Offline")):
            status, body = self.post(payload)
            self.assertEqual((status, body["success"]), (502, False))


if __name__ == "__main__":
    unittest.main(verbosity=2)
