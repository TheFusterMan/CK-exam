from flask import Flask, request, make_response, redirect, render_template_string
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    username = request.cookies.get('username')
    if not username:
        return redirect('/login')
    return f'<h1>Привет, {username}</h1><br><a href="/logout">Выйти</a>'

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')")
            conn.commit()
            conn.close()
            return 'Регистрация успешна! <a href="/login">Войти</a>'
        except sqlite3.IntegrityError:
            return 'Пользователь с таким именем уже существует.'
    return '''
        <form method="post">
            <h2>Регистрация</h2>
            Логин: <input name="username"><br>
            Пароль: <input type="password" name="password"><br>
            <button type="submit">Зарегистрироваться</button>
        </form>
    '''

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
            response = make_response(redirect('/'))
            response.set_cookie('username', user[1]) # user[1] - это имя пользователя
            return response
        else:
            return 'Неверный логин или пароль. <a href="/login">Попробовать снова</a>'
    return '''
        <form method="post">
            <h2>Авторизация</h2>
            Логин: <input name="username"><br>
            Пароль: <input type="password" name="password"><br>
            <button type="submit">Войти</button>
        </form>
    '''
    
@app.route('/logout')
def logout():
    response = make_response(redirect('/login'))
    response.delete_cookie('username')
    return response

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)