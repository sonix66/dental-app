CREATE DATABASE IF NOT EXISTS dental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE dental;

-- Таблица пациентов
CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица услуг
CREATE TABLE IF NOT EXISTS services (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    duration_minutes INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица записей
CREATE TABLE IF NOT EXISTS appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    service_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE,
    INDEX idx_appointment_date (appointment_date),
    INDEX idx_patient_id (patient_id)
);

-- Вставка тестовых услуг
INSERT INTO services (name, description, price, duration_minutes) VALUES
('Консультация', 'Первичная консультация стоматолога', 1500.00, 30),
('Профессиональная чистка зубов', 'Удаление зубного налета и камня', 3000.00, 60),
('Лечение кариеса', 'Пломбирование кариозной полости', 4000.00, 45),
('Отбеливание зубов', 'Профессиональное отбеливание', 15000.00, 90),
('Имплантация', 'Установка зубного импланта', 35000.00, 120),
('Удаление зуба', 'Удаление зуба любой сложности', 2500.00, 30),
('Рентгенография', 'Рентгеновский снимок зуба', 500.00, 15),
('Ортодонтическая консультация', 'Консультация по исправлению прикуса', 2000.00, 45);

