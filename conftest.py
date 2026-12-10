import os
import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage

@pytest.fixture(scope="function")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--incognito")

    chrome_binary = os.getenv("CHROME_BINARY")
    if chrome_binary:
        options.binary_location = chrome_binary

    browser = webdriver.Chrome(options=options)

    try:
        yield browser
    finally:
        browser.quit()

@pytest.fixture
def logged_in_driver(driver):
    with allure.step("Авторизація стандартного користувача"):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login("standard_user", "secret_sauce")

        inventory_page = InventoryPage(driver)
        assert inventory_page.is_opened()

    return driver

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when in ("setup", "call") and report.failed:
        browser = item.funcargs.get("driver")

        if browser is not None:
            allure.attach(
                browser.get_screenshot_as_png(),
                name="Скріншот помилки",
                attachment_type=allure.attachment_type.PNG
            )