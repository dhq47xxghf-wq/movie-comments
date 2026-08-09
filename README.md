<div align="center">

# MOVIE COMMENTS

### Веб-приложение для фильмов, отзывов и обсуждений

Каталог фильмов с возможностью добавлять новые картины, просматривать подробную информацию и публиковать комментарии.

</div>

---

## О проекте

**Movie Comments** — веб-приложение на Python и Flask для создания каталога фильмов и публикации пользовательских комментариев.

Приложение поддерживает работу с PostgreSQL, содержит HTML-интерфейс и отдельные API-маршруты для получения информации о фильмах.

---

## Возможности

- Просмотр каталога фильмов
- Добавление новых фильмов
- Страница с подробной информацией о фильме
- Публикация комментариев
- Хранение информации в базе данных
- Получение списка фильмов через API
- Получение данных отдельного фильма через API
- Подготовка к развёртыванию на облачном сервере

---

## API

| Метод | Адрес | Назначение |
|---|---|---|
| `GET` | `/api/films` | Получить список фильмов |
| `GET` | `/api/films/<film_id>` | Получить информацию о фильме |

---

## Технологии

<div align="center">

![Python](https://img.shields.io/badge/Python-171717?style=for-the-badge&logo=python&logoColor=3776AB)
![Flask](https://img.shields.io/badge/Flask-171717?style=for-the-badge&logo=flask&logoColor=FFFFFF)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-171717?style=for-the-badge&logo=postgresql&logoColor=4169E1)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-171717?style=for-the-badge&logo=sqlalchemy&logoColor=D71F00)
![Gunicorn](https://img.shields.io/badge/Gunicorn-171717?style=for-the-badge&logo=gunicorn&logoColor=499848)

</div>

---

## Структура проекта

```text
movie-comments/
├── app.py
├── requirements.txt
├── Procfile
├── nixpacks.toml
└── README.md
```

---

## Установка

Клонируйте репозиторий:

```bash
git clone https://github.com/dhq47xxghf-wq/movie-comments.git
```

Перейдите в папку:

```bash
cd movie-comments
```

Создайте виртуальное окружение:

```bash
python3 -m venv venv
```

Активируйте его на macOS:

```bash
source venv/bin/activate
```

Установите зависимости:

```bash
python3 -m pip install -r requirements.txt
```

---

## Настройка базы данных

Создайте файл `.env` и добавьте строку подключения к PostgreSQL:

```env
DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DATABASE
```

Не публикуйте настоящий пароль или файл `.env` в GitHub.

---

## Запуск

```bash
flask --app app run
```

После запуска откройте:

```text
http://127.0.0.1:5000
```

---

## Развёртывание

Проект содержит файлы `Procfile` и `nixpacks.toml`, необходимые для запуска на совместимой облачной платформе.

Команда запуска production-версии:

```bash
gunicorn app:app
```

---

## Автор

**Наталья Миракян**  
Дизайнер и Creative Developer

[Открыть профиль GitHub](https://github.com/dhq47xxghf-wq)

---

<div align="center">

Проект создан для изучения Flask, баз данных, REST API и облачного развёртывания.

</div>

