import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage

class InventoryPage(BasePage):

    TITLE = (By.CLASS_NAME, "title")

    BACKPACK_BUTTON = (
        By.ID, "add-to-cart-sauce-labs-backpack"
    )

    BIKE_LIGHT_BUTTON = (
        By.ID, "add-to-cart-sauce-labs-bike-light"
    )

    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    PRODUCT_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRODUCT_PRICES = (By.CLASS_NAME, "inventory_item_price")

    @allure.step("Перевірка відкриття каталогу товарів")
    def is_opened(self):
        return (
            self.wait_for_url("inventory.html")
            and self.get_text(self.TITLE) == "Products"
        )

    @allure.step("Додавання рюкзака до кошика")
    def add_backpack(self):
        self.click(self.BACKPACK_BUTTON)

    @allure.step("Додавання велосипедного ліхтаря до кошика")
    def add_bike_light(self):
        self.click(self.BIKE_LIGHT_BUTTON)

    @allure.step("Перехід до кошика")
    def open_cart(self):
        self.click(self.CART_LINK)

    @allure.step("Отримання кількості товарів у кошику")
    def get_cart_count(self):
        return int(self.get_text(self.CART_BADGE))

    @allure.step("Сортування товарів за зростанням ціни")
    def sort_price_low_to_high(self):
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(
            "lohi"
        )

    @allure.step("Сортування товарів за спаданням ціни")
    def sort_price_high_to_low(self):
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(
            "hilo"
        )

    @allure.step("Вибір сортування товарів за назвою")
    def sort_by_name(self, descending):
        option = "za" if descending else "az"
        dropdown = self.wait.until(EC.element_to_be_clickable(self.SORT_DROPDOWN))
        Select(dropdown).select_by_value(option)

    @allure.step("Отримання назв товарів у порядку відображення")
    def get_product_names(self):
        return [element.text for element in self.find_all(self.PRODUCT_NAMES)]

    def wait_for_product_name_order(self, expected_names):
        last_names = []

        def matching_names(driver):
            nonlocal last_names
            last_names = [element.text for element in driver.find_elements(*self.PRODUCT_NAMES)]
            return last_names if last_names == expected_names else False

        try:
            return self.wait.until(matching_names, message=f"Очікуваний порядок назв: {expected_names!r}")
        except TimeoutException as error:
            error.add_note(f"Останній зчитаний порядок назв: {last_names!r}")
            raise

    @allure.step("Отримання списку цін товарів")
    def get_product_prices(self):
        elements = self.find_all(self.PRODUCT_PRICES)

        return [
            float(element.text.replace("$", ""))
            for element in elements
        ]
