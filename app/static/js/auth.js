document.addEventListener('DOMContentLoaded', function() {
    checkAuth();
});

function checkAuth() {
    const token = localStorage.getItem('authToken');
    if (!token) {
        // For demo, auto-login as first user
        loginDemo();
    }
}

async function loginDemo() {
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: 'admin',
                password: 'admin123'
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            localStorage.setItem('authToken', 'demo-token');
            window.location.href = '/dashboard';
        } else {
            // Create demo user and login
            await createDemoUser();
        }
    } catch (e) {
        console.log('Login check failed, creating demo user');
        createDemoUser();
    }
}

async function createDemoUser() {
    try {
        await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: 'admin',
                email: 'admin@example.com',
                password: 'admin123',
                full_name: 'System Administrator'
            })
        });
        loginDemo();
    } catch (e) {
        console.error('Failed to create demo user');
    }
}

document.getElementById('loginForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const messageEl = document.getElementById('message');
    
    try {
        const data = await api('/auth/login', {
            method: 'POST',
            body: { username, password }
        });
        
        localStorage.setItem('authToken', 'demo-token');
        window.location.href = '/dashboard';
    } catch (error) {
        messageEl.textContent = error.message;
        messageEl.className = 'message error';
    }
});

document.getElementById('registerForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const username = document.getElementById('reg-username').value;
    const email = document.getElementById('reg-email').value;
    const full_name = document.getElementById('reg-fullname').value;
    const password = document.getElementById('reg-password').value;
    const messageEl = document.getElementById('reg-message');
    
    try {
        const data = await api('/auth/register', {
            method: 'POST',
            body: { username, email, full_name, password }
        });
        
        messageEl.textContent = 'Registration successful! Please login.';
        messageEl.className = 'message success';
        showLogin();
    } catch (error) {
        messageEl.textContent = error.message;
        messageEl.className = 'message error';
    }
});

function showRegister() {
    document.querySelector('.login-box').style.display = 'none';
    document.querySelector('.register-box').style.display = 'block';
}

function showLogin() {
    document.querySelector('.login-box').style.display = 'block';
    document.querySelector('.register-box').style.display = 'none';
}
