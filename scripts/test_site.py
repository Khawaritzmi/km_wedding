"""Browser acceptance tests. Uses local Chrome, no website build dependencies."""

import csv
import io
import build
import json
import sys
import threading
from urllib.parse import urlparse, parse_qs
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".tools"))
from playwright.sync_api import sync_playwright, expect  # noqa: E402 - use the local .tools installation


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        for prefix in ["/wedding", "/km_wedding"]:
            if self.path.startswith(prefix + "/"):
                self.path = self.path[len(prefix) :]
                break
        super().do_GET()


def open_invitation(page):
    page.locator("#open-invitation").click()
    expect(page.locator("html")).to_have_attribute("data-invitation", "open")
    expect(page.locator(".invitation-nav")).to_be_visible()
    page.wait_for_function(
        'Math.abs(document.querySelector("#mempelai").getBoundingClientRect().top) < 2'
    )


def run():
    build.build_special()
    # Validate the owner's current data separately from the editable demo records.
    if build.DATA.exists():
        for guest in build.read_guests():
            path = ROOT / f"public/invitations/{guest['token']}.json"
            assert json.loads(path.read_text(encoding="utf-8")) == {
                "name": guest["name"],
                "max_party": guest["max_party"],
            }, "Rebuild guest invitations after editing the CSV"
    guests = [dict(token=f"{i:032x}", name=f"Tamu Contoh {i:03d}", max_party=2) for i in range(1, 801)]
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["token", "name", "max_party"])
    writer.writeheader()
    writer.writerows(guests)
    sample_csv = {"name": "guests.csv", "mimeType": "text/csv", "buffer": buffer.getvalue().encode()}
    results = ROOT / "test-results"
    results.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT / "public")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True
        )
        context = browser.new_context(
            viewport={"width": 1440, "height": 1000}, permissions=["clipboard-read", "clipboard-write"]
        )
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(base)
        expect(page.locator("#copy-phone")).to_be_enabled()
        expect(page.locator("#groom-full")).to_have_text("Khawaritzmi Abdallah Ahmad, S.Si., M.Eng.")
        expect(page.locator("#bride-full")).to_have_text("Mariani, S.Si., M.Si.")
        page.evaluate("document.fonts.ready")
        expect(page.locator("#mempelai")).to_be_hidden()
        expect(page.locator("#acara")).to_be_hidden()
        expect(page.locator("#ucapan")).to_be_hidden()
        expect(page.locator(".invitation-nav")).to_be_hidden()
        expect(page.locator("#open-invitation")).to_have_attribute("aria-expanded", "false")
        page.wait_for_function(
            'document.querySelector("#home").classList.contains("in-view") && document.querySelector("#home .frame-br").getAnimations().every(a => a.playState === "finished")'
        )
        page.screenshot(path=str(results / "desktop-cover-closed.png"), full_page=True)
        assert page.locator("#hero-photo").bounding_box()["height"] >= 440
        open_invitation(page)
        expect(page.locator("#open-invitation")).to_have_attribute("aria-expanded", "true")
        expect(page.locator("#couple-title")).to_be_focused()
        print("PASS: cover-only first visit, larger couple, button unlock and keyboard focus")
        page.locator("#galeri").scroll_into_view_if_needed()
        page.wait_for_function(
            'Array.from(document.querySelectorAll(".gallery-item img")).every(i => i.complete && i.naturalWidth > 0)'
        )
        page.locator(".closing-couple").scroll_into_view_if_needed()
        page.wait_for_function(
            'Array.from(document.images).filter(i => i.getAttribute("src")).every(i => i.complete && i.naturalWidth > 0)'
        )
        page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
        assert page.evaluate(
            'Array.from(document.images).filter(i => i.getAttribute("src")).every(i => i.complete && i.naturalWidth > 0)'
        )
        page.wait_for_function(
            'document.querySelector("#home").classList.contains("in-view") && document.querySelector("#home .frame-br").getAnimations().every(a => a.playState === "finished")'
        )
        page.emulate_media(reduced_motion="reduce")
        page.screenshot(path=str(results / "desktop.png"), full_page=True)
        page.screenshot(path=str(results / "desktop-hero.png"))
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        print("PASS: desktop render, exact names, bundled assets, no overflow")
        expect(page.locator("#hadiah")).to_be_visible()
        expect(page.locator("img.bank-logo")).to_have_count(2)
        expect(page.locator("#bank-warning")).to_be_hidden()
        for index, (bank, holder, number) in enumerate(
            [("BRI", "Mariani", "155401000942531"), ("BNI", "Khawaritzmi Abdallah Ahmad", "0685925426")]
        ):
            card = page.locator(".bank-card").nth(index)
            expect(card.locator(".bank-number")).to_have_text(number)
            expect(card.locator(".bank-holder")).to_have_text("Atas nama " + holder)
            card.get_by_role("button", name=f"Salin rekening {bank} {holder}").click()
            assert page.evaluate("navigator.clipboard.readText()") == number
        expect(page.locator("#gift-contact-phone")).to_have_text("082194905095")
        page.locator("#copy-gift-phone").click()
        assert page.evaluate("navigator.clipboard.readText()") == "082194905095"
        expect(page.locator('#lokasi, a[href="#lokasi"]')).to_have_count(0)
        destination = parse_qs(urlparse(page.locator("#acara .map-link").get_attribute("href")).query)
        assert destination["api"] == ["1"] and destination["dir_action"] == ["navigate"]
        assert destination["destination"] == ["UNHAS Hotel & Convention Makassar"]
        assert destination["destination_place_id"] == ["ChIJKRZ525T9vi0RV7I8Kqf9_iw"]
        expect(page.locator("#mempelai + #akad + #acara")).to_have_count(1)
        expect(page.locator("#akad .map-link")).to_have_attribute(
            "href", "https://maps.app.goo.gl/cVMYmxBu4Debt2Rf8?g_st=ac"
        )
        expect(page.locator("#akad .date-weekday")).to_have_text("Sabtu")
        expect(page.locator("#akad .event-time")).to_have_text("10.30 WITA – selesai")
        expect(page.locator("#akad .countdown b")).to_have_count(4)
        with page.expect_download() as akad:
            page.locator("#akad-calendar").click()
        calendar = Path(akad.value.path()).read_text(encoding="utf-8")
        assert (
            "DTSTART:20270123T023000Z" in calendar
            and "DTEND" not in calendar
            and "Parang Labbua" in calendar
        )
        expect(page.locator(".gallery-item")).to_have_count(8)
        expect(page.locator(".cover-apology")).to_have_css("color", "rgb(0, 0, 0)")
        expect(page.locator(".credit")).to_have_text("dibuat dengan penuh cinta oleh Khaiz")
        expect(page.locator(".event-card")).to_have_count(2)
        expect(page.locator("#acara .event-time")).to_have_text("11.00 – 14.00 WITA")
        expect(page.locator("#bride-parents")).to_contain_text("Almh. St. Rabiah")
        expect(page.locator("#bride-hosts")).to_contain_text("Junaedah")
        with page.expect_download() as event:
            page.locator("#calendar-button").click()
        data = Path(event.value.path()).read_text(encoding="utf-8")
        assert "DTSTART:20270124T030000Z" in data and "DTEND:20270124T060000Z" in data
        assert "(CONTOH)" not in data and "BEGIN:VEVENT" in data
        assert "UNHAS HOTEL & CONVENTION" in data
        print(
            "PASS: printed details, calendar, UNHAS Maps links, BRI and BNI clipboard values and gift confirmation phone"
        )
        page.emulate_media(reduced_motion="no-preference")
        page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
        page.wait_for_function('!document.querySelector("#acara").classList.contains("in-view")')
        page.locator('.invitation-nav a[href="#acara"]').click()
        expect(page.locator("#acara")).to_have_class("scene event-section in-view")
        page.wait_for_function(
            'document.querySelector("#acara .frame-br").getAnimations().every(a => a.playState === "finished")'
        )
        expect(page.locator('.invitation-nav a[href="#acara"]')).to_have_attribute(
            "aria-current", "location"
        )
        assert page.locator("#acara .frame-piece").count() == 4
        page.screenshot(path=str(results / "desktop-event.png"))
        page.emulate_media(reduced_motion="reduce")
        print("PASS: four-part frame entrance, section navigation, active navigation, reduced motion")
        # A small wheel gesture settles on the next page, and back again.
        page.set_viewport_size({"width": 1440, "height": 1600})
        page.locator('.invitation-nav a[href="#acara"]').click()
        page.wait_for_function(
            'Math.abs(document.querySelector("#acara").getBoundingClientRect().top) < 2'
        )
        page.mouse.move(1200, 600)
        page.mouse.wheel(0, 100)
        page.wait_for_function(
            'Math.abs(document.querySelector("#keluarga").getBoundingClientRect().top) < 2'
        )
        page.wait_for_timeout(300)  # Separate deliberate gestures from wheel momentum.
        page.mouse.wheel(0, -100)
        page.wait_for_function(
            'Math.abs(document.querySelector("#acara").getBoundingClientRect().top) < 2'
        )
        page.set_viewport_size({"width": 1440, "height": 1000})
        print("PASS: CSS page snapping for small forward and backward scroll gestures")
        token = guests[0]["token"]
        page.route(
            f"**/invitations/{token}.json",
            lambda route: route.fulfill(
                json={"name": guests[0]["name"], "max_party": guests[0]["max_party"]}
            ),
        )
        normal_scenes = page.locator(".scene").evaluate_all("els => els.map(el => el.id)")
        for prefix in ["", "/wedding"]:
            special_url = f"{base}{prefix}/undangan/?guest={token}"
            page.goto(special_url + "#hadiah")
            expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
            open_invitation(page)
            expect(page.locator('.credit[lang="ja"]')).to_have_text("カイズより、愛を込めて。")
            omitted = {"akad", "galeri", "hadiah", "kehadiran"}
            for section in omitted:
                expect(page.locator(f'#{section}, a[href="#{section}"]')).to_have_count(0)
                assert section not in page.locator("#open-invitation").get_attribute("aria-controls")
            assert page.evaluate("['bankAccounts','akad','gallery'].every(k=>!(k in window.WEDDING))")
            assert page.locator(".scene").evaluate_all("els => els.map(el => el.id)") == [
                scene for scene in normal_scenes if scene not in omitted
            ]
            expect(page.locator("#doa + #ucapan + #penutup")).to_be_visible()
            expect(page.locator('.invitation-nav a[href="#ucapan"]')).to_have_text("Ucapan & Hadir")
            expect(page.locator("#ucapan #contact-phone")).to_have_text("082194905095")
            expect(page.locator("#ucapan #attendance-form")).to_be_visible()
            expect(page.locator("#lightbox, #gallery, .bank-card")).to_have_count(0)
            expect(page.locator("#mempelai + #acara h3")).to_have_text("Resepsi")
            expect(page.locator("#attendance-event option")).to_have_count(1)
            expect(page.locator("#attendance-event")).to_have_value("unhas")
            assert "akad" not in page.locator("body").inner_text().lower()
            expect(page.locator("#attendance-name")).to_have_value(guests[0]["name"])
            expect(page.locator("#attendance-party option")).to_have_count(2)
            page.locator('.invitation-nav a[href="#ucapan"]').click()
            expect(page).to_have_url(special_url + "#ucapan")
            page.locator("#copy-phone").click()
            assert page.evaluate("navigator.clipboard.readText()") == "082194905095"
            page.go_back()
            expect(page).to_have_url(special_url + "#mempelai")
            page.reload()
            expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
            expect(page.locator("#hadiah")).to_have_count(0)
        open_invitation(page)
        with page.expect_download() as reception:
            page.locator("#calendar-button").click()
        calendar = Path(reception.value.path()).read_text(encoding="utf-8")
        assert "DTSTART:20270124T030000Z" in calendar and "Takalar" not in calendar
        endpoint = "https://formsubmit.co/ajax/**"
        with page.expect_request(endpoint) as request:
            page.route(endpoint, lambda route: route.abort("failed"))
            page.locator("#attend-button").click()
        assert request.value.post_data_json["Acara"] == "UNHAS - Resepsi"
        whatsapp = page.locator("#attendance-whatsapp")
        expect(whatsapp).to_be_visible()
        message = parse_qs(urlparse(whatsapp.get_attribute("href")).query)["text"][0]
        assert "UNHAS" in message and "Takalar" not in message
        page.unroute(endpoint)
        print("PASS: special invitation, calendar and RSVP show only the reception")
        page.goto(f"{base}/?guest={token}")
        expect(page.locator("#hadiah")).to_have_count(1)
        expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
        assert guests[1]["name"] not in page.locator("body").inner_text()
        expect(page.locator("#contact-phone")).to_have_text("082194905095")
        open_invitation(page)
        expect(page.locator("#attendance-name")).to_have_value(guests[0]["name"])
        expect(page.locator("#attendance-name")).to_be_editable()
        edited_name = "Nama Tamu yang Diperbarui"
        page.locator("#attendance-name").fill(edited_name)
        expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
        expect(page.locator("#attendance-event")).to_have_value("")
        page.locator("#attendance-event").select_option("takalar")
        expect(page.locator("#attendance-party option")).to_have_count(int(guests[0]["max_party"]))
        # Isolate the email provider: no acceptance test sends real guest data.
        endpoint = "https://formsubmit.co/ajax/**"
        pending = []
        page.route(endpoint, lambda route: pending.append(route))
        page.locator("#attendance-party").select_option("2")
        page.locator("#attend-button").click()
        expect(page.locator("#attend-button")).to_have_text("Mengirim…")
        expect(page.locator("#attend-button")).to_be_disabled()
        page.locator("#attendance-form").evaluate(
            "form => { form.requestSubmit(); form.requestSubmit(); }"
        )
        assert len(pending) == 1
        submitted = pending[0].request.post_data_json
        assert pending[0].request.method == "POST"
        assert "abdallahkhawaritzmi%40gmail.com" in pending[0].request.url
        assert pending[0].request.headers.get("referer") == base + "/"
        assert submitted["name"] == edited_name and submitted["Jumlah_tamu"] == 2
        assert "Takalar" in submitted["Acara"] and "UNHAS" not in submitted["Acara"]
        assert "23 Januari 2027" in submitted["Tanggal"] and "10.30" in submitted["Waktu"]
        assert submitted["Tempat"] == "Parang Labbua"
        assert submitted["Kehadiran"] == "Hadir" and edited_name in submitted["_subject"]
        assert submitted["_url"] == "https://kmweddinginvitation.site/"
        assert token not in json.dumps(submitted)
        pending[0].fulfill(json={"success": "true", "message": "Form successfully submitted."})
        expect(page.locator("#attendance-status")).to_have_attribute("data-state", "success")
        expect(page.locator("#attend-button")).to_have_text("Sudah dikonfirmasi")
        assert "email" not in page.locator("#ucapan").inner_text().lower()
        assert page.locator('a[href^="mailto:"]').count() == 0
        page.reload()
        expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
        open_invitation(page)
        expect(page.locator("#attendance-name")).to_have_value(edited_name)
        expect(page.locator("#attendance-name")).to_be_editable()
        expect(page.locator("#attendance-party")).to_have_value("2")
        expect(page.locator("#attendance-event")).to_have_value("takalar")
        page.locator("#attendance-event").select_option("unhas")
        expect(page.locator("#attend-button")).to_be_enabled()
        page.locator("#attendance-event").select_option("takalar")
        expect(page.locator("#attend-button")).to_be_disabled()
        assert len(pending) == 1
        page.unroute(endpoint)
        print(
            "PASS: background RSVP, correct payload, pending state, duplicate prevention and saved confirmation"
        )
        page.locator("#copy-phone").click()
        expect(page.locator("#toast")).to_have_text("Nomor telepon berhasil disalin.")
        assert page.evaluate("navigator.clipboard.readText()") == "082194905095"
        assert page.locator("#wish-form").count() == 0
        print("PASS: personal invitation and copyable contact number")
        for invalid in ["../config.js", "0" * 32]:
            page.goto(f"{base}/?guest={invalid}")
            expect(page.locator("#guest-name")).to_have_text("Tautan undangan tidak ditemukan")
            expect(page.locator("#copy-phone")).to_be_enabled()
        print("PASS: invalid and nonexistent guest links rejected")
        page.goto(f"{base}/wedding/?guest={token}")
        expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
        open_invitation(page)
        assert page.locator(".gallery-item img").first.evaluate(
            'img => img.src.includes("/wedding/assets/gallery2/")'
        )
        assert page.locator("img.bank-logo").first.evaluate(
            'img => img.src.includes("/wedding/assets/bri-logo.svg")'
        )
        page.goto(f"{base}/km_wedding/?guest={token}")
        expect(page.locator("#guest-name")).to_have_text(guests[0]["name"])
        open_invitation(page)
        assert page.locator("img.bank-logo").last.evaluate(
            'img => img.src.includes("/km_wedding/assets/bni-logo.svg")'
        )
        print("PASS: GitHub Pages repository subpath")
        generic = context.new_page()
        generic.goto(base)
        open_invitation(generic)
        generic.locator("#attend-button").click()
        assert not generic.locator("#attendance-name").evaluate("el => el.validity.valid")
        expect(generic.locator("#attendance-status")).to_be_empty()
        generic.locator("#attendance-name").fill('Bapak Ahmad & Ibu "Sari"')
        generic.locator("#attendance-party").select_option("3")
        assert not generic.locator("#attendance-event").evaluate("el => el.validity.valid")
        generic.locator("#attendance-event").select_option("both")
        for status, body in [
            (200, '{"success":"false","message":"This form needs Activation."}'),
            (200, '{"success":"true","message":"Please activate this form."}'),
            (503, '{"success":"true"}'),
            (200, '{"message":"Not accepted"}'),
            (200, "Invalid JSON"),
        ]:

            def reject(route, _request, status=status, body=body):
                route.fulfill(status=status, content_type="application/json", body=body)

            generic.route(endpoint, reject)
            generic.locator("#attend-button").click()
            expect(generic.locator("#attendance-status")).to_have_attribute("data-state", "error")
            fallback = generic.locator("#attendance-whatsapp")
            expect(fallback).to_be_visible()
            if "activat" in body.lower():
                expect(generic.locator("#attendance-status")).to_contain_text("Formulir belum aktif")
            link = urlparse(fallback.get_attribute("href"))
            assert link.netloc == "wa.me" and link.path == "/6282194905095"
            message = parse_qs(link.query)["text"][0]
            assert 'Bapak Ahmad & Ibu "Sari"' in message and "3 orang" in message
            assert "Takalar" in message and "UNHAS" in message and "per acara" in message
            expect(generic.locator("#attend-button")).to_be_enabled()
            generic.unroute(endpoint, reject)

        def offline(route):
            route.abort("failed")

        generic.route(endpoint, offline)
        generic.locator("#attend-button").click()
        expect(generic.locator("#attendance-status")).to_have_attribute("data-state", "error")
        expect(generic.locator("#attend-button")).to_be_enabled()
        generic.unroute(endpoint, offline)
        submitted = []

        def accept(route):
            submitted.append(route.request.post_data_json)
            route.fulfill(json={"success": True})

        generic.route(endpoint, accept)
        generic.locator("#attend-button").click()
        expect(generic.locator("#attendance-status")).to_have_attribute("data-state", "success")
        expect(generic.locator("#attendance-whatsapp")).to_be_hidden()
        assert submitted[0]["name"] == 'Bapak Ahmad & Ibu "Sari"'
        assert submitted[0]["Jumlah_tamu"] == 3
        assert "Takalar" in submitted[0]["Acara"] and "UNHAS" in submitted[0]["Acara"]
        generic.locator("#attendance-event").select_option("unhas")
        generic.locator("#attend-button").click()
        expect(generic.locator("#attendance-status")).to_have_attribute("data-state", "success")
        assert "UNHAS" in submitted[1]["Acara"] and "Takalar" not in submitted[1]["Acara"]
        assert "24 Januari 2027" in submitted[1]["Tanggal"] and "11.00" in submitted[1]["Waktu"]
        generic.close()
        print(
            "PASS: name validation, special characters, activation/server/network errors, truthful feedback and retry"
        )
        for width in [320, 375, 390, 768, 1024]:
            page.set_viewport_size({"width": width, "height": 844})
            page.goto(base)
            expect(page.locator("#copy-phone")).to_be_enabled()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (
                f"Overflow at {width}"
            )
            if width == 390:
                page.wait_for_function(
                    '[...document.querySelectorAll("#home .frame-piece")].every(img => img.complete && img.naturalWidth > 0)'
                )
                page.evaluate(
                    'Promise.all([...document.querySelectorAll("#home .frame-piece")].map(img => img.decode()))'
                )
                page.evaluate(
                    "new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"
                )
                page.screenshot(path=str(results / "mobile-cover.png"), full_page=True)
                expect(page.locator("#open-invitation")).to_be_in_viewport(ratio=1)
                assert page.locator("#home").bounding_box()["height"] <= 845
                open_invitation(page)
                page.screenshot(path=str(results / "mobile.png"), full_page=True)
                for section in [
                    "mempelai",
                    "akad",
                    "acara",
                    "galeri",
                    "keluarga",
                    "turut-mengundang",
                    "doa",
                    "hadiah",
                    "ucapan",
                    "kehadiran",
                    "penutup",
                ]:
                    page.locator("#" + section).scroll_into_view_if_needed()
                    page.locator("#" + section).screenshot(
                        path=str(results / ("mobile-" + section + ".png"))
                    )
        # Modern portrait references at DPR 3: 360x780 / 800 map to 1080x2340 / 2400.
        mobile_context = browser.new_context(
            viewport={"width": 360, "height": 780},
            device_scale_factor=3,
            is_mobile=True,
            has_touch=True,
            reduced_motion="reduce",
        )
        mobile = mobile_context.new_page()
        mobile.on("pageerror", lambda error: errors.append(str(error)))
        for width, height in [(360, 780), (360, 800), (390, 844), (393, 852), (412, 915), (430, 932)]:
            mobile.set_viewport_size({"width": width, "height": height})
            mobile.goto(base)
            mobile.evaluate("document.fonts.ready")
            assert abs(mobile.locator("#home").bounding_box()["height"] - height) <= 1
            expect(mobile.locator("#open-invitation")).to_be_in_viewport(ratio=1)
            expect(mobile.locator(".cover-apology")).to_be_in_viewport(ratio=1)
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if width == 360:
                mobile.screenshot(path=str(results / f"mobile-{width}x{height}.png"))
            open_invitation(mobile)
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            # Check every page, including its last control/text, above the fixed nav.
            for scene in mobile.locator(".scene:not([hidden])").all():
                scene_id = scene.get_attribute("id")
                scene.evaluate("s => s.scrollIntoView({behavior:'instant', block:'start'})")
                mobile.wait_for_function(
                    "(id) => Math.abs(document.getElementById(id).getBoundingClientRect().top) < 2",
                    arg=scene_id,
                )
                bounds = scene.bounding_box()
                content = scene.locator(".scene-content").bounding_box()
                nav = mobile.locator(".invitation-nav").bounding_box()
                assert abs(bounds["height"] - height) <= 1, (
                    f"{scene_id} exceeds {width}x{height}: {bounds}"
                )
                assert content["y"] >= 0 and content["y"] + content["height"] <= nav["y"] - 8, (
                    f"Obscured content: {scene_id} at {width}x{height}"
                )
                assert scene.locator(".scene-content").evaluate(
                    "el => el.scrollWidth <= el.clientWidth + 1"
                ), f"Content overflow: {scene_id}"
                if width == 360 and height == 780:
                    mobile.screenshot(path=str(results / f"mobile-360x780-{scene_id}.png"))
            for section in ["turut-mengundang", "kehadiran"]:
                mobile.locator(f'.invitation-nav a[href="#{section}"]').click()
                expect(mobile.locator(f'.invitation-nav a[href="#{section}"]')).to_have_attribute(
                    "aria-current", "location"
                )
        # The special link has one contact and attendance scene above the fixed navigation.
        mobile.goto(base + "/undangan/")
        mobile.evaluate("document.fonts.ready")
        open_invitation(mobile)
        mobile.locator('.invitation-nav a[href="#ucapan"]').click()
        for width, height in [(360, 780), (390, 844), (430, 932)]:
            mobile.set_viewport_size({"width": width, "height": height})
            mobile.locator("#ucapan").evaluate("el => el.scrollIntoView({behavior:'instant'})")
            assert mobile.locator("#ucapan").bounding_box()["height"] <= height + 1
            expect(mobile.locator("#copy-phone")).to_be_in_viewport(ratio=1)
            expect(mobile.locator("#attend-button")).to_be_in_viewport(ratio=1)
            closing = mobile.locator("#ucapan .closing-line").bounding_box()
            assert closing["y"] + closing["height"] < mobile.locator(".invitation-nav").bounding_box()["y"]
        # Browser viewport changes and rotation must reflow without a reload.
        mobile.goto(base)
        mobile.set_viewport_size({"width": 360, "height": 700})
        expect(mobile.locator("#open-invitation")).to_be_in_viewport(ratio=1)
        for width, height in [(844, 390), (320, 568)]:
            mobile.set_viewport_size({"width": width, "height": height})
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
            mobile.locator("#open-invitation").scroll_into_view_if_needed()
            expect(mobile.locator("#open-invitation")).to_be_in_viewport(ratio=1)
        mobile_context.close()
        print(
            "PASS: every mobile page fits portrait viewports above navigation, DPR 3, resize, landscape and short screens"
        )
        # Text still fits when the guest has a long name, and without animation APIs.
        page.set_viewport_size({"width": 320, "height": 700})
        page.goto(base)
        page.locator("#guest-name").evaluate(
            '(el) => el.textContent = "Bapak Dr. Muhammad Abdallah beserta Ibu dan Keluarga Besar"'
        )
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.locator("#open-invitation").click()
        expect(page.locator("#couple-title")).to_be_focused()
        no_observer = context.new_page()
        no_observer.add_init_script("delete window.IntersectionObserver")
        no_observer.goto(base)
        assert no_observer.locator("#home .frame-piece").count() == 4
        expect(no_observer.locator("#open-invitation")).to_have_css("opacity", "1")
        no_observer.close()
        # Fresh visits, including old hash links, remain on the cover until opened.
        page.goto(base + "/?fresh=1#acara")
        expect(page.locator("#acara")).to_be_hidden()
        assert page.evaluate("window.scrollY") == 0
        page.reload()
        expect(page.locator("#mempelai")).to_be_hidden()
        # Existing optional gallery and gift controls still work when configured.
        optional = context.new_page()
        config_source = (ROOT / "public/config.js").read_text(encoding="utf-8")
        gallery_fixture = [
            {
                "src": "assets/couple-blue-gold.png",
                "alt": "Ilustrasi pasangan",
                "caption": "Hari bahagia",
            },
            {
                "src": "assets/floral-frame-blue.png",
                "alt": "Bingkai bunga biru",
                "caption": "Bunga biru",
            },
        ]
        config_source += (
            "\nwindow.WEDDING.gallery = "
            + json.dumps(gallery_fixture)
            + ';\nwindow.WEDDING.bankAccounts[0].number = "0000000000";'
        )
        optional.route(
            "**/config.js",
            lambda route: route.fulfill(content_type="text/javascript", body=config_source),
        )
        optional.goto(base)
        open_invitation(optional)
        expect(optional.locator("#galeri")).to_be_visible()
        expect(optional.locator("#hadiah")).to_be_visible()
        optional.locator(".gallery-item").first.click()
        expect(optional.locator("#lightbox")).to_be_visible()
        optional.keyboard.press("ArrowRight")
        expect(optional.locator("#lightbox-image")).to_have_attribute("alt", "Bingkai bunga biru")
        expect(optional.locator(".gallery-item span, #lightbox figcaption")).to_have_count(0)
        optional.keyboard.press("Escape")
        expect(optional.locator("#lightbox")).not_to_be_visible()
        optional.locator("#copy-account-0").click()
        expect(optional.locator("#toast")).to_contain_text("berhasil disalin")
        assert optional.evaluate("navigator.clipboard.readText()") == "0000000000"
        optional.close()
        print("PASS: optional gallery keyboard navigation and gift copy control")
        print("PASS: responsive layout at 320, 375, 390, 768, 1024 pixels")
        # Real browser touch input: turn at an edge, scroll freely within a long page.
        touch_context = browser.new_context(
            viewport={"width": 390, "height": 844},
            has_touch=True,
            is_mobile=True,
            reduced_motion="reduce",
        )
        touch_page = touch_context.new_page()
        touch_page.on("pageerror", lambda error: errors.append(str(error)))
        touch_page.goto(base)
        open_invitation(touch_page)
        # Deliberately lengthen the configurable hosts list to exercise scrolling
        # beyond one viewport without shrinking or clipping extra family names.
        touch_page.locator("#additional-hosts").evaluate("""el => {
            for (let i = 0; i < 12; i++) {
                const p = document.createElement('p');
                p.textContent = 'Keluarga besar beserta seluruh kerabat yang turut mengundang dan memberikan doa restu.';
                el.append(p);
            }
        }""")
        touch_page.locator('.invitation-nav a[href="#turut-mengundang"]').click()
        touch_page.evaluate(
            'window.scrollTo({top:document.querySelector("#turut-mengundang").offsetTop+document.querySelector("#turut-mengundang").offsetHeight-innerHeight,behavior:"instant"})'
        )
        touch_page.wait_for_function(
            'Math.abs(document.querySelector("#turut-mengundang").getBoundingClientRect().bottom - innerHeight) < 2'
        )
        cdp = touch_context.new_cdp_session(touch_page)

        def swipe_up():
            cdp.send(
                "Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 600}]}
            )
            for y in [580, 560, 540, 520]:
                cdp.send(
                    "Input.dispatchTouchEvent",
                    {"type": "touchMove", "touchPoints": [{"x": 200, "y": y}]},
                )
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

        swipe_up()
        touch_page.wait_for_timeout(900)  # Let native momentum finish before checking the landing.
        assert abs(touch_page.locator("#doa").bounding_box()["y"]) < 2
        touch_page.locator('.invitation-nav a[href="#turut-mengundang"]').click()
        swipe_up()
        touch_page.wait_for_timeout(900)
        bounds = touch_page.locator("#turut-mengundang").bounding_box()
        assert bounds["y"] < 0 and bounds["y"] + bounds["height"] >= 843
        touch_page.locator(".family-signoff").scroll_into_view_if_needed()
        expect(touch_page.locator(".family-signoff")).to_be_in_viewport()
        touch_context.close()
        print("PASS: touch page turns and complete reading of long sections")
        # Editor works as a local file and preserves tokens when editing names.
        editor = context.new_page()
        editor.on("pageerror", lambda error: errors.append(str(error)))
        editor.goto((ROOT / "tools/guests.html").as_uri())
        editor.locator("#csv-file").set_input_files(sample_csv)
        expect(editor.locator("#count")).to_have_text("800 dari 800 tamu")
        editor.locator("#search").fill("Tamu Contoh 800")
        expect(editor.locator("#count")).to_have_text("1 dari 800 tamu")
        editor.locator("#rows input").first.fill('Bapak Ahmad, Ibu "Sari"')
        with editor.expect_download() as event:
            editor.locator("#export-guests").click()
        with Path(event.value.path()).open(encoding="utf-8-sig", newline="") as f:
            exported = list(csv.DictReader(f))
        assert len(exported) == 800 and exported[-1]["name"] == 'Bapak Ahmad, Ibu "Sari"'
        assert exported[-1]["token"] == guests[-1]["token"]
        editor.locator("#base-url").fill("https://example.github.io/wedding/")
        for label, path in [("Salin khusus", "undangan/"), ("Salin tautan", "")]:
            editor.get_by_role("button", name=label).click()
            expected = f"https://example.github.io/wedding/{path}?guest={guests[-1]['token']}"
            editor.wait_for_function("async url => (await navigator.clipboard.readText()) === url", arg=expected)
        with editor.expect_download() as event:
            editor.locator("#export-links").click()
        with Path(event.value.path()).open(encoding="utf-8-sig", newline="") as f:
            links = list(csv.DictReader(f))
        assert (
            len(links) == 800 and links[0]["url"] == f"https://example.github.io/wedding/?guest={token}"
        )
        editor.locator("#csv-file").set_input_files(sample_csv)
        expect(editor.locator("#status")).to_contain_text("800 tamu berhasil")
        print("PASS: guest editor import, search, quote-safe CSV export, stable tokens, 800 share links")
        assert not errors, errors
        print("PASS: no JavaScript runtime errors")
        browser.close()
    server.shutdown()
    print("ALL CHECKS PASSED. Screenshots: test-results/")


if __name__ == "__main__":
    run()
