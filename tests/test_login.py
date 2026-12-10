import allure

from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage

@allure.feature("Авторизація")
@allure.title("Успішна авторизація користувача")
@allure.severity(allure.severity_level.CRITICAL)
def test_successful_login(driver):
    login_page = LoginPage(driver)
    inventory_page = InventoryPage(driver)

    login_page.open()
    login_page.login("standard_user", "secret_sauce")

    with allure.step("Перевірка успішного входу"):
        assert inventory_page.is_opened()

@allure.feature("Авторизація")
@allure.title("Авторизація з неправильним паролем")
@allure.severity(allure.severity_level.NORMAL)
def test_invalid_password(driver):
    login_page = LoginPage(driver)

    login_page.open()
    login_page.login("standard_user", "wrong_password")

    with allure.step("Перевірка повідомлення про помилку"):
        assert "Username and password do not match" in (
            login_page.get_error_message()
        )

@allure.feature("Авторизація")
@allure.title("Авторизація заблокованого користувача")
@allure.severity(allure.severity_level.NORMAL)
def test_locked_user(driver):
    login_page = LoginPage(driver)

    login_page.open()
    login_page.login("locked_out_user", "secret_sauce")

    with allure.step("Перевірка повідомлення про блокування"):
        assert "Sorry, this user has been locked out" in (
            login_page.get_error_message()
        )