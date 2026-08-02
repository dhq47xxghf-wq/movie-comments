"""
Веб-приложение "Комментарии к фильмам"
=========================================
Стек: Flask + Flask-SQLAlchemy + PostgreSQL (Railway)

Учебная цель: показать связь "один ко многим" в реляционной БД.
Один фильм (Film) -> много комментариев (Comment).
Связь реализована через внешний ключ Comment.film_id -> Film.id
"""

import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env (нужно для локального запуска).
# На Railway переменные окружения задаются в настройках проекта, .env там не используется.
load_dotenv()

app = Flask(__name__)

# SECRET_KEY нужен Flask для работы flash-сообщений (уведомлений об ошибках/успехе)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')

# ---------------------------------------------------------
# Настройка подключения к базе данных
# ---------------------------------------------------------
# Railway при подключении плагина PostgreSQL автоматически создаёт
# переменную окружения DATABASE_URL. Мы просто читаем её из окружения.
# Если переменной нет (например, при первом локальном запуске без Postgres),
# используем локальный файл SQLite — так проект можно потрогать руками
# без установки PostgreSQL.
database_url = os.environ.get('DATABASE_URL', 'sqlite:///films.db')

# Важный нюанс: некоторые провайдеры (в т.ч. иногда Railway/Heroku) отдают
# строку подключения в старом формате "postgres://", а библиотека SQLAlchemy
# версии 1.4+ требует формат "postgresql://". Подстрахуемся:
if database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)

# Явно указываем SQLAlchemy использовать драйвер psycopg (версия 3),
# а не psycopg2 по умолчанию. psycopg (v3) поставляется с уже встроенной
# библиотекой libpq внутри самого пакета и не зависит от системных
# библиотек — это устраняет ошибку "libpq.so.5: cannot open shared object file",
# которая иногда возникает на некоторых окружениях сборки (например, Railway).
if database_url.startswith('postgresql://'):
    database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # отключаем лишний трекинг, экономим ресурсы

db = SQLAlchemy(app)


# ===========================================================
#                        МОДЕЛИ БД
# ===========================================================
# Связь "один ко многим" (one-to-many) устроена так:
#   - В таблице films НЕТ ссылки на comments напрямую.
#   - В таблице comments ЕСТЬ столбец film_id — внешний ключ (FOREIGN KEY),
#     который ссылается на films.id.
#   - Один film_id в films может встречаться много раз в comments.film_id.
#   - relationship() в SQLAlchemy — это "удобная обёртка" на уровне Python,
#     которая позволяет писать film.comments и получать список объектов,
#     хотя физически в БД это два отдельных запроса/JOIN.
# ===========================================================

class Film(db.Model):
    """
    Таблица films — фильмы.
    "Одна" сторона связи один-ко-многим.
    """
    __tablename__ = 'films'

    id = db.Column(db.Integer, primary_key=True)               # уникальный ID фильма
    title = db.Column(db.String(200), nullable=False)          # название
    year = db.Column(db.Integer, nullable=False)                # год выпуска
    rating = db.Column(db.Float, nullable=False)                 # рейтинг от 1 до 10
    poster_url = db.Column(db.String(500), nullable=True)       # ссылка на постер
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # когда фильм добавили

    # comments — это не реальный столбец в таблице films,
    # а "виртуальное" поле, которое SQLAlchemy заполняет сам,
    # находя все Comment с comment.film_id == film.id.
    #
    # backref='film' — добавляет обратную ссылку: у любого объекта Comment
    # можно написать comment.film и получить связанный фильм.
    #
    # cascade='all, delete-orphan' — если удалить фильм, все его комментарии
    # удалятся автоматически (чтобы в БД не оставалось "осиротевших" записей).
    #
    # order_by — комментарии сразу приходят отсортированными: новые сверху.
    comments = db.relationship(
        'Comment',
        backref='film',
        lazy=True,
        cascade='all, delete-orphan',
        order_by='Comment.created_at.desc()'
    )

    def __repr__(self):
        return f'<Film {self.title} ({self.year})>'


class Comment(db.Model):
    """
    Таблица comments — комментарии пользователей.
    "Многая" сторона связи один-ко-многим.
    """
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)

    # Вот он, ВНЕШНИЙ КЛЮЧ (foreign key) — именно эта строка создаёт
    # связь "один ко многим" между films и comments.
    # У множества строк comments может быть одно и то же значение film_id.
    film_id = db.Column(db.Integer, db.ForeignKey('films.id'), nullable=False)

    author_name = db.Column(db.String(100), nullable=False)   # имя автора комментария
    text = db.Column(db.Text, nullable=False)                  # текст комментария
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # дата/время создания
    # ^ default=datetime.utcnow означает: если при создании объекта Comment
    # это поле не указано явно, оно проставится автоматически на сервере.

    def __repr__(self):
        return f'<Comment {self.id} by {self.author_name}>'


# ===========================================================
#                        МАРШРУТЫ (ROUTES)
# ===========================================================

