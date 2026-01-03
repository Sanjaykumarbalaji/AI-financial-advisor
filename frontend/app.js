const API_URL = "/api"; // Prefix for API routes

function updateVal(id) {
    const el = document.getElementById(id);
    const valEl = document.getElementById(`${id}-val`);
    if (valEl) valEl.innerText = el.value;
}

let authToken = localStorage.getItem('auth_token');

// Global Elements
const authOverlay = document.getElementById('auth-overlay');
const mainContent = document.getElementById('main-content');
const loginDiv = document.getElementById('login-form-div');
const signupDiv = document.getElementById('signup-form-div');
const authTitle = document.getElementById('auth-title');
const userDisplay = document.getElementById('user-display');
const chatWidget = document.getElementById('chat-widget');
const chatHistory = document.getElementById('chat-history');
const chatInput = document.getElementById('chat-input');
const financeForm = document.getElementById('finance-form');
const loader = document.getElementById('loader');
const formContainer = document.getElementById('form-container');
const resultsContainer = document.getElementById('results-container');

// Check Initial State
if (authToken) {
    showMain();
}

// Auth Functions
function toggleAuth(showLogin) {
    if (showLogin) {
        loginDiv.classList.remove('hidden');
        signupDiv.classList.add('hidden');
        authTitle.innerText = "Welcome Back";
    } else {
        loginDiv.classList.add('hidden');
        signupDiv.classList.remove('hidden');
        authTitle.innerText = "Create Account";
    }
}

async function handleSignup() {
    const user = document.getElementById('signup-username').value;
    const pass = document.getElementById('signup-password').value;
    if (!user || !pass) return alert("Fill all fields");

    try {
        const res = await fetch(`${API_URL}/signup`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: user, password: pass })
        });
        if (res.ok) {
            alert("Signup successful! Please login.");
            toggleAuth(true);
        } else {
            const err = await res.json();
            alert(err.detail);
        }
    } catch (e) { alert("Server error"); }
}

async function handleLogin() {
    const user = document.getElementById('login-username').value;
    const pass = document.getElementById('login-password').value;
    if (!user || !pass) return alert("Fill all fields");

    const formData = new FormData();
    formData.append('username', user);
    formData.append('password', pass);

    try {
        const res = await fetch(`${API_URL}/login`, {
            method: 'POST',
            body: formData
        });
        if (res.ok) {
            const data = await res.json();
            authToken = data.access_token;
            localStorage.setItem('auth_token', authToken);
            localStorage.setItem('username', user);
            showMain();
        } else {
            alert("Invalid credentials");
        }
    } catch (e) { alert("Login failed"); }
}

function showMain() {
    authOverlay.classList.add('hidden');
    mainContent.classList.remove('hidden');
    document.getElementById('chat-toggle').classList.remove('hidden');
    userDisplay.innerText = `Connected: ${localStorage.getItem('username')}`;
    fetchHistory();
}

async function fetchHistory() {
    try {
        const res = await fetch(`${API_URL}/history`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });
        if (res.ok) {
            const data = await res.json();
            chatHistory.innerHTML = '<div class="chat-msg ai">Hello! How can I help you with your financial plan?</div>';
            data.history.forEach(msg => {
                appendMessage(msg.role, msg.content);
            });
        }
    } catch (e) { console.error("History fetch failed", e); }
}

function handleLogout() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('username');
    location.reload();
}

// Chat Functions
function toggleChat() {
    chatWidget.classList.toggle('hidden');
}

async function sendChat() {
    const message = chatInput.value.trim();
    if (!message) return;

    appendMessage('user', message);
    chatInput.value = '';

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ message: message }),
        });

        if (response.ok) {
            const data = await response.json();
            appendMessage('ai', data.response);
        } else {
            appendMessage('ai', "Error connecting to advisor.");
        }
    } catch (e) {
        appendMessage('ai', "Network error.");
    }
}

function appendMessage(sender, text) {
    const div = document.createElement('div');
    div.classList.add('chat-msg', sender);
    div.innerText = text;
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendChat();
});

// Advisory Form Functions
financeForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = new FormData(financeForm);
    const data = {
        age: parseInt(formData.get('age')),
        monthly_income: parseFloat(formData.get('monthly_income')),
        monthly_expenses: parseFloat(formData.get('monthly_expenses')),
        financial_goals: formData.get('financial_goals'),
        risk_appetite: formData.get('risk_appetite'),
        investment_horizon: formData.get('investment_horizon')
    };

    formContainer.classList.add('hidden');
    loader.classList.remove('hidden');

    try {
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(data),
        });

        if (!response.ok) {
            if (response.status === 401) return handleLogout();
            const errorData = await response.json();
            throw new Error(errorData.detail || "Server error");
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        alert(`Error: ${error.message}`);
        resetForm();
    } finally {
        loader.classList.add('hidden');
    }
});

function displayResults(data) {
    document.getElementById('res-snapshot').innerText = data.snapshot;

    const renderList = (id, items) => {
        const el = document.getElementById(id);
        el.innerHTML = '';
        items.forEach(item => {
            const li = document.createElement('li');
            li.innerText = item;
            el.appendChild(li);
        });
    };

    renderList('res-insights', data.insights);
    renderList('res-recommendations', data.recommendations);
    renderList('res-risks', data.risks);
    document.getElementById('res-disclaimer').innerText = data.disclaimer;

    resultsContainer.classList.remove('hidden');
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
}

function resetForm() {
    resultsContainer.classList.add('hidden');
    loader.classList.add('hidden');
    formContainer.classList.remove('hidden');
    financeForm.reset();
}
