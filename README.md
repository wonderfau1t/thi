# Счётчик посещений

Для запуска нужны Python 3.12 и uv. Для интеграционных тестов нужен Docker.

```sh
uv sync --locked
uv run flake8 app tests
uv run pytest tests/unit
uv run pytest tests/integration --no-cov -n 2
uv run uvicorn app.main:app
```

Без настроек доступен GET /health. Для GET /visits перед запуском задайте
DATABASE_URL (postgresql://user:password@host:5432/database) и REDIS_URL
(redis://host:6379/0). Пользователю PostgreSQL нужно право создать таблицу visits.
При первом запросе создаётся запись, следующие 10 секунд ответ берётся из Redis.
Для запуска образа передайте обе переменные через docker run -e DATABASE_URL -e REDIS_URL.
В контейнере используйте имена сервисов в сети Docker либо host.docker.internal для Docker Desktop.

В namespace staging нужен Secret visits-config с ключами DATABASE_URL и REDIS_URL.
Укажите адреса доступных из кластера PostgreSQL и Redis. Значения в Git не хранятся.
После push в main CI публикует образ, копирует его в thi-staging, сверяет digest
и обновляет тег в k8s-manifests/staging/deployment.yaml. Применение манифеста
в кластере в этот процесс не входит.
