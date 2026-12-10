import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage

class CartPage(BasePage):

    TITLE = (By.CLASS_NAME, "title")
    PRODUCT_NAMES = (By.CLASS_NAME, "inventory_item_name")
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    CHECKOUT_BUTTON = (By.ID, "checkout")

    REMOVE_BACKPACK = (
        By.ID, "remove-sauce-labs-backpack"
    )

    @allure.step("Перевірка відкриття кошика")
    def is_opened(self):
        return self.get_text(self.TITLE) == "Your Cart"

    @allure.step("Отримання назв товарів у кошику")
    def get_product_names(self):
        elements = self.find_all(self.PRODUCT_NAMES)
        return [element.text for element in elements]

    @allure.step("Перевірка наявності товару: {product_name}")
    def has_product(self, product_name):
        return product_name in self.get_product_names()

    @allure.step("Видалення рюкзака з кошика")
    def remove_backpack(self):
        self.click(self.REMOVE_BACKPACK)

    @allure.step("Перевірка, що кошик порожній")
    def is_empty(self):
        return self.wait.until(
            EC.invisibility_of_element_located(self.CART_ITEMS)
        )

    @allure.step("Перехід до оформлення замовлення")
    def click_checkout(self):
        self.click(self.CHECKOUT_BUTTON)