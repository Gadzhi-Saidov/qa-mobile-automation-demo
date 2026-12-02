import re

import allure
from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_desc, by_id, by_text, money


class CartPage(BasePage):
    TITLE = by_id("productTV")
    ITEM_TITLES = by_id("titleTV")
    ITEMS_COUNT = by_id("itemsTV")  # "3 Items"
    TOTAL = by_id("totalPriceTV")  # "$ 59.98"
    CHECKOUT = by_desc("Confirms products for checkout")
    EMPTY_TITLE = by_text("No Items")
    GO_SHOPPING = by_id("shoppingBt")

    def wait_loaded(self):
        self.wait().until(lambda _: self.is_visible(self.EMPTY_TITLE, 1) or self.is_visible(self.CHECKOUT, 1))
        return self

    def is_empty(self) -> bool:
        return self.is_visible(self.EMPTY_TITLE)

    def item_names(self) -> list[str]:
        return [e.text for e in self.find_all(self.ITEM_TITLES)]

    def items_count(self) -> int:
        return int(re.search(r"\d+", self.text_of(self.ITEMS_COUNT)).group())

    def total(self) -> float:
        return money(self.text_of(self.TOTAL))

    def _row_button(self, product: str, description: str):
        # nearest row container of the product title that has the wanted button
        button = f'*[@content-desc="{description}"]'
        xpath = f'//*[@text="{product}"]/ancestor::*[.//{button}][1]//{button}'
        return self.scroll_to((AppiumBy.XPATH, xpath))

    @allure.step("Increase quantity of '{product}'")
    def increase(self, product: str):
        self._row_button(product, "Increase item quantity").click()
        return self

    @allure.step("Remove '{product}' from the cart")
    def remove(self, product: str):
        self._row_button(product, "Removes product from cart").click()
        return self

    @allure.step("Go shopping")
    def go_shopping(self):
        from pages.catalog_page import CatalogPage

        self.tap(self.GO_SHOPPING)
        return CatalogPage(self.driver).wait_loaded()

    @allure.step("Proceed to checkout")
    def proceed_to_checkout(self):
        self.tap(self.CHECKOUT)
        return self
