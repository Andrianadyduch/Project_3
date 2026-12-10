import allure
from pages.inventory_page import InventoryPage

@allure.feature("Сортування товарів")
@allure.title("Сортування за зростанням ціни")
@allure.severity(allure.severity_level.NORMAL)
def test_sort_price_ascending(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)

    inventory_page.sort_price_low_to_high()
    prices = inventory_page.get_product_prices()

    with allure.step("Перевірка порядку зростання цін"):
        assert len(prices) > 1
        assert prices == sorted(prices)

@allure.feature("Сортування товарів")
@allure.title("Сортування за спаданням ціни")
@allure.severity(allure.severity_level.NORMAL)
def test_sort_price_descending(logged_in_driver):
    inventory_page = InventoryPage(logged_in_driver)

    inventory_page.sort_price_high_to_low()
    prices = inventory_page.get_product_prices()

    with allure.step("Перевірка порядку спадання цін"):
        assert len(prices) > 1
        assert prices == sorted(prices, reverse=True)