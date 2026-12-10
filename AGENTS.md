# Автоматизовані тести Swag Labs

## Структура репозиторію

| Шлях | Призначення |
| --- | --- |
| `tests/` | UI-сценарії авторизації, роботи з кошиком, сортування та оформлення замовлення. |
| `pages/` | Об’єкти сторінок входу, каталогу, кошика й оформлення замовлення. `base_page.py` містить спільні операції Selenium та явні очікування. |
| `utils/data_generator.py` | Генерація синтетичних даних доставки й адрес електронної пошти. |
| `conftest.py` | Фікстури `driver` і `logged_in_driver`, налаштування Chrome та підключення скріншотів до Allure при збоях. |
| `pytest.ini`, `requirements.txt`, `Dockerfile` | Налаштування збору тестів і результатів Allure, залежності Python та контейнерне середовище. |
| `reports/` | Артефакти запусків, які створюються під час тестування та формування звіту. |
| `.agents/rules/` | Правила для UI, API, звітності та логування. |

У репозиторії є UI-тести. Правила API застосовуються під час додавання API-тестів або клієнтів.

## Стек технологій

- **Python** — мова тестів і допоміжного коду. Docker-образ використовує Python 3.12.
- **Selenium WebDriver** — автоматизація Chrome локально та Chromium у Docker. Фікстура запускає браузер у фоновому режимі.
- **Pytest** — збір і запуск тестів, фікстури та параметризація.
- **Allure** — `allure-pytest` записує результати, а Allure CLI формує й відкриває HTML-звіт.
- **Faker** — генерація синтетичних тестових даних через `DataGenerator`.
- **Docker** — відтворюване середовище запуску з Chromium та ChromiumDriver.

## Запуск тестів і формування звіту

Виконуй команди з кореня `project3`. Для локального запуску потрібні Python і Google Chrome, а для формування HTML-звіту — Allure CLI.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
```

Окремий сценарій можна запустити командою `python -m pytest tests/test_login.py::test_successful_login`. Конфігурація `pytest.ini` очищує `reports/allure-results` на початку кожного запуску й записує туди результати поточного запуску.

```bash
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

Для запуску в Docker і формування звіту з контейнерних результатів на хості виконай такі команди.

```bash
docker build -t techstore-tests .
docker run --rm -v "$PWD/reports/docker:/app/reports" techstore-tests
allure generate reports/docker/allure-results -o reports/docker/allure-report --clean
allure open reports/docker/allure-report
```

## Глобальні правила написання тестів

- Пиши кожен тест для одного сценарію з однією зрозумілою метою. Розділяй підготовку, дію та перевірку.
- Тримай сценарії незалежними від порядку запуску, стану інших тестів і даних попередніх запусків. Готуй потрібний стан у тесті або фікстурі й прибирай створені ресурси після запуску.
- Залишай перевірки очікуваного результату в тестах. У разі падіння з повідомлення або виводу `assert` має бути зрозуміло, що саме очікувалось і що отримано.
- Повторно використовуй наявні об’єкти сторінок, фікстури й `DataGenerator`. Параметризуй варіанти з однаковою послідовністю дій і перевірок.
- Використовуй синтетичні дані. Тримай справжні секрети поза кодом, логами та звітами.

## Які правила читати перед змінами

Для завдання, яке охоплює кілька рядків таблиці, прочитай усі зазначені файли.

| Завдання або шлях | Файли правил |
| --- | --- |
| Зміни в `pages/`, наявних UI-тестах у `tests/` або в нових сценаріях із Selenium | [ui-selenium-pom.md](.agents/rules/ui-selenium-pom.md) і [reporting-logging.md](.agents/rules/reporting-logging.md) |
| Нові API-тести у `tests/` (зокрема в `tests/api/`, якщо її буде додано), API-клієнти чи HTTP-помічники в `utils/` або в іншій директорії | [api-requests.md](.agents/rules/api-requests.md) і [reporting-logging.md](.agents/rules/reporting-logging.md) |
| Фікстури чи хуки в `conftest.py`, конфігурація Pytest у `pytest.ini`, Allure, логування або назви тестів у будь-якій директорії | [reporting-logging.md](.agents/rules/reporting-logging.md). Для браузерних фікстур додатково прочитай [ui-selenium-pom.md](.agents/rules/ui-selenium-pom.md), а для HTTP-фікстур — [api-requests.md](.agents/rules/api-requests.md). |
