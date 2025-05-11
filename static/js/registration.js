console.log("registration.js загружен");

function sendData() {
    clearErrors();

    let username = document.getElementById('id_username').value;
    let email = document.getElementById("id_email").value;
    let password1 = document.getElementById("id_password1").value;
    let password2 = document.getElementById("id_password2").value;

    // if (!username || !email || !password1 || !password2) {
    //     alert("Пожалуйста, заполните все поля");
    //     return;
    // }
    //
    // if (password1 !== password2) {
    //     alert("Пароли не совпадают");
    //     return;
    // }
    // let role = document.getElementById("role").value;
    // let first_name = document.getElementById("first_name").value;
    // let last_name = document.getElementById("last_name").value;
    // let date_of_birth = document.getElementById("date_of_birth").value;
    // let profile_picture = document.getElementById("profile_picture").files[0];

    let formData = new FormData();
    formData.append('username', username);
    formData.append('password1', password1);
    formData.append('password2', password2);
    formData.append('email', email);
    // formData.append('role', role);
    // formData.append('first_name', first_name);
    // formData.append('last_name', last_name);
    // formData.append('date_of_birth', date_of_birth);
    // formData.append('profile_picture', profile_picture);

    fetch('/register/user', {
        method: "POST",
        headers: {
            'X-CSRFToken': getCSRFToken()
        },
        body: formData
    }).then(response => response.json())
        .then(response => {
            if (response.status === 'ok') {
                console.log('data was send successfully');
                window.location.replace("/main/")
            } else {
                // response.message может быть как строкой, так и словарём с полями
                if (typeof response.message === 'string') {
                    // Общая ошибка, например: ошибка сервера
                    alert(response.message);
                } else {
                    // message — объект вида {username: "...", email: "...", ...}
                    displayErrors(response.message);
                }
            }
        });
}

function getCSRFToken() {
    const name = 'csrftoken';
    return document.cookie
        .split('; ')
        .find(row => row.startsWith(name + '='))
        ?.split('=')[1];
}

function openLoginModal() {
    document.getElementById('loginModal').style.display = 'flex';
}

function closeLoginModal() {
    document.getElementById('loginModal').style.display = 'none';
}

function clearErrors() {
    document.querySelectorAll(".error-message").forEach(el => el.textContent = '');
}

function displayErrors(errors) {
    for (const [field, message] of Object.entries(errors)) {
        const errorDiv = document.getElementById(`error-${field}`);
        if (errorDiv) {
            errorDiv.textContent = message;
        }
    }
}


window.onclick = function (event) {
    const modal = document.getElementById('loginModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
}

document.getElementById('loginForm').addEventListener('submit', function (e) {
    e.preventDefault();

    const username = document.getElementById('login_username').value;
    const password = document.getElementById('login_password').value;
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    fetch('/ajax-login/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': csrfToken
        },
        body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
    })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                window.location.replace("/main/");  // или перенаправить на другую страницу
            } else {
                document.getElementById('loginError').textContent = data.message;
            }
        })
        .catch(error => console.error('Ошибка:', error));
});

document.getElementById("registerForm").addEventListener("submit", function (e) {
    e.preventDefault(); // ← ВАЖНО: отключает стандартную отправку формы
    sendData();         // ← вызывает твою функцию отправки через fetch
});