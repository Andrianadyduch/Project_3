import allure
import pytest
from faker import Faker

from pages.login_page import LoginPage


@allure.feature("Авторизація")
@allure.title("Обов’язкові поля входу ({case_title})")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(
    ("case_title", "username", "fill_password", "expected_error"),
    [
        pytest.param(
            "порожній логін", "", True, "Username is required", id="empty_username"
        ),
        pytest.param(
            "порожній пароль",
            "standard_user",
            False,
            "Password is required",
            id="empty_password",
        ),
        pytest.param(
            "обидва поля порожні",
            "",
            False,
            "Username is required",
            id="both_empty",
        ),
    ],
)
def test_login_with_required_fields_empty(
    driver, case_title, username, fill_password, expected_error
):
    login_page = LoginPage(driver)
    login_page.open()

    if username:
        login_page.enter_username(username)
    if fill_password:
        login_page.enter_password(Faker().password())

    login_page.click_login()

    with allure.step("Перевірка повідомлення й відкритої форми входу"):
        assert expected_error in login_page.get_error_message()
        assert login_page.is_opened()
