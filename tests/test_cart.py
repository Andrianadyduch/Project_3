import allure
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage

@allure.feature("Кошик")
@allure.title("Додавання товару до кошика")
@allure.severity(allure.severity_level.CRITICAL)
def test_add_product(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)
    cart_page = CartPage(logged_in_driver)

    inventory_page.add_backpack()
    inventory_page.open_cart()

    with allure.step("Перевірка наявності рюкзака в кошику"):
        assert cart_page.has_product("Sauce Labs Backpack")

@allure.feature("Кошик")
@allure.title("Видалення товару з кошика")
@allure.severity(allure.severity_level.NORMAL)
def test_remove_product(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)
    cart_page = CartPage(logged_in_driver)

    inventory_page.add_backpack()
    inventory_page.open_cart()
    cart_page.remove_backpack()

    with allure.step("Перевірка відсутності товарів у кошику"):
        assert cart_page.is_empty()

@allure.feature("Кошик")
@allure.title("Додавання декількох товарів до кошика")
@allure.severity(allure.severity_level.NORMAL)
def test_add_multiple_products(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)
    cart_page = CartPage(logged_in_driver)

    inventory_page.add_backpack()
    inventory_page.add_bike_light()

    with allure.step("Перевірка кількості товарів"):
        assert inventory_page.get_cart_count() == 2

    inventory_page.open_cart()

    with allure.step("Перевірка вмісту кошика"):
        assert cart_page.has_product("Sauce Labs Backpack")
        assert cart_page.has_product("Sauce Labs Bike Light")