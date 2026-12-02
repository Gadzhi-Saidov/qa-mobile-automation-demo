import allure
import pytest

import config
from pages.checkout_pages import CompletePage, PaymentPage, ReviewPage, ShippingPage
from pages.login_page import LoginPage

pytestmark = allure.feature("Checkout")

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
@allure.title("Guest buys a product end to end: login, address, payment, review, order")
def test_full_checkout(catalog):
    product = catalog.open_product(BACKPACK)
    price = product.price()
    product.set_quantity(2).add_to_cart()
    product.open_cart().proceed_to_checkout()

    LoginPage(catalog.driver).wait_loaded().login()
    ShippingPage(catalog.driver).wait_loaded().fill().to_payment()
    PaymentPage(catalog.driver).wait_loaded().fill().review_order()
    review = ReviewPage(catalog.driver).wait_loaded()

    with allure.step("Review shows items and total with delivery"):
        assert review.items_count() == 2
        assert review.total() == round(2 * price + config.DELIVERY_FEE, 2)

    complete = review.place_order().wait_loaded()
    assert complete.text_of(CompletePage.THANK_YOU) == "Thank you for your order"


@allure.title("Login validation: {case}")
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

    actual = login_page.username_error() if field == "username" else login_page.password_error()
    assert actual == error
    assert login_page.is_visible(LoginPage.TITLE), "user stays on the login screen"


@allure.title("Shipping address is required")
def test_shipping_address_required(shipping_page):
    shipping_page.to_payment()

    assert shipping_page.text_of(ShippingPage.FULL_NAME_ERROR) == "Please provide your full name."
    assert shipping_page.is_visible(ShippingPage.TITLE), "user stays on the address step"


@allure.title("Card details are required")
def test_card_details_required(shipping_page):
    payment = shipping_page.fill().to_payment().wait_loaded()

    payment.review_order()

    for error in (PaymentPage.NAME_ERROR, PaymentPage.EXPIRATION_ERROR, PaymentPage.SECURITY_CODE_ERROR):
        assert payment.scroll_to(error).text == "Value looks invalid."
    assert payment.is_visible(PaymentPage.CARD_NUMBER), "user stays on the payment step"
