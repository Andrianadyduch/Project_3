# AI-Native QA Repository — Swag Labs

Автоматизований проєкт для UI-тестування демонстраційного магазину [Swag Labs](https://www.saucedemo.com/). Набір охоплює 15 сценаріїв авторизації, кошика, сортування за ціною й назвою та оформлення замовлення. Стек — Python, Selenium WebDriver, pytest, Allure, Faker і Docker. Перевірки якості виконують Ruff і pre-commit, а завдання проєктування, реалізації та рев’ю можна делегувати Codex CLI.

## Архітектура

| Шлях | Призначення |
| --- | --- |
| `tests/` | Сценарії pytest, параметризація, assertions і кроки Allure. |
| `pages/` | Page Object Model. Локатори й дії згруповано за сторінками, спільні явні очікування зібрано в `BasePage`. |
| `utils/`, `conftest.py`, `pytest.ini` | Синтетичні дані, браузерні фікстури, скріншоти при збоях і налаштування звіту. |
| `AGENTS.md`, `.agents/rules/` | Інструкції для Codex і вибір правил за типом завдання або директорією. |
| `.agents/skills/` | Робочі процедури проєктування, підготовки даних і розбору падінь. |
| `.codex/agents/`, `scripts/` | Ролі субагентів і команди Codex, які застосовують локальні правила та скіли. |
| `.pre-commit-config.yaml`, `scripts/hooks/`, `.github/workflows/` | Детерміновані перевірки перед комітом і workflow GitHub Actions. |
| `AI_WORKFLOW_DEMO.md`, `docs/evidence/` | Таблиця тест-кейсів, фактичні запуски та витяг із логу для повторного аналізу. |

## Правила та скіли Codex

Спільні вимоги визначено в [AGENTS.md](AGENTS.md). [Правила Selenium](.agents/rules/ui-selenium-pom.md) описують Page Object Model, локатори, явні очікування та заборону `time.sleep()`. [Правила API](.agents/rules/api-requests.md) задають використання `requests`, перевірки контракту й ізоляцію даних для майбутніх API-тестів. [Правила звітності](.agents/rules/reporting-logging.md) визначають фікстури pytest, логування та кроки Allure.

| Скіл | Завдання та результат |
| --- | --- |
| [test-design](.agents/skills/test-design/SKILL.md) | Перетворює вимоги на таблицю тест-кейсів за класами еквівалентності, граничними значеннями й таблицями рішень. |
| [test-data](.agents/skills/test-data/SKILL.md) | Готує синтетичні позитивні, негативні й граничні дані та параметри pytest. |
| [failure-triage](.agents/skills/failure-triage/SKILL.md) | Класифікує збій за логами pytest і доступними результатами Allure та готує чернетку Jira. |

## Команди та субагенти

Для команд нижче потрібен авторизований Codex CLI, Bash і дозвіл Codex використовувати конфігурацію цього репозиторію. Команди перевірено з Codex CLI 0.175.0. Виконуй їх із кореня проєкту. Не передавай у запити справжні секрети або логи, які їх містять.

```bash
./scripts/gen-test 'Спроєктуй і реалізуй UI-тести за наданими критеріями приймання.'
./scripts/review-qa 'Перевір tests/test_login_required_fields.py та пов’язані методи LoginPage.'
./scripts/analyze-fail docs/evidence/chromedriver-setup.txt
```

- `gen-test` застосовує `test-design` і `test-data` та делегує реалізацію ролі [test-implementer](.codex/agents/test-implementer.toml). Сесія має sandbox `workspace-write` і мережу для запуску Selenium проти Swag Labs.
- `review-qa` делегує статичне рев’ю ролі [qa-reviewer](.codex/agents/qa-reviewer.toml). Сесія має sandbox `read-only`, тому субагент може аналізувати файли й пропонувати зміни без редагування.
- `analyze-fail` застосовує `failure-triage` до вказаного логу в режимі `read-only` і повертає аналіз та чернетку Jira для подальшого перегляду.

Команди повертають події Codex у форматі JSONL. Для інтерактивної роботи з роллю використай `bash scripts/run-qa-agent.sh qa-reviewer 'завдання'` або `bash scripts/run-qa-agent.sh test-implementer 'завдання'`, а активні гілки переглядай через `/subagents`. Скрипт відкриває сесію з відповідним sandbox, який успадковує субагент.

## Локальний запуск і хуки

Потрібні Python, Google Chrome і доступ до Swag Labs. У Docker використовується Python 3.12 та Chromium із драйвером.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pre_commit install
.venv/bin/python -m pytest
```

Окремі параметризовані сценарії можна запускати так.

```bash
.venv/bin/python -m pytest tests/test_login_required_fields.py tests/test_sorting_names.py
.venv/bin/python -m pytest 'tests/test_sorting_names.py::test_sort_products_by_name[name_ascending]'
```

Локальний `git commit` запускає три хуки з [.pre-commit-config.yaml](.pre-commit-config.yaml). Ручний виклик через `--files` перевіряє явно вказані файли.

| Хук | Дія |
| --- | --- |
| `block-secrets` | Шукає типові захардкоджені секрети в тестових Python-файлах і `conftest.py`, блокує коміт без показу значень. Виняток обмежено наявними демонстраційними викликами входу. |
| `lint-and-check` | Запускає Ruff і блокує `time.sleep()` у UI-тестах та об’єктах сторінок. |
| `run-affected-tests` | Запускає змінені тестові модулі. Зміни сторінок, спільних допоміжних файлів, фікстур або `pytest.ini` запускають увесь набір. |

```bash
.venv/bin/python -m pre_commit run --files tests/test_login_required_fields.py
```

## Docker, Allure та GitHub Actions

```bash
docker build --tag swag-labs-qa .
mkdir -p reports/docker
docker run --rm --volume "$PWD/reports/docker:/app/reports" swag-labs-qa
```

Локальний pytest записує сирі результати в `reports/allure-results/`. Запуск у Docker за наведеною командою записує їх у `reports/docker/allure-results/`. Для HTML-звіту встанови Allure CLI, виконай команди нижче й підстав потрібний шлях до сирих результатів. Звичайний запуск pytest очищує свій каталог результатів перед запуском.

```bash
allure generate reports/allure-results --output reports/allure-report --clean
allure open reports/allure-report
```

[QA CI](.github/workflows/qa-ci.yml) налаштовано на `push` і `pull_request`. Workflow збирає образ з наявного Dockerfile, перевіряє секрети й якість коду, запускає pytest та завантажує доступні сирі результати Allure як артефакт `allure-results`, зокрема при падінні pytest. Репозиторій ще не опубліковано, результатів GitHub Actions немає.

Фактичні локальні запуски, результати рев’ю та приклад аналізу помилки ChromeDriver наведено в [AI_WORKFLOW_DEMO.md](AI_WORKFLOW_DEMO.md).
