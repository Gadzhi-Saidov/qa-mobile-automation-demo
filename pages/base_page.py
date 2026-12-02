import logging
import re

import allure
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config

Locator = tuple[str, str]
log = logging.getLogger("app")


def by_id(name: str) -> Locator:
    """Android resource-id of the app under test: 'cartBt' -> com.saucelabs...:id/cartBt"""
    return AppiumBy.ID, f"{config.APP_PACKAGE}:id/{name}"


def by_desc(description: str) -> Locator:
    """Accessibility id (content-desc on Android)."""
    return AppiumBy.ACCESSIBILITY_ID, description


def by_text(text: str) -> Locator:
    return AppiumBy.XPATH, f'//*[@text="{text}"]'


def money(text: str) -> float:
    """'$ 29.99' -> 29.99"""
    return float(re.search(r"[\d.]+", text.replace(",", "")).group())


class BasePage:
    # header, shared by all screens
    CART_BADGE = by_id("cartTV")
    CART_ICON = by_desc("View cart")
    SORT_ICON = by_id("sortIV")

    def __init__(self, driver: WebDriver):
        self.driver = driver

    # ---------- element helpers ----------

    def wait(self, timeout: float = config.TIMEOUT) -> WebDriverWait:
        return WebDriverWait(self.driver, timeout)

    def find(self, locator: Locator, timeout: float = config.TIMEOUT):
        return self.wait(timeout).until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: Locator) -> list:
        return [e for e in self.driver.find_elements(*locator) if e.is_displayed()]

    def tap(self, locator: Locator) -> None:
        log.info("tap %s", locator[1].split("/")[-1])
        self.find(locator).click()

    def text_of(self, locator: Locator) -> str:
        return self.find(locator).text

    def type(self, locator: Locator, value: str) -> None:
        log.info("type %r into %s", value, locator[1].split("/")[-1])
        field = self.scroll_to(locator)
        field.clear()
        if value:
            field.send_keys(value)
        self.hide_keyboard()

    def is_visible(self, locator: Locator, timeout: float = 3) -> bool:
        try:
            self.find(locator, timeout)
            return True
        except TimeoutException:
            return False

    def hide_keyboard(self) -> None:
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except WebDriverException:
            pass

    def scroll_to(self, locator: Locator, max_swipes: int = 8):
        """Scroll down until the element is on screen. Mobile lists only render what is visible."""
        for _ in range(max_swipes):
            if self.is_visible(locator, timeout=1):
                return self.find(locator, 1)
            log.info("scroll down to find %s", locator[1].split("/")[-1][:60])
            size = self.driver.get_window_size()
            self.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": int(size["width"] * 0.1),
                    "top": int(size["height"] * 0.25),
                    "width": int(size["width"] * 0.8),
                    "height": int(size["height"] * 0.5),
                    "direction": "down",
                    "percent": 0.7,
                },
            )
        return self.find(locator, 2)

    # ---------- header ----------

    def cart_count(self) -> int:
        badges = self.find_all(self.CART_BADGE)
        text = badges[0].text.strip() if badges else ""
        return int(text) if text.isdigit() else 0

    @allure.step("Open the cart")
    def open_cart(self):
        from pages.cart_page import CartPage

        self.tap(self.CART_ICON)
        return CartPage(self.driver).wait_loaded()
