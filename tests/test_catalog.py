import allure
import pytest
from allure import severity_level as S

pytestmark = [allure.epic("Mobile (Android)"), allure.feature("Product catalog"), allure.tag("mobile", "catalog")]


@pytest.mark.smoke
@allure.story("Catalog")
@allure.title("Catalog opens with products, names and prices")
@allure.severity(S.BLOCKER)
@allure.tag("smoke")
@allure.description("After launch the catalog shows products, each with a name and a positive price.")
def test_catalog_shows_products(catalog):
    with allure.step("Check visible products"):
        titles = catalog.titles()
        assert len(titles) >= 2, "at least one row of products must be visible"
        assert all(titles), "every product has a name"
        assert all(price > 0 for price in catalog.prices())


@allure.story("Sorting")
@allure.title("Sort by name: {option}")
@allure.severity(S.NORMAL)
@allure.description("Product names follow the selected alphabetical order.")
@pytest.mark.parametrize(("option", "reverse"), [("name_asc", False), ("name_desc", True)])
def test_sort_by_name(catalog, option, reverse):
    titles = catalog.sort_by(option).titles()

    with allure.step("Check the order of names"):
        assert titles == sorted(titles, reverse=reverse)


@allure.story("Sorting")
@allure.title("Sort by price: {option}")
@allure.severity(S.NORMAL)
@allure.description("Product prices follow the selected order.")
@pytest.mark.parametrize(("option", "reverse"), [("price_asc", False), ("price_desc", True)])
def test_sort_by_price(catalog, option, reverse):
    prices = catalog.sort_by(option).prices()

    with allure.step("Check the order of prices"):
        assert prices == sorted(prices, reverse=reverse)


@allure.story("Product page")
@allure.title("Product page shows the same name and price as the catalog")
@allure.severity(S.CRITICAL)
@allure.description("Data on the product page matches the catalog card it was opened from.")
def test_product_details_match_catalog(catalog):
    catalog.sort_by("name_asc")
    name, price = catalog.titles()[0], catalog.prices()[0]

    product = catalog.open_product(name)

    with allure.step(f"Check name '{name}' and price {price}"):
        assert product.title() == name
        assert product.price() == price
