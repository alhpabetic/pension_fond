from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, make_response
import sqlite3
import hashlib
from functools import wraps
from utils import generate_jwt_token, verify_jwt_token

app = Flask(__name__)
app.secret_key = 'pfu-secret-key-2023'

def db_search(code, is_admin=False):
    
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        
        if is_admin:
            # SQL инъекция для админа
            query = f"SELECT name FROM pension_services WHERE code = '{code}'"
            cur.execute(query)
        else:
            # Безопасный запрос для пользователей
            query = "SELECT name FROM pension_services WHERE code = ?"
            cur.execute(query, (code,))
            
        found = cur.fetchone()
    
    return None if found is None else found[0]

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.cookies.get('jwt_token')
        if not token or not verify_jwt_token(token):
            flash('Будь ласка, увійдіть в систему')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.cookies.get('jwt_token')
        if not token:
            flash('Будь ласка, увійдіть в систему')
            return redirect(url_for('login'))
        
        payload = verify_jwt_token(token)
        if not payload:
            flash('Невірний токен')
            return redirect(url_for('login'))
            
        if payload.get('role') != 'admin':
            flash('Доступ заборонено. Потрібні права адміністратора!')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Заповніть всі поля')
            return render_template('login.html')
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("SELECT username, role FROM users WHERE username = ? AND password = ?", 
                       (username, password_hash))
            user = cur.fetchone()
        
        if user:
            username, role = user
            
            token = generate_jwt_token(username, role)
            response = make_response(redirect(url_for('dashboard')))
            response.set_cookie('jwt_token', token)
            flash(f'Вітаємо, {username}!')
            return response
        else:
            flash('Невірний логін або пароль')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        
        if not all([username, password, full_name]):
            flash('Заповніть всі поля')
            return render_template('register.html')
        
        try:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            with sqlite3.connect('database.db') as conn:
                cur = conn.cursor()
                cur.execute("INSERT INTO users (username, password, full_name) VALUES (?, ?, ?)",
                           (username, password_hash, full_name))
                conn.commit()
            
            flash('Реєстрація успішна! Увійдіть в систему.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Користувач вже існує')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    token = request.cookies.get('jwt_token')
    payload = verify_jwt_token(token)
    
    if not payload:
        return redirect(url_for('login'))
    
    username = payload['username']
    role = payload.get('role', 'user')
    is_admin = (role == 'admin')

    
    return render_template('dashboard.html', 
                         username=username, 
                         role=role, 
                         is_admin=is_admin)

@app.route('/search_service', methods=['POST'])
@login_required
def search_service():
    token = request.cookies.get('jwt_token')
    payload = verify_jwt_token(token)
    
    if not payload:
        return jsonify({'error': 'Неавторизовано'}), 401
    
    username = payload['username']
    role = payload.get('role', 'user')
    is_admin = (role == 'admin')

    
    data = request.get_json()
    if not data or 'code' not in data or not data['code']:
        return jsonify({'error': 'Введіть код послуги'}), 400

    code = data['code']
    
    name = db_search(code, is_admin)
    
    if name is None:
        return jsonify({'error': 'Послуга не знайдена'}), 404
    
    return jsonify({'name': name})

@app.route('/admin')
@admin_required
def admin_panel():
    token = request.cookies.get('jwt_token')
    payload = verify_jwt_token(token)
    
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.execute("SELECT flag FROM flag LIMIT 1")
        flag = cur.fetchone()[0]
    
    return render_template('admin.html', flag=flag)

@app.route('/logout')
def logout():
    response = make_response(redirect(url_for('login')))
    response.set_cookie('jwt_token', '', expires=0)
    flash('Ви вийшли з системи')
    return response

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=21007)