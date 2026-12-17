"""Run against tests/serve.py on port 8800 with a disposable browser."""
import os
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8800"


def exercise(browser, options):
    with browser.new_context(**options) as context:
        page = context.new_page()
        page.goto(BASE + "/notes.html")
        assert page.evaluate("""() => new Promise(resolve => {
            if (navigator.serviceWorker.controller) return resolve(true);
            navigator.serviceWorker.addEventListener('controllerchange', () => resolve(true), {once:true});
            setTimeout(() => resolve(false), 5000);
        })""")
        page.click("#fab-btn")
        page.fill("#nn-title", "Offline lab notebook")
        page.click("#nn-create")
        page.wait_for_url("**/canvas.html?id=*")
        board_url = page.url
        assert page.locator("#btn-export-pdf").is_visible()
        page.close()
        context.set_offline(True)
        page = context.new_page()
        home = page.goto(BASE + "/")
        assert home.from_service_worker and home.ok
        page.goto(BASE + "/notes.html")
        assert page.get_by_text("Offline lab notebook", exact=True).is_visible()
        page.goto(board_url)
        assert page.locator("#btn-export-pdf").is_visible()
        for label, key in (("Toggle grid", "g"), ("Toggle dark board background", "Enter")):
            toggle = page.get_by_role("button", name=label, pressed=False)
            toggle.focus()
            page.keyboard.press(key)
            pressed = page.get_by_role("button", name=label, pressed=True)
            assert pressed.is_visible() and "active" in pressed.get_attribute("class").split()
            pressed.click()
            released = page.get_by_role("button", name=label, pressed=False)
            assert released.is_visible() and "active" not in released.get_attribute("class").split()
        with page.expect_download() as output:
            page.click("#btn-export-pdf")
        assert output.value.suggested_filename.endswith(".pdf")
        cache_paths = page.evaluate("""async () => {
            const names = (await caches.keys()).filter(name => name.startsWith('studycanvas-app-shell-'));
            if (names.length !== 1) throw new Error('Expected one active offline shell');
            return (await (await caches.open(names[0])).keys()).map(({url}) => new URL(url))
                .map(u => [u.pathname, u.search]);
        }""")
        assert len(cache_paths) >= 12
        assert all(not query and not path.startswith("/_vercel/") for path, query in cache_paths)
        assert "/canvas.html" in {path for path, _ in cache_paths}
        context.set_offline(False)
        assert page.goto(BASE + "/missing-offline-test").status == 404


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
    exercise(browser, {})
    exercise(browser, dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True))
    print("PASS: desktop and phone cold offline notebook, board, accessible grid/theme, PDF, static-only cache, and online 404")
