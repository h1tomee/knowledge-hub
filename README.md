# Knowledge Hub

![Tests](https://github.com/h1tomee/knowledge-hub/actions/workflows/tests.yml/badge.svg)

Backend-сервис для загрузки документов (позже с вопросами по ним через LLM).

## Что умеет
- Регистрация и вход, JWT-авторизация
- Загрузка, список, скачивание и удаление документов
- Каждый пользователь видит только свои документы

## Стек
Python, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL + pgvector, Alembic, Redis, Docker Compose, pytest, GitHub Actions

## Запуск
```bash
cp .env.example .env     # впиши свои значения
docker compose up --build
```
Документация API: http://localhost:8000/docs

## Тесты
```bash
pip install -r requirements-dev.txt
pytest -v
```
