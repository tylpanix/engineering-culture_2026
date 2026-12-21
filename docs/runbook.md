# Runbook

## Як запустити

```bash
docker run --name event-board -p 8000:8000 -e APP_ENV=production ghcr.io/tylpanix/engineering-culture_2026:v0.1.1
```

Очікуваний вивід: `Стартує Starter Service, оточення production`.

## Як перевірити, що сервіс живий

Локальна перевірка стану і версії:

```bash
curl http://127.0.0.1:8000/health
```
```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь: `{"status":"ok","version":"0.1.1"}`.

## Де логи

Локально запити записуються одним JSON-рядком у потік помилок застосунку; щоб зберегти їх у файл, перенаправте обидва потоки команди `make run`:

```bash
make run > service.log 2>&1
```

У контейнері логи читаються через `docker logs`:

```bash
docker logs --tail=100 -f event-board
```
```bash
docker logs --tail=100 -f event-board
```

Очікуваний вивід: останні записи журналу контейнера.

## Як відкотити реліз

[Повний порядок відкату](rollback.md).

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/tylpanix/engineering-culture_2026:v0.1.0
```
