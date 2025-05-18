const input = document.getElementById('category-input');
const hiddenInput = document.getElementById('categories-hidden');
const tagContainer = document.getElementById('category-tags');
const suggestionsBox = document.createElement('div');

suggestionsBox.className = 'suggestions-box';
input.insertAdjacentElement('afterend', suggestionsBox);

let tags = [];
let courseCropper = null;
let croppedImageBlob = null;

// Обновляем скрытое поле с категориями
function updateHiddenInput() {
    hiddenInput.value = tags.join(',');
}

// Создаём HTML-элемент для тега
function createTagElement(tag) {
    const div = document.createElement('div');
    div.className = 'tag';
    div.textContent = tag;

    const removeBtn = document.createElement('span');
    removeBtn.className = 'remove-tag';
    removeBtn.textContent = '×';
    removeBtn.onclick = () => {
        tags = tags.filter(t => t !== tag);
        div.remove();
        updateHiddenInput();
    };

    div.appendChild(removeBtn);
    return div;
}

// Добавляем категорию
function addCategory() {
    const tag = input.value.trim();

    if (!tag || tags.includes(tag)) {
        input.value = '';
        return;
    }

    // Проверка категории на сервере
    fetch(`/main/courses/check-category/?q=${encodeURIComponent(tag)}`)
        .then(response => response.json())
        .then(data => {
            if (data.exists) {
                // Добавляем категорию в список
                tags.push(tag);
                tagContainer.appendChild(createTagElement(tag));
                updateHiddenInput();
            } else {
                // Категория не найдена
                showNotification(`Категория "${tag}" не существует.`);
            }
            input.value = '';
            suggestionsBox.innerHTML = '';
        })
        .catch(error => {
            console.error('Ошибка при проверке категории:', error);
            showNotification('Ошибка при проверке категории.');
        });
}

// Переключение помощи по категориям
function toggleCategoryHelp() {
    const helpText = document.getElementById('category-help-text');
    helpText.classList.toggle('hidden');
}

// Показать уведомление
function showNotification(message) {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.classList.remove('hidden');

    setTimeout(() => {
        notification.classList.add('show');
    }, 10);

    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.classList.add('hidden');
        }, 600);
    }, 1500);
}

// Открытие модального окна для обрезки изображения
function openCourseCropModal(imageSrc) {
    const modal = document.getElementById('courseImageCropModal');
    const image = document.getElementById('courseImageCropPreview');

    image.src = imageSrc;
    modal.classList.remove('hidden');

    image.onload = () => {
        if (courseCropper) courseCropper.destroy();
        courseCropper = new Cropper(image, {
            aspectRatio: 16 / 9,
            viewMode: 1,
            dragMode: 'move',
            movable: true,
            zoomable: true,
            cropBoxResizable: true,
            cropBoxMovable: false
        });
    };
}

// Закрытие модального окна для обрезки
function closeCourseCropModal() {
    const modal = document.getElementById('courseImageCropModal');
    modal.classList.add('hidden');
    if (courseCropper) {
        courseCropper.destroy();
        courseCropper = null;
    }
}

function getCSRFToken() {
    const name = 'csrftoken';
    return document.cookie
        .split('; ')
        .find(row => row.startsWith(name + '='))
        ?.split('=')[1];
}

// Слушатель для ввода категорий
input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        addCategory();
    }
});

// Слушатель для ввода текста и автодополнения
input.addEventListener('input', function () {
    const query = input.value.trim();
    if (query.length === 0) {
        suggestionsBox.innerHTML = '';
        return;
    }

    fetch(`/main/courses/add/category-autocomplete/?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            suggestionsBox.innerHTML = '';
            data.forEach(item => {
                const suggestion = document.createElement('div');
                suggestion.className = 'suggestion';
                suggestion.textContent = item;
                suggestion.onclick = () => {
                    input.value = item;
                    addCategory();
                    suggestionsBox.innerHTML = '';
                };
                suggestionsBox.appendChild(suggestion);
            });
        });
});

// Закрытие списка автодополнения при клике вне поля
document.addEventListener('click', (e) => {
    if (!suggestionsBox.contains(e.target) && e.target !== input) {
        suggestionsBox.innerHTML = '';
    }
});

// Открытие формы загрузки изображения
document.getElementById('changeCourseImage').addEventListener('click', () => {
    document.getElementById('courseImageInput').click();
});

// Обработчик для загрузки изображения
document.getElementById('courseImageInput').addEventListener('change', function () {
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function (e) {
            openCourseCropModal(e.target.result);
        };
        reader.readAsDataURL(file);
    }
});

// Подтверждение обрезки изображения
document.getElementById('confirmCourseCrop').addEventListener('click', function () {
    if (courseCropper) {
        courseCropper.getCroppedCanvas({
            width: 960,
            height: 540
        }).toBlob(function (blob) {
            croppedImageBlob = blob;

            const imagePreview = document.getElementById('courseImagePreview');
            const tempUrl = URL.createObjectURL(blob);
            imagePreview.src = tempUrl
            setTimeout(() => URL.revokeObjectURL(tempUrl), 3000);

            closeCourseCropModal();
            showNotification("Изображение готово к отправке");
        });
    }
});

document.getElementById('createCourseForm').addEventListener('submit', function (event) {
    if (!croppedImageBlob) {
        event.preventDefault();  // ⛔ Остановить отправку формы
        showNotification("Пожалуйста, загрузите изображение курса.");
        return;
    }


    event.preventDefault();
    const form = this;
    const formData = new FormData(form);

    if (croppedImageBlob) {
        const filename = `course_${Date.now()}.jpg`;
        formData.append('course_image', croppedImageBlob, filename);
    }

    fetch('/main/courses/add/create-course/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCSRFToken()
        },
        body: formData
    })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'ok') {
                showNotification("Курс создан!");
                window.location.href = `/main/courses/`;  // или куда нужно
            } else {
                showNotification(data.message || "Ошибка при создании курса.");
            }
        })
        .catch(() => showNotification("Ошибка соединения с сервером."));
});
