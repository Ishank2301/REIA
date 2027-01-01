from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 375, "height": 800})
    page.goto("http://api:8000")
    for field, value in {'price': 12, 'area': 500, 'down': 50, 'term': 5, 'rate': 0, 'growth': 0, 'rent': 100, 'cost': 200}.items():
        page.locator("#" + field).fill(str(value))
    page.locator("form button").click()
    expect(page.locator("#results")).to_contain_text("₹10,000.00")
    browser.close()
