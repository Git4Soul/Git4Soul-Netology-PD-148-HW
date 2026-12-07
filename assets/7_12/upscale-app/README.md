# REST API для апскейлинга изображений с использованием Celery

Для запуска требуется Docker и Docker Compose.

### Запуск проекта

Сборка и запуск контейнеров:

```bash
docker compose up --build -d
```

### Запуск тестов в контейнере

```bash
docker compose exec web python -m pytest tests/ -v
```