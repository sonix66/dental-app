// Проверка авторизации при загрузке страницы
document.addEventListener('DOMContentLoaded', async () => {
    await checkAuth();
    await loadServices();
});

// Проверка статуса авторизации
async function checkAuth() {
    try {
        const response = await fetch('/api/me', {
            credentials: 'include'
        });

        if (response.ok) {
            const data = await response.json();
            showUserMenu(data.user);
            await loadAppointments();
        } else {
            hideUserMenu();
        }
    } catch (error) {
        console.error('Ошибка при проверке авторизации:', error);
        hideUserMenu();
    }
}

// Показать меню пользователя
function showUserMenu(user) {
    document.getElementById('userMenu').style.display = 'inline';
    document.getElementById('loginMenu').style.display = 'none';
    document.getElementById('userName').textContent = user.full_name;
    document.getElementById('appointmentsSection').style.display = 'block';
}

// Скрыть меню пользователя
function hideUserMenu() {
    document.getElementById('userMenu').style.display = 'none';
    document.getElementById('loginMenu').style.display = 'inline';
    document.getElementById('appointmentsSection').style.display = 'none';
}

// Загрузка услуг
async function loadServices() {
    try {
        const response = await fetch('/api/services');
        const data = await response.json();
        
        const container = document.getElementById('servicesContainer');
        container.innerHTML = '';

        data.services.forEach(service => {
            const card = createServiceCard(service);
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Ошибка при загрузке услуг:', error);
        document.getElementById('servicesContainer').innerHTML = 
            '<p style="color: red;">Ошибка при загрузке услуг. Попробуйте обновить страницу.</p>';
    }
}

// Создание карточки услуги
function createServiceCard(service) {
    const card = document.createElement('div');
    card.className = 'service-card';
    
    card.innerHTML = `
        <h3>${service.name}</h3>
        <p class="description">${service.description || ''}</p>
        <div class="price">${formatPrice(service.price)} ₽</div>
        <div class="duration">⏱️ Длительность: ${service.duration_minutes} мин</div>
        <button class="btn-appointment" onclick="openAppointmentModal(${service.id}, '${service.name}', ${service.price})">
            Записаться
        </button>
    `;
    
    return card;
}

// Форматирование цены
function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU').format(price);
}

// Открытие модального окна для записи
function openAppointmentModal(serviceId, serviceName, servicePrice) {
    // Проверка авторизации
    if (document.getElementById('userMenu').style.display === 'none') {
        alert('Пожалуйста, войдите в систему для записи на услугу');
        window.location.href = '/login';
        return;
    }

    document.getElementById('serviceIdInput').value = serviceId;
    document.getElementById('serviceNameInput').value = serviceName;
    document.getElementById('servicePriceInput').value = formatPrice(servicePrice) + ' ₽';
    
    // Установка минимальной даты (сегодня)
    const now = new Date();
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    document.getElementById('appointmentDate').min = now.toISOString().slice(0, 16);
    
    document.getElementById('appointmentModal').style.display = 'block';
}

// Закрытие модального окна
function closeModal() {
    document.getElementById('appointmentModal').style.display = 'none';
    document.getElementById('appointmentForm').reset();
}

// Обработка формы записи
document.getElementById('appointmentForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const serviceId = document.getElementById('serviceIdInput').value;
    const appointmentDate = document.getElementById('appointmentDate').value;
    const notes = document.getElementById('notes').value;

    // Преобразование даты в ISO формат
    const date = new Date(appointmentDate);
    const isoDate = date.toISOString();

    try {
        const response = await fetch('/api/appointments', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({
                service_id: parseInt(serviceId),
                appointment_date: isoDate,
                notes: notes
            })
        });

        const data = await response.json();

        if (response.ok) {
            alert('Запись успешно создана!');
            closeModal();
            await loadAppointments();
        } else {
            alert('Ошибка: ' + (data.error || 'Не удалось создать запись'));
        }
    } catch (error) {
        console.error('Ошибка при создании записи:', error);
        alert('Ошибка при создании записи. Попробуйте позже.');
    }
});

// Загрузка записей пользователя
async function loadAppointments() {
    try {
        const response = await fetch('/api/appointments', {
            credentials: 'include'
        });

        if (response.ok) {
            const data = await response.json();
            displayAppointments(data.appointments);
        }
    } catch (error) {
        console.error('Ошибка при загрузке записей:', error);
    }
}

// Отображение записей
function displayAppointments(appointments) {
    const container = document.getElementById('appointmentsContainer');
    
    if (appointments.length === 0) {
        container.innerHTML = '<p>У вас пока нет записей.</p>';
        return;
    }

    container.innerHTML = '';

    appointments.forEach(appointment => {
        const item = document.createElement('div');
        item.className = 'appointment-item';
        
        const date = new Date(appointment.appointment_date);
        const formattedDate = date.toLocaleString('ru-RU', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });

        item.innerHTML = `
            <h4>${appointment.service_name}</h4>
            <div class="info">📅 Дата и время: ${formattedDate}</div>
            <div class="info">💰 Цена: ${formatPrice(appointment.price)} ₽</div>
            <div class="info">📋 Статус: ${getStatusText(appointment.status)}</div>
            ${appointment.notes ? `<div class="info">📝 Примечания: ${appointment.notes}</div>` : ''}
        `;
        
        container.appendChild(item);
    });
}

// Получение текста статуса
function getStatusText(status) {
    const statuses = {
        'pending': 'Ожидает подтверждения',
        'confirmed': 'Подтверждена',
        'completed': 'Завершена',
        'cancelled': 'Отменена'
    };
    return statuses[status] || status;
}

// Выход из системы
async function logout() {
    try {
        const response = await fetch('/api/logout', {
            method: 'POST',
            credentials: 'include'
        });

        if (response.ok) {
            window.location.reload();
        }
    } catch (error) {
        console.error('Ошибка при выходе:', error);
    }
}

// Закрытие модального окна при клике вне его
window.onclick = function(event) {
    const modal = document.getElementById('appointmentModal');
    if (event.target == modal) {
        closeModal();
    }
}

