import datetime
import re
import pytest
from playwright.sync_api import Page

BASE = "http://localhost:5500/web/index.html"


def formatted_today_string():
    today = datetime.date.today()
    weekday = today.strftime("%A")
    month = today.strftime("%B")
    day = today.day
    year = today.year
    return f"{weekday}, {month} {day}, {year}"


def find_visible_link_by_text(page: Page, text: str) -> bool:
    locator = page.get_by_role("link", name=re.compile(text, re.IGNORECASE))
    return locator.count() > 0 and locator.first.is_visible()


@pytest.fixture(autouse=True)
def open_base(page: Page):
    page.goto(BASE)
    yield


def test_header_logo_and_title(page: Page):
    page.set_viewport_size({"width": 1280, "height": 800})

    logo = page.locator('img[alt*="Teton"], img[alt*="Chamber"]')
    assert logo.count() > 0 and logo.first.is_visible(), "Logo not visible."

    body = page.locator("body").inner_text()
    assert (
        "Teton Idaho Chamber of Commerce" in body
        or "Teton Idaho CoC" in body
    ), "Site name not found."

    assert "teton" in page.title().lower()


def test_header_links_in_screen_view(page: Page):
    page.set_viewport_size({"width": 1130, "height": 768})

    assert find_visible_link_by_text(page, "Home"), "Home link not visible."
    assert find_visible_link_by_text(page, "Join"), "Join link not visible."


def test_header_hamburger_on_phone_shows_links(page: Page):
    page.set_viewport_size({"width": 375, "height": 812})

    hamburger = page.locator("#hamburger-menu")
    assert hamburger.count() > 0, "Hamburger menu button not found."
    hamburger.click()

    assert find_visible_link_by_text(page, "home"), "Home link not visible in phone menu."
    assert find_visible_link_by_text(page, "join"), "Join link not visible in phone menu."
    assert find_visible_link_by_text(page, "directory"), "Directory link not visible in phone menu."


def test_social_icons_visible(page: Page):
    pinterest = page.locator('a[href*="pinterest"]')
    instagram = page.locator('a[href*="instagram"]')

    assert pinterest.count() > 0 and pinterest.first.is_visible(), "Pinterest link not visible."
    assert instagram.count() > 0 and instagram.first.is_visible(), "Instagram link not visible."


def test_todays_date_is_displayed(page: Page):
    expected = formatted_today_string()
    body = page.locator("body").inner_text()
    assert expected in body, f"Expected date '{expected}' not found on page."


def test_footer_map_icon_exists(page: Page):
    map_link = page.locator('footer a[href*="https://maps.app.goo.gl/"]')
    assert map_link.count() > 0, "Google Maps link not found in footer."
    href = map_link.first.get_attribute("href")
    assert href and "goo.gl" in href.lower(), "Map link does not point to Google Maps."


def test_footer_contact_info(page: Page):
    body = page.locator("body").inner_text().lower()
    assert "info@tetonchamber.org" in body, "Email not found."
    phone_ok = re.search(r"208[^\d]*458[^\d]*4444", body) is not None
    assert phone_ok, "Phone number not found."