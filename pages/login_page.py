import allure
from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class LoginPage(BasePage):

    URL = "https://www.saucedemo.com/"

    USERNAME = (By.ID, "user-name")
    PASSWORD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    @allure.step("Відкриття сторінки авторизації")
    def open(self):
        self.open_url(self.URL)

    def is_opened(self):
        return self.driver.current_url == self.URL and self.find(self.LOGIN_BUTTON).is_displayed()

    @allure.step("Введення імені користувача: {username}")
    def enter_username(self, username):
        self.enter_text(self.USERNAME, username)

    def enter_password(self, password):
        with allure.step("Введення пароля"):
            self.enter_text(self.PASSWORD, password)

    @allure.step("Натискання кнопки входу")
    def click_login(self):
        self.click(self.LOGIN_BUTTON)

    def login(self, username, password):
        with allure.step("Авторизація користувача"):
            self.enter_username(username)
            self.enter_password(password)
            self.click_login()

    @allure.step("Отримання повідомлення про помилку")
    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)
