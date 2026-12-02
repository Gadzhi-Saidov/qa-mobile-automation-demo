import allure
import pytest
from allure import severity_level as S

pytestmark = [allure.epic("Mobile (Android)"), allure.feature("Cart"), allure.tag("mobile", "cart")]

BACKPACK = "Sauce Labs Backpack"
ONESIE = "Sauce Labs Onesie"


@allure.story("Quantity")
@allure.title("Quantity buttons on the product page")
@allure.severity(S.NORMAL)
@allure.description("+/- change the quantity; with 0 items the 'Add to cart' button is disabled.")
def test_quantity_controls(catalog):
    product = catalog.open_product(BACKPACK)
    with allure.step("Check default quantity = 1"):
        assert product.quantity() == 1

    product.set_quantity(3)
    with allure.step("Check quantity = 3"):
        assert product.quantity() == 3

    product.set_quantity(0)
    with allure.step("Check 'Add to cart' is disabled"):
        assert not product.add_to_cart_enabled(), "can't add zero items"


@pytest.mark.smoke
@allure.story("Cart badge")
@allure.title("Cart badge counts every added item")
@allure.severity(S.CRITICAL)
@allure.tag("smoke")
@allure.description("The header badge shows the total number of items in the cart.")
def test_cart_badge(catalog):
    with allure.step("Check the cart is empty"):
        assert catalog.cart_count() == 0

    catalog.open_product(BACKPACK).set_quantity(2).add_to_cart()

    with allure.step("Check badge = 2"):
        assert catalog.cart_count() == 2


@allure.story("Totals")
@allure.title("Cart lists products with correct item count and total")
@allure.severity(S.BLOCKER)
@allure.description("Two different products: the cart shows both, the item count and total = Σ price × quantity.")
def test_cart_totals(catalog, driver):
    backpack = catalog.open_product(BACKPACK)
    backpack_price = backpack.price()
    backpack.set_quantity(2).add_to_cart()
    driver.back()
    # the cheapest product: first in the list, so no scrolling past the app's crash bug
    onesie = catalog.sort_by("price_asc").open_product(ONESIE)
    onesie_price = onesie.price()
    onesie.add_to_cart()

    cart = onesie.open_cart()

    with allure.step(f"Check products, 3 items and total = 2 × {backpack_price} + {onesie_price}"):
        assert sorted(cart.item_names()) == sorted([BACKPACK, ONESIE])
        assert cart.items_count() == 3
        assert cart.total() == round(2 * backpack_price + onesie_price, 2)


@allure.story("Totals")
@allure.title("Changing quantity in the cart updates the total")
@allure.severity(S.CRITICAL)
@allure.description("Increasing the quantity of a product in the cart recalculates the count and the total.")
def test_cart_quantity_updates_total(catalog):
    product = catalog.open_product(BACKPACK)
    price = product.price()
    cart = product.add_to_cart().open_cart()

    cart.increase(BACKPACK)

    with allure.step(f"Check 2 items and total = 2 × {price}"):
        assert cart.items_count() == 2
        assert cart.total() == round(2 * price, 2)


@allure.story("Remove")
@allure.title("Removing the last product empties the cart")
@allure.severity(S.NORMAL)
@allure.description("After removing the only product the cart shows its empty state and the badge is gone.")
def test_remove_from_cart(catalog):
    cart = catalog.open_product(BACKPACK).add_to_cart().open_cart()

    cart.remove(BACKPACK)

    with allure.step("Check empty cart and no badge"):
        assert cart.is_empty()
        assert cart.cart_count() == 0


@allure.story("Empty cart")
@allure.title("Empty cart offers to go shopping")
@allure.severity(S.MINOR)
@allure.description("An empty cart shows 'No Items' and a button that leads back to the catalog.")
def test_empty_cart(catalog):
    cart = catalog.open_cart()

    with allure.step("Check empty state"):
        assert cart.is_empty()
    cart.go_shopping()
