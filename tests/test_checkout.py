import allure
import pytest
from allure import severity_level as S

import config
from pages.checkout_pages import CompletePage, PaymentPage, ReviewPage, ShippingPage
from pages.login_page import LoginPage

pytestmark = [allure.epic("Mobile (Android)"), allure.feature("Checkout"), allure.tag("mobile", "checkout")]

BACKPACK = "Sauce Labs Backpack"


@pytest.fixture
def login_page(catalog) -> LoginPage:
    """Guest proceeds to checkout with a product in the cart and lands on the login screen."""
    catalog.open_product(BACKPACK).add_to_cart().open_cart().proceed_to_checkout()
    return LoginPage(catalog.driver).wait_loaded()


@pytest.fixture
def shipping_page(login_page) -> ShippingPage:
    login_page.login()
    return ShippingPage(login_page.driver).wait_loaded()


@pytest.mark.smoke
@allure.story("Purchase")
@allure.title("Guest buys a product end to end: login, address, payment, review, order")
@allure.severity(S.BLOCKER)
@allure.tag("smoke", "e2e")
@allure.description("Cart → login → shipping address → payment → review → order. Checks total = items + delivery.")
def test_full_checkout(catalog):
    product = catalog.open_product(BACKPACK)
    price = product.price()
    product.set_quantity(2).add_to_cart()
    product.open_cart().proceed_to_checkout()

    LoginPage(catalog.driver).wait_loaded().login()
    ShippingPage(catalog.driver).wait_loaded().fill().to_payment()
    PaymentPage(catalog.driver).wait_loaded().fill().review_order()
    review = ReviewPage(catalog.driver).wait_loaded()

    with allure.step(f"Check review: 2 items, total = 2 × {price} + delivery {config.DELIVERY_FEE}"):
        assert review.items_count() == 2
        assert review.total() == round(2 * price + config.DELIVERY_FEE, 2)

    complete = review.place_order().wait_loaded()
    with allure.step("Check the order is complete"):
        assert complete.text_of(CompletePage.THANK_YOU) == "Thank you for your order"


@allure.story("Login")
@allure.title("Login validation: {case}")
@allure.severity(S.CRITICAL)
@allure.tag("security")
@allure.description("Negative check: an error is shown and the user stays on the login screen.")
@pytest.mark.parametrize(
    ("case", "username", "password", "field", "error"),
    [
        pytest.param("empty username", "", "secret", "username", "Username is required", id="empty-username"),
        pytest.param("empty password", "bod@example.com", "", "password", "Enter Password", id="empty-password"),
        pytest.param(
            "locked out user",
            config.LOCKED_USERNAME,
            "10203040",
            "password",
            "Sorry this user has been locked out.",
            id="locked-out",
        ),
    ],
)
def test_login_validation(login_page, case, username, password, field, error):
    login_page.login(username, password)

    with allure.step(f"Check {field} error: '{error}'"):
        actual = login_page.username_error() if field == "username" else login_page.password_error()
        assert actual == error
        assert login_page.is_visible(LoginPage.TITLE), "user stays on the login screen"


@allure.story("Shipping address")
@allure.title("Shipping address is required")
@allure.severity(S.NORMAL)
@allure.description("Negative check: an empty address form shows field errors and keeps the user on this step.")
def test_shipping_address_required(shipping_page):
    shipping_page.to_payment()

    with allure.step("Check the full name error"):
        assert shipping_page.text_of(ShippingPage.FULL_NAME_ERROR) == "Please provide your full name."
        assert shipping_page.is_visible(ShippingPage.TITLE), "user stays on the address step"


@allure.story("Payment")
@allure.title("Card details are required")
@allure.severity(S.NORMAL)
@allure.description("Negative check: empty card fields show 'Value looks invalid.' and keep the user on this step.")
def test_card_details_required(shipping_page):
    payment = shipping_page.fill().to_payment().wait_loaded()

    payment.review_order()

    with allure.step("Check card field errors"):
        for error in (PaymentPage.NAME_ERROR, PaymentPage.EXPIRATION_ERROR, PaymentPage.SECURITY_CODE_ERROR):
            assert payment.scroll_to(error).text == "Value looks invalid."
        assert payment.is_visible(PaymentPage.CARD_NUMBER), "user stays on the payment step"
