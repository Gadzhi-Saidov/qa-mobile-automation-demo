import allure
from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_desc, by_id, money

SORT_OPTIONS = {
    "name_asc": "Ascending order by name",
    "name_desc": "Descending order by name",
    "price_asc": "Ascending order by price",
    "price_desc": "Descending order by price",
}


class CatalogPage(BasePage):
    TITLE = by_id("productTV")
    PRODUCT_TITLES = by_desc("Product Title")
    PRODUCT_PRICES = by_desc("Product Price")
    PRODUCT_IMAGES = by_desc("Product Image")

    def wait_loaded(self):
        self.wait().until(lambda _: self.find(self.TITLE).text == "Products")
        self.find(self.PRODUCT_TITLES)
        return self

    def titles(self) -> list[str]:
        return [e.text for e in self.find_all(self.PRODUCT_TITLES)]

    def prices(self) -> list[float]:
        return [money(e.text) for e in self.find_all(self.PRODUCT_PRICES)]

    @allure.step("Sort products: {option}")
    def sort_by(self, option: str):
        self.tap(self.SORT_ICON)
        self.tap(by_desc(SORT_OPTIONS[option]))
        self.find(self.PRODUCT_TITLES)
        return self

    @allure.step("Open product '{name}'")
    def open_product(self, name: str):
        from pages.product_page import ProductPage

        image = (
            AppiumBy.XPATH,
            f'//*[@content-desc="Product Title" and @text="{name}"]/..//*[@content-desc="Product Image"]',
        )
        self.scroll_to(image).click()
        return ProductPage(self.driver).wait_loaded(name)
