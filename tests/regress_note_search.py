"""Isolated real-browser regression for the notebook search and subject filters."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from os import environ
from threading import Thread
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=ROOT)) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/notes.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=environ.get("CHROMIUM_EXECUTABLE"))
        for width, height in [(390, 844), (1280, 800)]:
            context = browser.new_context(viewport={"width": width, "height": height})
            page = context.new_page()
            page.goto(url)
            expect(page.get_by_text("No notes yet")).to_be_visible()
            page.evaluate("""() => new Promise((resolve, reject) => {
                const request = indexedDB.open('studycanvas_db', 1);
                request.onerror = () => reject(request.error);
                request.onsuccess = () => {
                    const db = request.result;
                    const tx = db.transaction('notes', 'readwrite');
                    tx.oncomplete = () => { db.close(); resolve(); };
                    tx.onerror = () => reject(tx.error);
                    const date = '2026-11-20T10:00:00.000Z';
                    tx.objectStore('notes').put({id:'synthetic-1', title:'Physics lab', subject:'physics', date, modified:date, pages:1});
                };
            })""")
            page.reload()
            expect(page.get_by_text("Physics lab", exact=True)).to_be_visible()
            search = page.get_by_role("textbox", name="Search notes")
            result = page.locator("#notes-results-status")
            search.fill("lab")
            expect(result).to_have_text("1 matching note")
            search.fill("does-not-exist")
            expect(result).to_have_text("0 matching notes")
            expect(page.get_by_text("No matching notes", exact=True)).to_be_visible()
            search.press("Escape")
            expect(search).to_have_value("")
            expect(search).to_be_focused()
            expect(page.get_by_text("Physics lab", exact=True)).to_be_visible()
            math = page.locator("#filter-chips").get_by_role("button", name="Math", exact=True)
            math.click()
            expect(math).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#filter-chips").get_by_role("button", name="All", exact=True)).to_have_attribute("aria-pressed", "false")
            expect(result).to_have_text("0 matching notes")
            page.locator("#filter-chips").get_by_role("button", name="All", exact=True).click()
            search.fill("test")
            search.press("Tab")
            clear = page.get_by_role("button", name="Clear search")
            expect(clear).to_be_focused()
            clear.press("Enter")
            expect(search).to_be_focused()
            expect(search).to_have_value("")
            expect(page.get_by_text("Physics lab", exact=True)).to_be_visible()
            context.close()
            print(f"PASS notebook search at {width}x{height}", flush=True)
        browser.close()
