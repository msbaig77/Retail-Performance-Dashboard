"""Takes high-res screenshots of all 3 dashboard pages using Playwright."""
from playwright.sync_api import sync_playwright
from pathlib import Path

URL = "http://localhost:8767/dashboard.html"
OUT = Path(__file__).parent / "screenshots"

pages = [
    ("1_overview.png",            f"{URL}?page=p1",                          1440, 1050),
    ("2_store_deep_dive.png",     f"{URL}?page=p2&store=Downtown Flagship",  1440, 1500),
    ("3_external_factors.png",   f"{URL}?page=p3",                          1440, 1000),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for fname, url, w, h in pages:
        page = browser.new_page(viewport={"width": w, "height": h})
        page.goto(url, wait_until="networkidle")
        page.wait_for_timeout(1200)
        path = str(OUT / fname)
        page.screenshot(path=path, full_page=False)
        print(f"Saved {fname}")
        page.close()
    browser.close()
