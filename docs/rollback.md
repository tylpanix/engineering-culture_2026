# Відкат 0.1.1 на 0.1.0

## Що сталось

Я запустила опублікований образ `v0.1.1` без конфігурації середовища:

```bash
docker run --rm -p 8000:8000 ghcr.io/tylpanix/engineering-culture_2026:v0.1.1
```

Останні рядки фактичного логу:

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Рядок `RuntimeError` показав, що треба задати `APP_ENV`; від запуску контейнера до появи причини минуло близько 4 секунд.

## Що зробили

Я повернула попередній образ і перевірила його:

```bash
docker run --rm -p 8000:8000 ghcr.io/tylpanix/engineering-culture_2026:v0.1.0
curl http://127.0.0.1:8000/health
```

Відповідь `/health`:

```json
{"status":"ok","version":"0.1.0"}
```

Від першого запуску `v0.1.1` до зеленої відповіді `v0.1.0` минуло 3 секунди, тобто 0,05 хвилини. Час зафіксувала release-перевірка в [Actions](https://github.com/tylpanix/engineering-culture_2026/actions/runs/50708902921).

## Що далі

Після відновлення я запустила `v0.1.1` із потрібною конфігурацією:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/tylpanix/engineering-culture_2026:v0.1.1
curl http://127.0.0.1:8000/health
```

Відповідь була `{"status":"ok","version":"0.1.1"}`. Цю команду запуску я записала в README.

## Що зробили б інакше

Я б до випуску `v0.1.1` окремо перевірила запуск образу з порожнім `APP_ENV`. Я б також винесла вимогу задавати `APP_ENV` у помітний пункт release notes, щоб її було видно перед оновленням.
