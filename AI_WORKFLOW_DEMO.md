# Перевірка Git-хуків у Swag Labs

## Встановлення й запуск

Виконай із кореня `project3`. Локальні хуки використовують Python із `.venv`. Для запуску UI-тестів потрібні Chrome, сумісний ChromeDriver і доступ до Swag Labs.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export PRE_COMMIT_HOME="$PWD/.venv/pre-commit-cache"
.venv/bin/python -m pre_commit validate-config
.venv/bin/python -m pre_commit install
```

Після встановлення `git commit` запускає хуки для підготовлених до коміту змін. Для ручної перевірки можна явно передати шляхи.

```sh
.venv/bin/python -m pre_commit run block-secrets --files tests/test_login.py conftest.py
.venv/bin/python -m pre_commit run lint-and-check --files tests/test_login.py pages/login_page.py
.venv/bin/python -m pre_commit run run-affected-tests --files tests/test_login.py
.venv/bin/python -m pre_commit run run-affected-tests --files pages/login_page.py
.venv/bin/python -m pre_commit run run-affected-tests --files conftest.py
```

## Реалізація

- `.pre-commit-config.yaml` підключає три локальні хуки. Після виявлення секрету pre-commit зупиняє перевірки до Ruff і pytest, які можуть показувати фрагменти коду.
- `scripts/hooks/block_secrets.py` перевіряє Python-файли в `tests/` та `conftest.py`. Пошук охоплює типові формати секретів і рядкові літерали в контексті облікових даних. Винятки обмежено конкретними викликами входу з демонстраційними даними й наявним негативним значенням для тесту входу.
- `scripts/hooks/lint_and_check.py` запускає Ruff із фіксованим набором правил `E4,E7,E9,F` і перевіряє виклики `time.sleep()` у `pages/` та UI-тестах, зокрема імпорт зі зміненим іменем. API-тести в `tests/api/` проходять Ruff.
- `scripts/hooks/run_affected_tests.py` запускає змінені `test_*.py`. Зміни спільних модулів, об’єктів сторінок, `conftest.py` або `pytest.ini` запускають увесь набір. Для цього враховуються й підготовлені до коміту видалення спільних файлів. Параметр `-o addopts=` вимикає налаштовані для звичайного запуску параметри Allure, щоб хук не очищував наявні результати.

Залежності `pre-commit==4.7.0` і `ruff==0.17.6` додано до `requirements.txt`. У локальному репозиторії встановлено `.git/hooks/pre-commit`.

## Фактичні результати

| Перевірка | Код виходу | Спостереження |
| --- | --- | --- |
| `pre_commit validate-config` | 0 | Конфігурація пройшла перевірку. |
| `pre_commit install` | 0 | Створено виконуваний `.git/hooks/pre-commit`. |
| Прямий запуск встановленого хука з порожнім індексом | 0 | Сканер секретів і перевірка якості пропущені, pytest повідомив про відсутність змінених тестів. |
| `block-secrets` для `tests/test_login.py` і `conftest.py` | 0 | Наявні демонстраційні сценарії входу пройшли перевірку. |
| `block-secrets` для всіх наявних файлів `tests/*.py` та `conftest.py` | 0 | Усі передані файли пройшли перевірку. |
| `block-secrets` для тимчасового тесту з вигаданими ключем, токеном і паролем | 1 | Виявлено всі три рядки. Перевірено, що жодне вигадане значення не з’явилося у виводі. |
| Спільний запуск трьох хуків для тимчасового файлу з вигаданим паролем | 1 | Сканер заблокував запуск Ruff і pytest. Значення пароля відсутнє у виводі. |
| `lint-and-check` для коректного тимчасового Python-файлу | 0 | Ruff повідомив `All checks passed!`. |
| `lint-and-check` для Python-файлів у `tests/`, `pages/`, `utils/`, `scripts/hooks/` та кореневого `conftest.py` | 0 | Усі передані файли пройшли перевірку Ruff і перевірку UI-коду. |
| `lint-and-check` для невизначеного імені в тимчасовому тесті | 1 | Ruff виявив `F821`. |
| `lint-and-check` для тимчасових UI-тесту й класу сторінки з `time.sleep()` | 1 у кожному запуску | Виявлено обидва варіанти імпорту зі зміненим іменем у тесті та звичайний виклик у файлі сторінки. |
| `run-affected-tests` для тимчасового успішного тесту | 0 | Pytest зібрав один сценарій і повідомив `1 passed`. |
| `run-affected-tests` для тимчасового тесту з хибним твердженням | 1 | Pytest зібрав один сценарій і повідомив `1 failed`. |
| Повний запуск через `pages/login_page.py` в ізольованому середовищі | 1 | Pytest зібрав 10 сценаріїв. Усі 10 завершилися помилками підготовки через заборону прив’язки ChromeDriver до локального порту. |
| Повторний повний запуск через `pages/login_page.py` з ChromeDriver | 0 | `10 passed in 49.77s`. |
| Повний запуск через `conftest.py` з ChromeDriver | 0 | `10 passed in 26.48s`. |

Для негативних перевірок використовувались ті самі команди `pre_commit run <id> --files <шлях>`, але зі шляхами до тимчасових файлів у `tests/` та `pages/`. Тимчасові файли видалено. Наявні автотести й об’єкти сторінок не змінювалися. Коміти не створювалися.

## Субагенти Codex CLI

Запускай команди в терміналі з кореня `project3` у довіреному для Codex проєкті. Скрипт відкриває окрему інтерактивну сесію й просить делегувати завдання іменованому субагенту. Команда `/subagents` показує його роботу в CLI.

```sh
bash scripts/run-qa-agent.sh qa-reviewer 'Перевір tests/test_cart.py на залежності від спільного стану та слабкі перевірки.'
bash scripts/run-qa-agent.sh test-implementer 'Додай сценарій за наданими критеріями та запусти відповідний тест через pytest.'
```

| Субагент | Дозволи сесії | Результат |
| --- | --- | --- |
| `qa-reviewer` | `read-only`, `approval_policy = "never"`, застосунки й плагіни вимкнено | Знахідки з пріоритетом, посиланням на код, наслідком і рекомендацією. |
| `test-implementer` | `workspace-write`, `approval_policy = "never"`, мережа дозволена для ChromeDriver і Swag Labs | Зміни автотестів, команда pytest та її фактичний результат. |

У Codex CLI 0.175.0 дочірня сесія успадковує sandbox батьківської. Для рев’ю з гарантованою забороною запису запускай `qa-reviewer` через наведений скрипт. Самі рольові TOML-файли задають інструкції й можуть вимикати окремі можливості. Керовані політики Codex застосовуються до обох режимів. [Конфігурація субагентів Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema)

## GitHub Actions

Workflow `.github/workflows/qa-ci.yml` запускається на `push` і `pull_request`. Він збирає образ із наявного Dockerfile, запускає сканер секретів, Ruff із перевіркою UI-очікувань і pytest. Після виконання pytest, зокрема при падінні тестів, workflow завантажує наявні файли з `reports/allure-results/` як артефакт `allure-results`. [Артефакти GitHub Actions](https://docs.github.com/en/actions/tutorials/store-and-share-data)

Локально перевірено TOML, YAML і синтаксис Bash. У пробі з тимчасовим файлом `codex sandbox` режим `read-only` заблокував запис, а `workspace-write` дозволив його в межах проєкту. Сканер секретів і перевірка якості пройшли локально. Повний набір pytest на цьому етапі не запускався. Результатів GitHub Actions ще немає.

## Практична демонстрація `gen-test`

### Таблиця тест-кейсів за скілом `test-design`

Для авторизації класи еквівалентності — порожнє й непорожнє поле. Межа для перевірки обов’язковості — довжина `0`. `test-data` задає порожні поля як `""`, непорожній логін — як публічний `standard_user`, а непорожній пароль у сценарії без логіна — як синтетичне значення Faker. Реальний пароль для перевірки порожнього логіна не потрібен. Для каталогу дані беруться з поточної сторінки, а два напрями сортування перевіряються окремо.

| Правило | Умови | Очікувана дія |
| --- | --- | --- |
| R1 | Логін порожній, пароль непорожній | Відхилити вхід і вимагати логін. |
| R2 | Логін непорожній, пароль порожній | Відхилити вхід і вимагати пароль. |
| R3 | Обидва поля порожні | Відхилити вхід і показати вимогу до логіна першою. |

| ID | Вимога | Техніка та покриття | Передумови | Дані | Кроки | Очікуваний результат |
| --- | --- | --- | --- | --- | --- | --- |
| AUTH-01 | Логін обов’язковий | R1, порожній клас і межа `0` | Неавторизований користувач на формі входу | Логін `""`, синтетичний непорожній пароль | 1. Залишити логін порожнім. 2. Ввести пароль. 3. Натиснути Login. | Форма залишається відкритою. Показано `Username is required`. |
| AUTH-02 | Пароль обов’язковий | R2, порожній клас і межа `0` | Неавторизований користувач на формі входу | `standard_user`, пароль `""` | 1. Ввести логін. 2. Залишити пароль порожнім. 3. Натиснути Login. | Форма залишається відкритою. Показано `Password is required`. |
| AUTH-03 | Обидва поля обов’язкові | R3, комбінація двох порожніх полів | Неавторизований користувач на формі входу | Логін і пароль `""` | 1. Залишити обидва поля порожніми. 2. Натиснути Login. | Форма залишається відкритою. Показано `Username is required`. |
| SORT-01 | Сортування за назвою A–Z | Валідний напрям і перехід із протилежного порядку | Стандартний користувач авторизований, каталог містить щонайменше дві різні назви | Назви з каталогу, напрям A–Z | 1. Обрати Z–A. 2. Обрати A–Z. 3. Зчитати порядок назв. | Початковий набір товарів збережено, назви відображено в порядку A–Z. |
| SORT-02 | Сортування за назвою Z–A | Валідний напрям і перехід із протилежного порядку | Стандартний користувач авторизований, каталог містить щонайменше дві різні назви | Назви з каталогу, напрям Z–A | 1. Обрати A–Z. 2. Обрати Z–A. 3. Зчитати порядок назв. | Початковий набір товарів збережено, назви відображено в порядку Z–A. |

### Виклики та робота субагентів

У репозиторії не було команди `gen-test`. Додано `scripts/gen-test` із запуском іменованого субагента через Codex CLI. Параметр команди містить вимоги до автотестів. Нижче фактичні форми викликів, а текст після назви команди передавався одним аргументом із п’ятьма сценаріями для реалізації або трьома файлами для статичного рев’ю.

```sh
bash scripts/gen-test '<вимоги до п’яти сценаріїв>' </dev/null > .venv/gen-test-demo.jsonl 2> .venv/gen-test-demo.stderr
bash scripts/run-qa-agent.sh --exec qa-reviewer '<завдання статичного рев’ю>' </dev/null > .venv/qa-reviewer-demo.jsonl 2> .venv/qa-reviewer-demo.stderr
```

- `test-implementer` (`swag_labs_ui`) використав `test-design` і `test-data`, створив два параметризовані модулі й доповнив `InventoryPage`. Pytest зібрав 15 випадків. Перевірка SHA-256 підтвердила, що всі чотири наявні тестові модулі збережено. Перша спроба виклику `gen-test` зупинилася під час ініціалізації app-server. Повторний виклик CLI завершився з кодом `0`. Під час його внутрішнього браузерного запуску п’ять тестів зупинилися у фікстурі `driver` з `SessionNotCreatedException`. Скіл `failure-triage` допоміг локалізувати фазу збою. Окремий запуск із доступом до ChromeDriver дав `5 passed in 18.82s` до виправлень за рев’ю.
- `qa-reviewer` (`swag_labs_review`) виконав статичне рев’ю в сесії `read-only`. Команда завершилася з кодом `0`. Рев’ю виявило потрапляння демопароля в параметри Allure, ризик зчитування попереднього порядку назв та залежність передумови від сортування за ціною. У відповідь кроки входу переведено на контекстні `allure.step`, додано явне очікування повної послідовності назв, а початковий порядок задається протилежним сортуванням за назвою.

### Перевірка після рев’ю

Для Chrome використано локальний сумісний ChromeDriver через `SE_CHROMEDRIVER`. Цільовий запуск зберігає результати Allure окремо. Повний виклик pre-commit перевіряє всі зазначені файли й сам обирає повний набір Pytest через зміни в `pages/`.

```sh
export SE_CHROMEDRIVER="$HOME/.cache/selenium/chromedriver/mac-arm64/158.0.8127.107/chromedriver"
export PRE_COMMIT_HOME="$PWD/.venv/pre-commit-cache"
.venv/bin/python -m pytest -o addopts= -v --alluredir=reports/gen-test/allure-results --clean-alluredir tests/test_login_required_fields.py tests/test_sorting_names.py
.venv/bin/python -m pre_commit run --files pages/login_page.py pages/inventory_page.py tests/test_login_required_fields.py tests/test_sorting_names.py scripts/gen-test scripts/run-qa-agent.sh AI_WORKFLOW_DEMO.md
```

| Перевірка | Фактичний результат |
| --- | --- |
| Цільовий запуск нових випадків | `5 passed in 15.27s`. Пройшли `empty_username`, `empty_password`, `both_empty`, `name_ascending` і `name_descending`. |
| `block-secrets` | `Passed`. |
| `lint-and-check` | `Passed`. |
| `run-affected-tests` | `Passed`. Хук запустив увесь набір, `15 passed in 39.18s`. |
| JSON-файли Allure | П’ять результатів зі статусом `passed`. У результатах і контейнерах фікстур відсутні параметри `password` і значення публічного демопароля. |

## Фінальна демонстрація `review-qa` та `analyze-fail`

```sh
./scripts/review-qa 'Перевір tests/test_login_required_fields.py, tests/test_sorting_names.py та пов’язані методи pages/login_page.py і pages/inventory_page.py. Оціни параметризацію, очікування та дані Allure.' </dev/null > .venv/review-qa-final.jsonl 2> .venv/review-qa-final.stderr
./scripts/analyze-fail docs/evidence/chromedriver-setup.txt </dev/null > .venv/analyze-fail-final.jsonl 2> .venv/analyze-fail-final.stderr
```

Обидві команди завершилися з кодом `0`. `review-qa` делегувала роботу субагенту `qa_review` з роллю `qa-reviewer`. Він підтвердив п’ять параметризованих випадків із окремими pytest ID й українськими заголовками Allure. Статичне рев’ю дало такі результати.

| Пріоритет | Знахідка | Дія |
| --- | --- | --- |
| P2 | Тест відхиленого входу перевіряв повідомлення без окремої перевірки, що форма залишилася відкритою. | Додано перевірку URL і видимості кнопки входу через `LoginPage`. |
| P3 | Тайм-аут очікування сортування показував лише очікуваний порядок назв. | У діагностику додано останню зчитану послідовність. |
| P3 | Перед вибором напряму сортування очікували тільки видимість списку. | Додано очікування доступності елемента для взаємодії. |

`analyze-fail` застосувала `failure-triage` до [витягу зі збереженого логу pytest](docs/evidence/chromedriver-setup.txt). Перший зафіксований збій — `SessionNotCreatedException` у `conftest.py:22` під час `webdriver.Chrome(...)`. У попередньому запуску pytest зафіксував `5 errors in 16.93s`. Класифікація — **проблема середовища**, фаза — **`setup`**. Точна причина завершення Chrome потребує детального логу ChromeDriver і `stderr` Chrome з того самого запуску. Доступні Allure-файли з успішного повторного запуску належать до іншого виконання.

| Поле чернетки Jira | Результат |
| --- | --- |
| Summary | Chrome завершується під час створення Selenium-сесії в sandbox Codex. |
| Steps to Reproduce | У середовищі попереднього запуску `gen-test` виконати `tests/test_login_required_fields.py::test_login_with_required_fields_empty[empty_username]` і перевірити створення сесії у фікстурі `driver`. Точні версії Chrome і ChromeDriver у витягу відсутні. |
| Actual Result | Selenium повернув `SessionNotCreatedException` з повідомленням `Chrome instance exited` у фазі `setup`. |
| Expected Result | Створюється сесія Chrome, і фікстура передає браузер тесту. |
| Severity | Потребує оцінки. Збій заблокував п’ять сценаріїв у цьому запуску. |
| Priority | Потребує оцінки. Повторюваність збою та вплив на реліз не підтверджені. |

Субагент рев’ю та команда аналізу працювали в режимі `read-only`. Чернетку Jira збережено в цьому документі. За логом дефект продукту не встановлено.

Після виправлень запущено лише пов’язані тести.

```sh
SE_CHROMEDRIVER="$HOME/.cache/selenium/chromedriver/mac-arm64/158.0.8127.107/chromedriver" .venv/bin/python -m pytest -o addopts= -v --alluredir=reports/final-review/allure-results tests/test_login_required_fields.py tests/test_sorting_names.py
```

Результат — **`5 passed in 12.49s`**. Окремий `pytest -o addopts= --collect-only -q` зібрав усі 15 випадків. `block-secrets` і `lint-and-check` пройшли. Повний набір на фінальному етапі не запускався.

## Фінальний аудит вимог

| Пункт | Що перевірено |
| --- | --- |
| 2.1. Інструкції та правила | `AGENTS.md` і три файли правил для UI, API та звітності. |
| 2.2. Спеціалізовані скіли | `test-design`, `failure-triage`, `test-data` з валідним YAML frontmatter, сценаріями застосування та прикладами Swag Labs. |
| 2.3. Кастомні команди | `gen-test`, `review-qa`, `analyze-fail`. Для кожної зафіксовано фактичний виклик. |
| 2.4. Детерміновані хуки | Встановлено три pre-commit хуки. Позитивні й негативні перевірки наведено вище. |
| 2.5. Субагенти та CI | `qa-reviewer` і `test-implementer` працювали через Codex CLI з різними режимами sandbox. Workflow перевірено локально за синтаксисом. Запуску GitHub Actions ще не було. |
| 2.6. Практична демонстрація | Додано п’ять сценаріїв і таблицю тест-кейсів, задокументовано реалізацію, рев’ю, аналіз реального збою та фактичні результати pytest. |

Видалено порожні `CLAUDE.md`, `.claude/settings.json` і директорії `.claude/`. Перевірено ігнорування локального середовища, звітів, кешу Ruff та `.env`-файлів. Приклад `.env.example` дозволено додавати до Git. Gitleaks 8.30.1 із маскуванням результатів просканував усі 42 файли робочої копії, доступні Git, і повідомив `no leaks found`. Локальний хук `block-secrets` також пройшов. Перевірений набір включає публічні демонстраційні облікові дані Swag Labs.
