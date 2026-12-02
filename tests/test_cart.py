import allure
import pytest

pytestmark = allure.feature("Cart")

BACKPACK = "Sauce Labs Backpack"
ONESIE = "Sauce Labs Onesie"


@allure.title("Quantity buttons on the product page")
def test_quantity_controls(catalog):
    product = catalog.open_product(BACKPACK)
    assert product.quantity() == 1

    product.set_quantity(3)
    assert product.quantity() == 3

    product.set_quantity(0)
    assert not product.add_to_cart_enabled(), "can't add zero items"


@pytest.mark.smoke
@allure.title("Cart badge counts every added item")
def test_cart_badge(catalog):
    assert catalog.cart_count() == 0

    catalog.open_product(BACKPACK).set_quantity(2).add_to_cart()

    assert catalog.cart_count() == 2


@allure.title("Cart lists products with correct item count and total")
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

    assert sorted(cart.item_names()) == sorted([BACKPACK, ONESIE])
    assert cart.items_count() == 3
    assert cart.total() == round(2 * backpack_price + onesie_price, 2)


@allure.title("Changing quantity in the cart updates the total")
def test_cart_quantity_updates_total(catalog):
    product = catalog.open_product(BACKPACK)
    price = product.price()
    cart = product.add_to_cart().open_cart()

    cart.increase(BACKPACK)

    assert cart.items_count() == 2
    assert cart.total() == round(2 * price, 2)


@allure.title("Removing the last product empties the cart")
def test_remove_from_cart(catalog):
    cart = catalog.open_product(BACKPACK).add_to_cart().open_cart()

    cart.remove(BACKPACK)

    assert cart.is_empty()
    assert cart.cart_count() == 0


@allure.title("Empty cart offers to go shopping")
def test_empty_cart(catalog):
    cart = catalog.open_cart()

    assert cart.is_empty()
    cart.go_shopping()
