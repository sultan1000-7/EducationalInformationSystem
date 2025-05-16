const input = document.getElementById('category-input');
const hiddenInput = document.getElementById('categories-hidden');
const tagContainer = document.getElementById('category-tags');

let tags = [];

function updateHiddenInput() {
    hiddenInput.value = tags.join(',');
}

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

function addCategory() {
    const tag = input.value.trim();
    if (tag && !tags.includes(tag)) {
        tags.push(tag);
        tagContainer.appendChild(createTagElement(tag));
        updateHiddenInput();
    }
    input.value = '';
}

input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ',') {
        e.preventDefault();
        addCategory();
    }
});

function toggleCategoryHelp() {
    const helpText = document.getElementById('category-help-text');
    helpText.classList.toggle('hidden');
}