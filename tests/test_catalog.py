import allure
import pytest

pytestmark = allure.feature("Product catalog")


@pytest.mark.smoke
@allure.title("Catalog opens with products, names and prices")
def test_catalog_shows_products(catalog):
    titles = catalog.titles()

    assert len(titles) >= 2, "at least one row of products must be visible"
    assert all(titles), "every product has a name"
    assert all(price > 0 for price in catalog.prices())


@allure.title("Sort by name: {option}")
@pytest.mark.parametrize(("option", "reverse"), [("name_asc", False), ("name_desc", True)])
def test_sort_by_name(catalog, option, reverse):
    titles = catalog.sort_by(option).titles()

    assert titles == sorted(titles, reverse=reverse)


@allure.title("Sort by price: {option}")
@pytest.mark.parametrize(("option", "reverse"), [("price_asc", False), ("price_desc", True)])
def test_sort_by_price(catalog, option, reverse):
    prices = catalog.sort_by(option).prices()

    assert prices == sorted(prices, reverse=reverse)


@allure.title("Product page shows the same name and price as the catalog")
def test_product_details_match_catalog(catalog):
    catalog.sort_by("name_asc")
    name, price = catalog.titles()[0], catalog.prices()[0]

    product = catalog.open_product(name)

    assert product.title() == name
    assert product.price() == price
