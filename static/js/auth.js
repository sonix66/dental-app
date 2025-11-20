// Переключение между вкладками входа и регистрации
function switchTab(tab) {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    const loginTab = document.querySelectorAll('.tab-btn')[0];
    const registerTab = document.querySelectorAll('.tab-btn')[1];

    if (tab === 'login') {
        loginForm.classList.add('active');
        registerForm.classList.remove('active');
        loginTab.classList.add('active');
        registerTab.classList.remove('active');
    } else {
        loginForm.classList.remove('active');
        registerForm.classList.add('active');
        loginTab.classList.remove('active');
        registerTab.classList.add('active');
    }

    // Очистка сообщений об ошибках
    document.getElementById('loginError').style.display = 'none';
    document.getElementById('registerError').style.display = 'none';
}

// Обработка входа
async function handleLogin(event) {
    event.preventDefault();

    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    const errorDiv = document.getElementById('loginError');

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {
            // Успешный вход
            window.location.href = '/';
        } else {
            // Ошибка входа
            errorDiv.textContent = data.error || 'Ошибка при входе';
            errorDiv.style.display = 'block';
        }
    } catch (error) {
        console.error('Ошибка при входе:', error);
        errorDiv.textContent = 'Ошибка подключения к серверу';
        errorDiv.style.display = 'block';
    }
}

// Обработка регистрации
async function handleRegister(event) {
    event.preventDefault();

    const fullName = document.getElementById('registerName').value;
    const email = document.getElementById('registerEmail').value;
    const phone = document.getElementById('registerPhone').value;
    const password = document.getElementById('registerPassword').value;
    const errorDiv = document.getElementById('registerError');

    // Валидация пароля
    if (password.length < 6) {
        errorDiv.textContent = 'Пароль должен содержать минимум 6 символов';
        errorDiv.style.display = 'block';
        return;
    }

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({
                email,
                password,
                full_name: fullName,
                phone
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Успешная регистрация
            window.location.href = '/';
        } else {
            // Ошибка регистрации
            errorDiv.textContent = data.error || 'Ошибка при регистрации';
            errorDiv.style.display = 'block';
        }
    } catch (error) {
        console.error('Ошибка при регистрации:', error);
        errorDiv.textContent = 'Ошибка подключения к серверу';
        errorDiv.style.display = 'block';
    }
}