@app.route('/')
@app.route('/films')
def films_list():
    """
    GET /films — страница со списком всех фильмов.
    Рядом с каждым фильмом показываем количество комментариев:
    достаточно взять len(film.comments) — SQLAlchemy сам подгрузит
    связанные комментарии благодаря relationship, описанному выше.
    """
    films = Film.query.order_by(Film.created_at.desc()).all()
    return render_template('index.html', films=films)


@app.route('/films', methods=['POST'])
def add_film():
    """
    POST /films — добавить новый фильм (данные приходят из HTML-формы).
    """
    title = request.form.get('title', '').strip()
    year = request.form.get('year', '').strip()
    rating = request.form.get('rating', '').strip()
    poster_url = request.form.get('poster_url', '').strip()

    # --- простая серверная валидация ---
    if not title or not year or not rating:
        flash('Заполните название, год и рейтинг фильма', 'error')
        return redirect(url_for('films_list'))

    try:
        year_int = int(year)
        rating_float = float(rating)
    except ValueError:
        flash('Год должен быть целым числом, рейтинг — числом (например, 8.5)', 'error')
        return redirect(url_for('films_list'))

    if not (1 <= rating_float <= 10):
        flash('Рейтинг должен быть в диапазоне от 1 до 10', 'error')
        return redirect(url_for('films_list'))

    new_film = Film(
        title=title,
        year=year_int,
        rating=rating_float,
        poster_url=poster_url or None
    )
    db.session.add(new_film)   # добавляем объект в сессию
    db.session.commit()        # сохраняем изменения в БД (INSERT INTO films ...)

    flash(f'Фильм «{title}» успешно добавлен!', 'success')
    return redirect(url_for('films_list'))


@app.route('/films/<int:film_id>')
def film_detail(film_id):
    """
    GET /films/<id> — страница конкретного фильма и всех его комментариев.
    film.comments уже отсортированы по дате (новые сверху) — это задано
    в relationship модели Film через order_by.
    """
    # get_or_404: если фильма с таким id нет — вернём страницу 404
    film = Film.query.get_or_404(film_id)
    return render_template('film.html', film=film)


@app.route('/films/<int:film_id>/comments', methods=['POST'])
def add_comment(film_id):
    """
    POST /films/<id>/comments — добавить комментарий к конкретному фильму.
    Именно тут, при создании объекта Comment, мы явно указываем
    film_id=film.id — это и есть "привязка" комментария к фильму,
    то есть практическая реализация связи один-ко-многим.
    """
    film = Film.query.get_or_404(film_id)

    author_name = request.form.get('author_name', '').strip()
    text = request.form.get('text', '').strip()

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if not author_name or not text:
        if is_ajax:
            return jsonify({'success': False, 'error': 'Заполните имя и текст комментария'}), 400
        flash('Заполните имя и текст комментария', 'error')
        return redirect(url_for('film_detail', film_id=film_id))

    new_comment = Comment(
        film_id=film.id,        # <-- связь один-ко-многим: этот комментарий принадлежит фильму film
        author_name=author_name,
        text=text
        # created_at не указываем явно — заполнится автоматически (default=datetime.utcnow)
    )
    db.session.add(new_comment)
    db.session.commit()

    # Если форма отправлена через JavaScript (fetch) — отвечаем JSON-ом,
    # чтобы обновить страницу без перезагрузки.
    if is_ajax:
        return jsonify({
            'success': True,
            'comment': {
                'author_name': new_comment.author_name,
                'text': new_comment.text,
                'created_at': new_comment.created_at.strftime('%d.%m.%Y %H:%M')
            }
        })

    return redirect(url_for('film_detail', film_id=film_id))


# ===========================================================
#      JSON API (по желанию, удобно для проверки и интеграций)
# ===========================================================

@app.route('/api/films')
def api_films_list():
    """GET /api/films — список фильмов в формате JSON, с количеством комментариев."""
    films = Film.query.order_by(Film.created_at.desc()).all()
    return jsonify([{
        'id': f.id,
        'title': f.title,
        'year': f.year,
        'rating': f.rating,
        'poster_url': f.poster_url,
        'comments_count': len(f.comments)
    } for f in films])


@app.route('/api/films/<int:film_id>')
def api_film_detail(film_id):
    """GET /api/films/<id> — фильм и список его комментариев в формате JSON."""
    film = Film.query.get_or_404(film_id)
    return jsonify({
        'id': film.id,
        'title': film.title,
        'year': film.year,
        'rating': film.rating,
        'poster_url': film.poster_url,
        'comments': [{
            'id': c.id,
            'author_name': c.author_name,
            'text': c.text,
            'created_at': c.created_at.strftime('%d.%m.%Y %H:%M')
        } for c in film.comments]
    })


# ===========================================================
#              СОЗДАНИЕ ТАБЛИЦ ПРИ ЗАПУСКЕ
# ===========================================================
# db.create_all() создаёт таблицы films и comments в БД, если их ещё нет.
# Для учебного/небольшого проекта этого достаточно. В более крупных проектах
# для изменения схемы БД со временем используют миграции (Flask-Migrate/Alembic).
with app.app_context():
    db.create_all()


if __name__ == '__main__':
    # Локальный запуск: python app.py
    # На Railway приложение запускает gunicorn (см. Procfile), а не этот блок.
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
