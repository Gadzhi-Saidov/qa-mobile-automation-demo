"""Bugs found in the app under test.

These tests describe the correct behaviour and fail today. They are marked
`xfail(strict=True)`: the suite stays green while the bug exists, and turns red
as soon as the bug is fixed, so the marker gets removed and the test becomes
a normal regression check.
"""

import allure
import pytest
from selenium.common.exceptions import WebDriverException

import config
from pages.checkout_pages import PaymentPage, ShippingPage
from pages.login_page import LoginPage

pytestmark = allure.feature("Known bugs")

APP_RUNNING_IN_FOREGROUND = 4  # Appium app state
SAFE_POSITIONS = {0, 2, 3, 4, 5}  # catalog positions that open without crashing (see bug 1)


@pytest.mark.xfail(strict=True, reason="BUG 1: app crashes when the 2nd product of the catalog is opened")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("Opening the second product in the catalog must not crash the app")
def test_second_product_opens(catalog):
    second = catalog.sort_by("name_asc").titles()[1]

    try:
        catalog.open_product(second)
    except WebDriverException:
        pass  # the product page never showed up; check below whether the app survived

    assert catalog.driver.query_app_state(config.APP_PACKAGE) == APP_RUNNING_IN_FOREGROUND, "app crashed"


@pytest.mark.xfail(strict=True, reason="BUG 2: 'Sauce Labs Bolt T-Shirt' is always added 10 times")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("Adding one Bolt T-Shirt puts exactly one item in the cart")
def test_bolt_tshirt_quantity(catalog):
    bolt = "Sauce Labs Bolt T-Shirt"
    titles = catalog.sort_by("price_asc").titles()
    if bolt not in titles or titles.index(bolt) not in SAFE_POSITIONS:
        pytest.skip("Bolt T-Shirt is not reachable without hitting bug 1")

    catalog.open_product(bolt).add_to_cart()

    assert catalog.cart_count() == 1


@pytest.mark.xfail(strict=True, reason="BUG 3: no error message under an empty card number")
@allure.severity(allure.severity_level.MINOR)
@allure.title("Empty card number shows an error message")
def test_card_number_error_message(catalog):
    catalog.open_product("Sauce Labs Backpack").add_to_cart().open_cart().proceed_to_checkout()
    LoginPage(catalog.driver).wait_loaded().login()
    payment = ShippingPage(catalog.driver).wait_loaded().fill().to_payment().wait_loaded()

    payment.review_order()

    assert payment.is_visible(PaymentPage.CARD_NUMBER_ERROR), "no error text under the card number"
