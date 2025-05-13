let cropper = null;
let pendingRole = null;


function saveProfileData() {
    const roleSelect = document.getElementById('role');
    const currentRole = roleSelect.getAttribute('data-original-role');
    const selectedRole = roleSelect.value;
    console.log(currentRole);
    console.log(selectedRole);

    // Если роль еще не выбрана и выбрана впервые
    if (!currentRole && selectedRole) {
        pendingRole = selectedRole;
        console.log('pendipngRole = ' + pendingRole)
        showRoleConfirmationModal();
        return; // ждём подтверждения
    }

    console.log('pendingRole is null')

    submitProfileForm(); // роль уже есть или не меняется
}

function showRoleConfirmationModal() {
    console.log('Open modal');
    const modal = document.getElementById('roleConfirmModal');
    if (modal) {
        modal.classList.remove('hidden');
        console.log('Modal shown!');
    } else {
        console.log('Modal element not found!');
    }
}

function hideRoleConfirmationModal() {
    console.log('Close modal');
    const modal = document.getElementById('roleConfirmModal');
    if (modal) {
        modal.classList.add('hidden');
        console.log('Modal hidden!');
    } else {
        console.log('Modal element not found!');
    }
}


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
        method: 'POST', headers: {
            'X-CSRFToken': getCSRFToken()
        }, body: formData
    })
        .then(response => response.json())
        .then(response => {
            if (response.status === 'ok') {
                showNotification('Профиль обновлён!');
                if (confirmedRole) {
                    document.getElementById('role').disabled = true;
                    document.querySelector('.role-warning')?.remove();
                    document.getElementById('role').setAttribute('data-original-role', confirmedRole);
                }
            } else {
                showNotification('Ошибка при сохранении профиля');
            }
        })
        .catch(error => {
            console.error('Ошибка при запросе:', error);
            showNotification('Ошибка соединения с сервером');
        });
}

function getCSRFToken() {
    const name = 'csrftoken';
    return document.cookie
        .split('; ')
        .find(row => row.startsWith(name + '='))
        ?.split('=')[1];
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

function toggleDropdown() {
    const menu = document.getElementById("dropdownMenu");
    menu.style.display = menu.style.display === "block" ? "none" : "block";
}

function openCropModal(imageSrc) {
    const modal = document.getElementById('imageCropModal');
    const image = document.getElementById('imagePreview');

    image.src = imageSrc;
    modal.classList.remove('hidden');

    image.onload = () => {
        if (cropper) cropper.destroy();
        cropper = new Cropper(image, {
            aspectRatio: 1,
            viewMode: 1,
            dragMode: 'move',
            movable: true,
            zoomable: true,
            rotatable: false,
            scalable: false,
            cropBoxResizable: true,
            cropBoxMovable: false
        });
    };
}

function closeCropModal() {
    const modal = document.getElementById('imageCropModal');
    modal.classList.add('hidden');
    if (cropper) {
        cropper.destroy();
        cropper = null;
    }
}

document.getElementById('cropConfirmBtn').addEventListener('click', function (e) {
    e.preventDefault(); // ⛔ Не даём кнопке отправить форму по умолчанию

    if (cropper) {
        cropper.getCroppedCanvas({
            width: 300,
            height: 300
        }).toBlob(function (blob) {
            const originalFile = document.getElementById('profilePictureInput').files[0];
            const extension = originalFile.name.split('.').pop();
            const filename = `profile_${Date.now()}.${extension}`;

            const formData = new FormData();
            formData.append('profile_picture', blob, filename);

            fetch('/profile/update-image/', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': getCSRFToken()
                }
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status === 'ok') {
                        showNotification('Фото успешно обновлено!');
                        document.getElementById('profileImage').src = data.image_url;
                    } else {
                        showNotification('Ошибка при обновлении изображения');
                    }
                    closeCropModal();
                })
                .catch(() => {
                    showNotification('Ошибка соединения с сервером');
                    closeCropModal();
                });
        });
    }
});

document.getElementById('confirmRoleChoice').addEventListener('click', () => {
    hideRoleConfirmationModal();
    submitProfileForm(pendingRole);
    pendingRole = null;
});

document.getElementById('cancelRoleChoice').addEventListener('click', () => {
    hideRoleConfirmationModal();
    pendingRole = null;
});

document.getElementById('changeProfileImage').addEventListener('click', function () {
    // Находим input для выбора файла
    document.getElementById('profilePictureInput').click();
});

// Обработчик события выбора файла
document.getElementById('profilePictureInput').addEventListener('change', function () {
    // Проверяем, выбран ли файл
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function (e) {
            openCropModal(e.target.result);
        };
        reader.readAsDataURL(file);
    }
});
