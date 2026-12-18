"""Verify public section links and deep links keep headings visible."""
from os import environ
from pathlib import Path

from playwright.sync_api import sync_playwright


landing = environ.get("LANDING_URL") or (Path(__file__).resolve().parents[1] / "index.html").as_uri()
sections = {"features": "features-title", "how-it-works": "how-title", "faq": "faq-title", "about": "about-title"}


def assert_heading_visible(page, heading_id, height, label):
    heading = page.locator(f"#{heading_id}").bounding_box()
    header = page.locator(".site-header").bounding_box()
    assert heading and header, label
    bottom = header["y"] + header["height"]
    assert heading["y"] >= max(0, bottom) - 1, (label, heading, header)
    assert heading["y"] + heading["height"] <= height, (label, heading, height)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=environ.get("CHROMIUM_EXECUTABLE"))
    for width, height in [(320, 800), (390, 844), (844, 390), (1280, 800)]:
        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
        page.route("**/_vercel/insights/**", lambda route: route.abort())
        for anchor, heading_id in sections.items():
            page.goto(landing)
            page.locator(f'.site-nav a[href="#{anchor}"]').click()
            assert_heading_visible(page, heading_id, height, (width, height, anchor))
        page.goto(f"{landing}#faq")
        assert_heading_visible(page, "faq-title", height, (width, height, "deep link"))
        print(f"PASS {width}×{height}: all section links and FAQ deep link")
        page.close()
    browser.close()
