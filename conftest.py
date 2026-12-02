import time

import allure
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import WebDriverException

import config
from pages.catalog_page import CatalogPage


@pytest.fixture(scope="session")
def driver():
    """One Appium session for the whole run: starting a session is the slowest part of mobile tests."""
    options = UiAutomator2Options()  # sets platformName=Android, automationName=UiAutomator2
    options.device_name = config.DEVICE_NAME
    if config.PLATFORM_VERSION:
        options.platform_version = config.PLATFORM_VERSION
    options.app = config.APP_PATH
    options.app_wait_activity = config.APP_WAIT_ACTIVITY
    options.auto_grant_permissions = True
    options.set_capability("appium:newCommandTimeout", 300)
    options.set_capability("appium:uiautomator2ServerLaunchTimeout", 120_000)
    options.set_capability("appium:adbExecTimeout", 60_000)
    options.set_capability("appium:disableWindowAnimation", True)

    drv = webdriver.Remote(config.APPIUM_URL, options=options)
    yield drv
    drv.quit()


def _close_system_dialogs(driver) -> None:
    """Close "App keeps stopping" left by a crash and "isn't responding" from a slow emulator."""
    for button_id in ("android:id/aerr_close", "android:id/aerr_wait"):
        for button in driver.find_elements(AppiumBy.ID, button_id):
            button.click()


@pytest.fixture(autouse=True)
def fresh_app(driver):
    """Every test starts from a clean app: no cart, not logged in, default sorting."""
    with allure.step("Reset the app to a clean state"):
        for attempt in range(1, 4):
            try:
                _close_system_dialogs(driver)
                driver.execute_script("mobile: clearApp", {"appId": config.APP_PACKAGE})
                driver.activate_app(config.APP_PACKAGE)
                CatalogPage(driver).wait_loaded()
                return
            except WebDriverException:
                # CI emulators sometimes freeze (the app hogs the UI thread):
                # kill the app, go to the home screen, wait and try again
                if attempt == 3:
                    _dump_screen(driver)
                    raise
                _force_stop_app(driver)
                time.sleep(10)


def _force_stop_app(driver) -> None:
    for action in (
        lambda: driver.terminate_app(config.APP_PACKAGE),
        lambda: driver.press_keycode(3),  # HOME
    ):
        try:
            action()
        except WebDriverException:
            pass


def _dump_screen(driver) -> None:
    """Debug output for a failed reset; must never hide the original error."""
    try:
        print("current activity:", driver.current_activity)
        print(driver.page_source[:6000])
    except WebDriverException as exc:
        print("could not read the screen:", exc.msg)


@pytest.fixture
def catalog(driver) -> CatalogPage:
    return CatalogPage(driver)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach the final screen to every test; on failure also the screen's UI hierarchy (XML)."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" or (report.when == "setup" and report.failed):
        drv = item.funcargs.get("driver")
        if drv is not None:
            try:
                name = "screenshot on failure" if report.failed else "final screen"
                allure.attach(drv.get_screenshot_as_png(), name, allure.attachment_type.PNG)
                if report.failed:
                    allure.attach(drv.page_source, "page source", allure.attachment_type.XML)
            except Exception:  # noqa: BLE001 - never hide the real failure
                pass
