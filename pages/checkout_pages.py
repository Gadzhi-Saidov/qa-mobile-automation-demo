"""Checkout flow: shipping address -> payment -> review -> complete."""

import re

import allure

from pages.base_page import BasePage, by_desc, by_id, money


class ShippingPage(BasePage):
    TITLE = by_id("enterShippingAddressTV")
    FULL_NAME = by_id("fullNameET")
    ADDRESS = by_id("address1ET")
    CITY = by_id("cityET")
    ZIP = by_id("zipET")
    COUNTRY = by_id("countryET")
    TO_PAYMENT = by_desc("Saves user info for checkout")
    FULL_NAME_ERROR = by_id("fullNameErrorTV")
    ADDRESS_ERROR = by_id("address1ErrorTV")

    def wait_loaded(self):
        self.wait().until(lambda _: self.find(self.TITLE).text == "Enter a shipping address")
        return self

    @allure.step("Fill in the shipping address")
    def fill(self, full_name="Rebecca Winter", address="Mandorley 112", city="Truro", zip_code="89750", country="UK"):
        self.type(self.FULL_NAME, full_name)
        self.type(self.ADDRESS, address)
        self.type(self.CITY, city)
        self.type(self.ZIP, zip_code)
        self.type(self.COUNTRY, country)
        return self

    @allure.step("Go to payment")
    def to_payment(self):
        self.scroll_to(self.TO_PAYMENT).click()
        return PaymentPage(self.driver)


class PaymentPage(BasePage):
    TITLE = by_id("enterPaymentMethodTV")
    NAME = by_id("nameET")
    CARD_NUMBER = by_id("cardNumberET")
    EXPIRATION = by_id("expirationDateET")
    SECURITY_CODE = by_id("securityCodeET")
    REVIEW_ORDER = by_desc("Saves payment info and launches screen to review checkout data")
    NAME_ERROR = by_id("nameErrorTV")
    CARD_NUMBER_ERROR = by_id("cardNumberErrorTV")
    EXPIRATION_ERROR = by_id("expirationDateErrorTV")
    SECURITY_CODE_ERROR = by_id("securityCodeErrorTV")

    def wait_loaded(self):
        self.find(self.TITLE)
        return self

    @allure.step("Fill in card details")
    def fill(self, name="Rebecca Winter", card="3258125675687891", expiration="0325", code="123"):
        self.type(self.NAME, name)
        self.type(self.CARD_NUMBER, card)
        self.type(self.EXPIRATION, expiration)
        self.type(self.SECURITY_CODE, code)
        return self

    @allure.step("Review order")
    def review_order(self):
        self.scroll_to(self.REVIEW_ORDER).click()
        return ReviewPage(self.driver)


class ReviewPage(BasePage):
    TITLE = by_id("enterShippingAddressTV")
    ITEMS = by_id("itemNumberTV")  # "2 Items"
    TOTAL = by_id("totalAmountTV")  # "$ 45.97"
    PLACE_ORDER = by_desc("Completes the process of checkout")

    def wait_loaded(self):
        self.wait().until(lambda _: self.find(self.TITLE).text == "Review your order")
        return self

    def items_count(self) -> int:
        return int(re.search(r"\d+", self.scroll_to(self.ITEMS).text).group())

    def total(self) -> float:
        return money(self.scroll_to(self.TOTAL).text)

    @allure.step("Place order")
    def place_order(self):
        self.scroll_to(self.PLACE_ORDER).click()
        return CompletePage(self.driver)


class CompletePage(BasePage):
    TITLE = by_id("completeTV")
    THANK_YOU = by_id("thankYouTV")

    def wait_loaded(self):
        self.find(self.TITLE)
        return self
