import allure

import config
from pages.base_page import BasePage, by_desc, by_id


class LoginPage(BasePage):
    TITLE = by_id("loginTV")
    USERNAME = by_id("nameET")
    PASSWORD = by_id("passwordET")
    LOGIN = by_desc("Tap to login with given credentials")
    USERNAME_ERROR = by_id("nameErrorTV")
    PASSWORD_ERROR = by_id("passwordErrorTV")

    def wait_loaded(self):
        self.find(self.TITLE)
        return self

    @allure.step("Log in as '{username}'")
    def login(self, username: str = config.USERNAME, password: str = config.PASSWORD):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.tap(self.LOGIN)
        return self

    def username_error(self) -> str:
        return self.text_of(self.USERNAME_ERROR)

    def password_error(self) -> str:
        return self.text_of(self.PASSWORD_ERROR)
