# 🚀 Быстрый старт

## Шаг 1: Установка зависимостей

```bash
pip install -r requirements.txt
```

## Шаг 2: Создание базы данных

```bash
mysql -u root -p < database.sql
```

## Шаг 3: Настройка .env

Создайте файл `.env` с вашими настройками MySQL:

```env
SECRET_KEY=your-secret-key-change-this
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=dental
DEBUG=True
```

## Шаг 4: Запуск

```bash
python app.py
```

## Шаг 5: Открыть в браузере

Перейдите на: http://localhost:5000

## Первые шаги

1. Зарегистрируйтесь как новый пациент
2. Просмотрите доступные услуги
3. Запишитесь на любую услугу

Готово! 🎉

