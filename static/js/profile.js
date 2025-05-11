let pendingRole = null;

function saveProfileData() {
    const roleSelect = document.getElementById('role');
    const currentRole = roleSelect.getAttribute('data-original-role');
    const selectedRole = roleSelect.value;

    // Если роль еще не выбрана и выбрана впервые
    if (!currentRole && selectedRole) {
        pendingRole = selectedRole;
        showRoleConfirmationModal();
        return; // ждём подтверждения
    }

    submitProfileForm(); // роль уже есть или не меняется
}

function showRoleConfirmationModal() {
    document.getElementById('roleConfirmModal').classList.remove('hidden');
}

function hideRoleConfirmationModal() {
    document.getElementById('roleConfirmModal').classList.add('hidden');
}

document.getElementById('confirmRoleChoice').addEventListener('click', () => {
    hideRoleConfirmationModal();
    submitProfileForm(pendingRole);
    pendingRole = null;
});

document.getElementById('cancelRoleChoice').addEventListener('click', () => {
    hideRoleConfirmationModal();
    pendingRole = null;
});

// Основная отправка
function submitProfileForm(confirmedRole = null) {
    const firstName = document.getElementById('first_name').value;
    const lastName = document.getElementById('last_name').value;
    const middleName = document.getElementById('middle_name').value;
    const dateOfBirth = document.getElementById('date_of_birth').value;
    const role = confirmedRole || document.getElementById('role').value;

    let formData = new FormData();
    formData.append('first_name', firstName);
    formData.append('last_name', lastName);
    formData.append('middle_name', middleName);
    formData.append('date_of_birth', dateOfBirth);
    if (!document.getElementById('role').disabled) {
        formData.append('role', role);
    }

    fetch('/profile/update/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCSRFToken()
        },
        body: formData
    })
    .then(response => response.json())
    .then(response => {
        if (response.status === 'ok') {
            showNotification('Профиль обновлён!');
            if (confirmedRole) {
                document.getElementById('role').disabled = true;
                document.querySelector('.role-warning')?.remove();
            }
        } else {
            showNotification('Ошибка при сохранении профиля');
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

function saveProfile() {
    let first_name = document.getElementById('first_name').value;
    let last_name = document.getElementById('last_name').value;
    let date_of_birth = document.getElementById('date_of_birth').value;

    let formData = new FormData();
    formData.append('first_name', first_name);
    formData.append('last_name', last_name);
    formData.append('date_of_birth', date_of_birth);

    fetch('/profile/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCSRFToken()
        },
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'ok') {
            showNotification('Профиль обновлён!');
        } else {
            showNotification('Произошла ошибка!');
        }
    });
}

function showNotification(message) {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.classList.remove('hidden');

    // Триггер появления с анимацией
    setTimeout(() => {
        notification.classList.add('show');
    }, 10); // Короткая задержка нужна, чтобы анимация сработала

    // Скрытие через 5 секунд
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.classList.add('hidden');
        }, 600); // Подождать завершения анимации
    }, 1500);
}