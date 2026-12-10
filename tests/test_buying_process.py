import allure

from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from utils.data_generator import DataGenerator

@allure.feature("Оформлення замовлення")
@allure.title("Перевірка обов'язкових полів доставки")
@allure.severity(allure.severity_level.NORMAL)
def test_required_shipping_fields(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)
    cart_page = CartPage(logged_in_driver)
    checkout_page = CheckoutPage(logged_in_driver)

    inventory_page.add_backpack()
    inventory_page.open_cart()
    cart_page.click_checkout()

    checkout_page.click_continue()

    with allure.step("Перевірка повідомлення про обов'язкове поле"):
        assert "First Name is required" in (
            checkout_page.get_error_message()
        )

@allure.feature("Оформлення замовлення")
@allure.title("Повний цикл оформлення покупки")
@allure.severity(allure.severity_level.BLOCKER)
def test_buying_process(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)
    cart_page = CartPage(logged_in_driver)
    checkout_page = CheckoutPage(logged_in_driver)

    inventory_page.add_backpack()
    inventory_page.open_cart()

    with allure.step("Перевірка наявності товару в кошику"):
        assert cart_page.has_product("Sauce Labs Backpack")

    cart_page.click_checkout()

    with allure.step("Генерація випадкових даних доставки"):
        shipping_data = DataGenerator.generate_shipping_data()

    checkout_page.fill_shipping_info(**shipping_data)
    checkout_page.click_continue()

    with allure.step("Перевірка сторінки підтвердження"):
        assert checkout_page.is_overview_opened()

    checkout_page.click_finish()

    with allure.step("Перевірка успішного завершення покупки"):
        assert checkout_page.get_success_message() == (
            "Thank you for your order!"
        )