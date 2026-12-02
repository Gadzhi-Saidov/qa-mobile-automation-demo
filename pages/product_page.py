import allure

from pages.base_page import BasePage, by_desc, by_id, money


class ProductPage(BasePage):
    TITLE = by_id("productTV")
    PRICE = by_id("priceTV")
    QUANTITY = by_id("noTV")
    PLUS = by_desc("Increase item quantity")
    MINUS = by_desc("Decrease item quantity")
    ADD_TO_CART = by_desc("Tap to add product to cart")

    def wait_loaded(self, name: str):
        self.wait().until(lambda _: self.find(self.TITLE).text == name)
        return self

    def title(self) -> str:
        return self.text_of(self.TITLE)

    def price(self) -> float:
        return money(self.text_of(self.PRICE))

    def quantity(self) -> int:
        return int(self.scroll_to(self.QUANTITY).text)

    @allure.step("Set quantity to {target}")
    def set_quantity(self, target: int):
        while self.quantity() < target:
            self.tap(self.PLUS)
        while self.quantity() > target:
            self.tap(self.MINUS)
        return self

    def add_to_cart_enabled(self) -> bool:
        return self.scroll_to(self.ADD_TO_CART).is_enabled()

    @allure.step("Add to cart")
    def add_to_cart(self):
        self.scroll_to(self.ADD_TO_CART).click()
        return self
