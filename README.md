# Mobile QA Automation Demo: Appium + Python (Android)

[![Mobile tests](https://github.com/Gadzhi-Saidov/qa-mobile-automation-demo/actions/workflows/mobile-tests.yml/badge.svg)](https://github.com/Gadzhi-Saidov/qa-mobile-automation-demo/actions/workflows/mobile-tests.yml)
[![Allure Report](https://img.shields.io/badge/Allure-report-orange)](https://Gadzhi-Saidov.github.io/qa-mobile-automation-demo/)

End-to-end tests for a native Android e-commerce app ([Sauce Labs My Demo App](https://github.com/saucelabs/my-demo-app-android)): catalog, product page, cart, login and the full checkout.
Every push runs the suite on an **Android emulator in GitHub Actions** and publishes an Allure report.

📊 **Latest test report:** https://Gadzhi-Saidov.github.io/qa-mobile-automation-demo/

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.12 |
| Mobile automation | Appium 4, UiAutomator2 driver, Appium-Python-Client |
| Test runner | pytest, pytest-rerunfailures |
| Design | Page Object Model, explicit waits, scroll-to-element helper |
| Reporting | Allure: Epic → Feature → Story, severity, tags, descriptions, action log, final screen of every test, UI hierarchy on failure |
| CI/CD | GitHub Actions: lint → Android 14 emulator (API 34) → Allure report on GitHub Pages, nightly runs |
| Code quality | ruff |

## What's covered (21 tests)

- **Catalog:** products are listed with names and prices; sorting by name and price in both directions; product page matches the catalog
- **Cart:** quantity controls (can't add zero items), cart badge, item count and **total = Σ price × quantity**, changing quantity in the cart, removing items, empty cart
- **Checkout:** full purchase as a guest (login → address → payment → review → order) with **total = items + delivery** check; validation of login (empty fields, locked-out user), shipping address and card details
- **Known bugs:** 3 defects found in the app, documented as tests (see below)

## Bugs found 🐞

| # | Bug | Severity | Test |
|---|---|---|---|
| 1 | Opening the 2nd product in the catalog crashes the app ("My Demo App keeps stopping"). Root cause in the app code: a lookup array has `null` at index 1 and only 6 entries, so products after the 6th crash too | Critical | `test_second_product_opens` |
| 2 | Adding one "Sauce Labs Bolt T-Shirt" puts **10** items in the cart | Major | `test_bolt_tshirt_quantity` |
| 3 | Empty card number on the payment step shows no error message: the code makes the field *label* visible instead of the error text | Minor | `test_card_number_error_message` |

All three tests describe the *correct* behaviour and are marked `xfail(strict=True)`: the pipeline stays green while the bug is known, and turns red as soon as it's fixed, which is the signal to remove the marker and keep the test as a regression check.

## Highlights

**Fast and independent tests.** One Appium session is shared by the whole run (starting a session is the slowest part of mobile testing), and before each test the app's data is wiped with `mobile: clearApp`. Every test starts clean, so tests don't depend on each other's order.

**Page Object Model.** Tests read like user scenarios:

```python
def test_full_checkout(catalog):
    product = catalog.open_product("Sauce Labs Backpack")
    price = product.price()
    product.set_quantity(2).add_to_cart()
    product.open_cart().proceed_to_checkout()

    LoginPage(catalog.driver).wait_loaded().login()
    ShippingPage(catalog.driver).wait_loaded().fill().to_payment()
    PaymentPage(catalog.driver).wait_loaded().fill().review_order()
    review = ReviewPage(catalog.driver).wait_loaded()

    assert review.total() == round(2 * price + DELIVERY_FEE, 2)
    review.place_order().wait_loaded()
```

**Stable locators.** Elements are found by resource-id and accessibility id (content-desc), not by screen coordinates. Long forms and lists are handled by a `scroll_to()` helper, because Android only renders what's on screen.

**Debugging-friendly.** A failed test gets a screenshot and the screen's UI hierarchy (XML) attached to the Allure report. The Appium server log is saved as a CI artifact. That's how the crash bug above was found: the attached screenshot showed the system "keeps stopping" dialog.

**Stable on CI.** A fresh emulator often shows a "System UI isn't responding" dialog on top of the app; the pipeline closes system dialogs before the run, and the test setup closes any crash dialog left by a previous test.

## Project structure

```
├── pages/
│   ├── base_page.py       # waits, scrolling, header (cart badge)
│   ├── catalog_page.py
│   ├── product_page.py
│   ├── cart_page.py
│   ├── login_page.py
│   └── checkout_pages.py  # shipping → payment → review → complete
├── tests/
│   ├── test_catalog.py
│   ├── test_cart.py
│   ├── test_checkout.py
│   └── test_known_bugs.py # bugs found in the app (strict xfail)
├── conftest.py            # Appium session, app reset, failure attachments
├── config.py              # settings (overridable with env variables)
├── scripts/download_app.sh
└── .github/workflows/mobile-tests.yml
```

## Running locally

Requirements: Python 3.12+, Node.js 22+, Android SDK with an emulator (or a real device with USB debugging).

```bash
# 1. Appium server + Android driver
npm install -g appium
appium driver install uiautomator2
appium                                  # keep it running

# 2. In another terminal: start an emulator, then
python -m venv .venv
source .venv/bin/activate               # Windows: .venv\Scripts\activate
pip install -r requirements.txt
./scripts/download_app.sh               # downloads the demo APK to apps/

pytest                                  # all tests
pytest -m smoke                         # critical path only
pytest tests/test_checkout.py -v        # one area
```

Allure report (needs [Allure CLI](https://allurereport.org/docs/install/)):

```bash
allure serve allure-results
```

## Configuration

Settings live in [config.py](config.py) and can be overridden with environment variables, e.g. for a remote Appium server or a specific Android version:

```bash
APPIUM_URL=http://192.168.1.10:4723 PLATFORM_VERSION=14 pytest
```
