from flask import Flask, render_template_string, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Модель данных — Книга
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer)
    genre = db.Column(db.String(50))

    def __repr__(self):
        return f'<Book {self.title}>'

# Создание таблиц БД
with app.app_context():
    db.create_all()
    logger.info("Таблицы базы данных созданы или уже существуют")

# Базовый шаблон
BASE_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}Библиотека книг{% endblock %}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
        header { background: #4CAF50; color: white; padding: 1rem; text-align: center; }
        nav a { color: white; margin: 0 15px; text-decoration: none; }
        main { max-width: 1200px; margin: 20px auto; background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f2f2f2; }
        .btn { display: inline-block; padding: 8px 16px; margin: 5px; background: #4CAF50; color: white; text-decoration: none; border-radius: 4px; }
        .btn-danger { background: #f44336; }
        form div { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], input[type="number"] { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
        button { padding: 10px 20px; background: #4CAF50; color: white; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #45a049; }
    </style>
</head>
<body>
    <header>
        <h1>Библиотека книг</h1>
        <nav>
            <a href="{{ url_for('books') }}">Все книги</a>
            <a href="{{ url_for('add_book') }}">Добавить книгу</a>
        </nav>
    </header>
    <main>
        {% block content %}{% endblock %}
    </main>
</body>
</html>
'''

# Дочерние шаблоны — встраиваем BASE_TEMPLATE напрямую
BOOKS_TEMPLATE = BASE_TEMPLATE + '''
{% block content %}
<h2>Список книг</h2>
<table>
    <thead>
        <tr>
            <th>Название</th>
            <th>Автор</th>
            <th>Год</th>
            <th>Жанр</th>
            <th>Действия</th>
        </tr>
    </thead>
    <tbody>
        {% for book in books %}
        <tr>
            <td>{{ book.title }}</td>
            <td>{{ book.author }}</td>
            <td>{{ book.year }}</td>
            <td>{{ book.genre }}</td>
            <td>
                <a href="{{ url_for('edit_book', id=book.id) }}" class="btn">Редактировать</a>
                <a href="{{ url_for('delete_book', id=book.id) }}"
                   onclick="return confirm('Удалить книгу?')" class="btn btn-danger">Удалить</a>
            </td>
        </tr>
        {% endfor %}
    </tbody>
</table>
{% endblock %}
'''

ADD_BOOK_TEMPLATE = BASE_TEMPLATE + '''
{% block content %}
<h2>Добавить новую книгу</h2>
<form method="POST">
    <div>
        <label>Название:</label>
        <input type="text" name="title" required>
    </div>
    <div>
        <label>Автор:</label>
        <input type="text" name="author" required>
    </div>
    <div>
        <label>Год издания:</label>
        <input type="number" name="year">
    </div>
    <div>
        <label>Жанр:</label>
        <input type="text" name="genre">
    </div>
    <button type="submit">Добавить книгу</button>
</form>
<a href="{{ url_for('books') }}" class="btn">Назад к списку</a>
{% endblock %}
'''

EDIT_BOOK_TEMPLATE = BASE_TEMPLATE + '''
{% block content %}
<h2>Редактировать книгу</h2>
<form method="POST">
    <div>
        <label>Название:</label>
        <input type="text" name="title" value="{{ book.title }}" required>
    </div>
    <div>
        <label>Автор:</label>
        <input type="text" name="author" value="{{ book.author }}" required>
    </div>
    <div>
        <label>Год издания:</label>
        <input type="number" name="year" value="{{ book.year }}">
    </div>
    <div>
        <label>Жанр:</label>
        <input type="text" name="genre" value="{{ book.genre }}">
    </div>
    <button type="submit">Сохранить изменения</button>
</form>
<a href="{{ url_for('books') }}" class="btn">Назад к списку</a>
{% endblock %}
'''

# Маршруты приложения
@app.route('/')
def index():
    return redirect(url_for('books'))

@app.route('/books')
def books():
    books_list = Book.query.all()
    return render_template_string(BOOKS_TEMPLATE, books=books_list)

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        book = Book(
            title=request.form['title'],
            author=request.form['author'],
            year=request.form)

if __name__ == '__main__':
    print("🚀 Запуск приложения Flask...")
    print("🌐 Откройте в браузере: http://127.0.0.1:5001")
    try:
        app.run(host='127.0.0.1', port=5001, debug=True)
    except KeyboardInterrupt:
        print("\n🛑 Сервер остановлен (Ctrl+C)")
    except Exception as e:
        print(f"❌ Ошибка при запуске сервера: {e}")