(() => {
  const form = document.getElementById('quiz-form');
  if (!form) return;
  const links = [...document.querySelectorAll('[data-answer]')];
  function update() {
    let answered = 0;
    for (const link of links) {
      const checked = Boolean(form.querySelector(`input[name="${link.dataset.answer}"]:checked`));
      link.classList.toggle('answered', checked);
      link.setAttribute('aria-label', `Задание ${link.dataset.number}: ${checked ? 'ответ выбран' : 'без ответа'}`);
      if (checked) answered++;
    }
    document.getElementById('quiz-progress').value = answered;
    document.getElementById('quiz-status').textContent = `Отвечено ${answered} из ${links.length}`;
  }
  form.addEventListener('change', update);
  update();
})();
