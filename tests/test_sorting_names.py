import allure
import pytest

from pages.inventory_page import InventoryPage


@allure.feature("Сортування товарів")
@allure.title("Сортування назв товарів ({direction})")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.parametrize(
    ("direction", "descending"),
    [
        pytest.param("A–Z", False, id="name_ascending"),
        pytest.param("Z–A", True, id="name_descending"),
    ],
)
def test_sort_products_by_name(logged_in_driver, direction, descending):
    inventory_page = InventoryPage(logged_in_driver)
    product_names = inventory_page.get_product_names()
    assert len(set(product_names)) > 1, "Очікували щонайменше дві різні назви"
    expected_names = sorted(product_names, reverse=descending)

    with allure.step("Підготовка каталогу з протилежним порядком назв"):
        opposite_names = expected_names[::-1]
        inventory_page.sort_by_name(descending=not descending)
        assert inventory_page.wait_for_product_name_order(opposite_names) == opposite_names

    inventory_page.sort_by_name(descending=descending)

    with allure.step(f"Перевірка порядку всіх назв у каталозі ({direction})"):
        assert inventory_page.wait_for_product_name_order(expected_names) == expected_names
