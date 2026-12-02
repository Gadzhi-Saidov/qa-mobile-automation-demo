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

pytestmark = [allure.feature("Known bugs"), allure.severity(allure.severity_level.CRITICAL)]

APP_RUNNING_IN_FOREGROUND = 4  # Appium app state


@pytest.mark.xfail(strict=True, reason="BUG: app crashes when the 2nd product of the catalog is opened")
@allure.title("Opening the second product in the catalog must not crash the app")
def test_second_product_opens(catalog):
    second = catalog.sort_by("name_asc").titles()[1]

    try:
        catalog.open_product(second)
    except WebDriverException:
        pass  # the product page never showed up; check below whether the app survived

    assert catalog.driver.query_app_state(config.APP_PACKAGE) == APP_RUNNING_IN_FOREGROUND, "app crashed"


@pytest.mark.xfail(strict=True, reason="BUG: 'Sauce Labs Bolt T-Shirt' is always added 10 times")
@allure.title("Adding one Bolt T-Shirt puts exactly one item in the cart")
def test_bolt_tshirt_quantity(catalog):
    catalog.open_product("Sauce Labs Bolt T-Shirt").add_to_cart()

    assert catalog.cart_count() == 1
