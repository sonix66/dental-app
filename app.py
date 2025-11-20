from flask import Flask, request, jsonify, session, render_template
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
from config import Config
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']
CORS(app, supports_credentials=True)

# Подключение к базе данных
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            port=app.config['MYSQL_PORT'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DATABASE'],
            charset='utf8mb4',
            collation='utf8mb4_unicode_ci'
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Ошибка подключения к базе данных: {err}")
        return None

# Главная страница
@app.route('/')
def index():
    return render_template('index.html')

# Страница авторизации
@app.route('/login')
def login_page():
    return render_template('login.html')

# API: Регистрация
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    full_name = data.get('full_name')
    phone = data.get('phone', '')

    if not email or not password or not full_name:
        return jsonify({'error': 'Все обязательные поля должны быть заполнены'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Проверка существования пользователя
        cursor.execute("SELECT id FROM patients WHERE email = %s", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({'error': 'Пользователь с таким email уже существует'}), 400

        # Создание нового пользователя
        # Используем pbkdf2:sha256 для совместимости с Python 3.9
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        cursor.execute(
            "INSERT INTO patients (email, password_hash, full_name, phone) VALUES (%s, %s, %s, %s)",
            (email, password_hash, full_name, phone)
        )
        conn.commit()
        
        # Получение ID созданного пользователя
        user_id = cursor.lastrowid
        cursor.close()
        conn.close()

        session['user_id'] = user_id
        session['email'] = email
        session['full_name'] = full_name

        return jsonify({
            'message': 'Регистрация успешна',
            'user': {
                'id': user_id,
                'email': email,
                'full_name': full_name
            }
        }), 201

    except mysql.connector.Error as err:
        cursor.close()
        conn.close()
        return jsonify({'error': f'Ошибка базы данных: {str(err)}'}), 500

# API: Авторизация
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email и пароль обязательны'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Неверный email или пароль'}), 401

        session['user_id'] = user['id']
        session['email'] = user['email']
        session['full_name'] = user['full_name']

        return jsonify({
            'message': 'Авторизация успешна',
            'user': {
                'id': user['id'],
                'email': user['email'],
                'full_name': user['full_name']
            }
        }), 200

    except mysql.connector.Error as err:
        cursor.close()
        conn.close()
        return jsonify({'error': f'Ошибка базы данных: {str(err)}'}), 500

# API: Выход
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Выход выполнен успешно'}), 200

# API: Проверка авторизации
@app.route('/api/me', methods=['GET'])
def get_current_user():
    if 'user_id' not in session:
        return jsonify({'error': 'Не авторизован'}), 401

    return jsonify({
        'user': {
            'id': session['user_id'],
            'email': session['email'],
            'full_name': session['full_name']
        }
    }), 200

# API: Получение услуг
@app.route('/api/services', methods=['GET'])
def get_services():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM services ORDER BY price ASC")
        services = cursor.fetchall()
        cursor.close()
        conn.close()

        # Преобразование Decimal в float для JSON
        for service in services:
            service['price'] = float(service['price'])

        return jsonify({'services': services}), 200

    except mysql.connector.Error as err:
        cursor.close()
        conn.close()
        return jsonify({'error': f'Ошибка базы данных: {str(err)}'}), 500

# API: Создание записи
@app.route('/api/appointments', methods=['POST'])
def create_appointment():
    if 'user_id' not in session:
        return jsonify({'error': 'Необходима авторизация'}), 401

    data = request.get_json()
    service_id = data.get('service_id')
    appointment_date = data.get('appointment_date')
    notes = data.get('notes', '')

    if not service_id or not appointment_date:
        return jsonify({'error': 'Необходимо указать услугу и дату записи'}), 400

    try:
        # Парсим дату, если есть 'Z', заменяем на '+00:00'
        if appointment_date.endswith('Z'):
            appointment_datetime = datetime.fromisoformat(appointment_date.replace('Z', '+00:00'))
        else:
            # Если timezone не указан, считаем локальным временем
            appointment_datetime = datetime.fromisoformat(appointment_date)
            if appointment_datetime.tzinfo is None:
                # Если naive datetime, конвертируем в aware используя локальное время
                appointment_datetime = appointment_datetime.replace(tzinfo=timezone.utc)
    except ValueError:
        return jsonify({'error': 'Неверный формат даты'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Проверка существования услуги
        cursor.execute("SELECT * FROM services WHERE id = %s", (service_id,))
        service = cursor.fetchone()
        if not service:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Услуга не найдена'}), 404

        # Проверка, что дата не в прошлом
        # Используем UTC для сравнения
        now_utc = datetime.now(timezone.utc)
        # Если appointment_datetime naive, конвертируем в UTC
        if appointment_datetime.tzinfo is None:
            appointment_datetime = appointment_datetime.replace(tzinfo=timezone.utc)
        else:
            # Конвертируем в UTC для сравнения
            appointment_datetime = appointment_datetime.astimezone(timezone.utc)
            
        if appointment_datetime < now_utc:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Нельзя записаться на прошедшую дату'}), 400

        # Создание записи
        # MySQL DATETIME хранит без timezone, конвертируем в naive datetime
        appointment_datetime_naive = appointment_datetime.astimezone(timezone.utc).replace(tzinfo=None)
        cursor.execute(
            "INSERT INTO appointments (patient_id, service_id, appointment_date, notes) VALUES (%s, %s, %s, %s)",
            (session['user_id'], service_id, appointment_datetime_naive, notes)
        )
        conn.commit()
        
        appointment_id = cursor.lastrowid
        cursor.execute(
            "SELECT a.*, s.name as service_name, s.price FROM appointments a JOIN services s ON a.service_id = s.id WHERE a.id = %s",
            (appointment_id,)
        )
        appointment = cursor.fetchone()
        cursor.close()
        conn.close()

        appointment['price'] = float(appointment['price'])
        appointment['appointment_date'] = appointment['appointment_date'].isoformat()

        return jsonify({
            'message': 'Запись создана успешно',
            'appointment': appointment
        }), 201

    except mysql.connector.Error as err:
        cursor.close()
        conn.close()
        return jsonify({'error': f'Ошибка базы данных: {str(err)}'}), 500

# API: Получение записей пользователя
@app.route('/api/appointments', methods=['GET'])
def get_user_appointments():
    if 'user_id' not in session:
        return jsonify({'error': 'Необходима авторизация'}), 401

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Ошибка подключения к базе данных'}), 500

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT a.*, s.name as service_name, s.price, s.description 
               FROM appointments a 
               JOIN services s ON a.service_id = s.id 
               WHERE a.patient_id = %s 
               ORDER BY a.appointment_date DESC""",
            (session['user_id'],)
        )
        appointments = cursor.fetchall()
        cursor.close()
        conn.close()

        for appointment in appointments:
            appointment['price'] = float(appointment['price'])
            appointment['appointment_date'] = appointment['appointment_date'].isoformat() if appointment['appointment_date'] else None
            appointment['created_at'] = appointment['created_at'].isoformat() if appointment['created_at'] else None

        return jsonify({'appointments': appointments}), 200

    except mysql.connector.Error as err:
        cursor.close()
        conn.close()
        return jsonify({'error': f'Ошибка базы данных: {str(err)}'}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=port)

