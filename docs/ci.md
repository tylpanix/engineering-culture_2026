# Пайплайн

## Дефект 1. Job lint не отримував код репозиторію

Що було не так. Job `lint` запускав `setup-python` до checkout. Через `cache: pip` Python action шукав файл залежностей у порожньому workspace і зупиняв job.

Як побачив. У прогоні [CI для PR #18](https://github.com/tylpanix/engineering-culture_2026/actions/runs/50214699844) job `lint` завершився до запуску make-команди з повідомленням `No file ... matched to [**/requirements.txt or **/pyproject.toml]`.

Як полагодив. Додав у `lint` крок `actions/checkout@v7` перед `actions/setup-python@v7`.

## Дефект 2. Пайплайн не запускався на pull request

Що було не так. У `ci.yml` були налаштовані лише події `push` у `main`; події `pull_request` не було.

Як побачив. Після відкриття PR #18 у початковому прогоні з'явилися `course-check` і `mutants`, але не workflow `CI` з job `lint`, `test` і `build`.

Як полагодив. Додав подію `pull_request` для гілки `main`, залишивши запуск на push у `main`.

## Дефект 3. Невдалий test job маскувався

Що було не так. `continue-on-error: true` дозволяв job `test` завершитись успішно, навіть коли `make test` знаходив помилку.

Як побачив. Для перевірки тимчасово змінив очікуване значення тесту порожнього замовлення та запушив коміт `1c45e2d`. У [прогоні CI](https://github.com/tylpanix/engineering-culture_2026/actions/runs/50215461707) check `test` залишився успішним, а job `build`, який теж запускав тести, завершився помилкою.

Як полагодив. Відновив очікування окремим комітом `d3557aa` та прибрав `continue-on-error` з кроку `test`. Тепер помилка тестів завершує job з помилкою.