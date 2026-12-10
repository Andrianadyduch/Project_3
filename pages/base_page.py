import allure
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class BasePage:

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            15,
            ignored_exceptions=(StaleElementReferenceException,)
        )

    @allure.step("Відкриття сторінки: {url}")
    def open_url(self, url):
        self.driver.get(url)

    def find(self, locator):
        return self.wait.until(
            EC.visibility_of_element_located(locator)
        )

    def find_all(self, locator):
        return self.wait.until(
            EC.visibility_of_all_elements_located(locator)
        )

    def click(self, locator):
        def click_element(driver):
            element = EC.element_to_be_clickable(locator)(driver)

            if element:
                element.click()
                return True

            return False

        self.wait.until(click_element)

    def get_text(self, locator):
        return self.wait.until(
            lambda driver: self.find(locator).text
        )

    def enter_text(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def wait_for_url(self, url_part):
        return self.wait.until(
            EC.url_contains(url_part)
        )