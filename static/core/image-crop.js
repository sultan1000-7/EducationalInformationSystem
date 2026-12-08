/* Native upload remains usable when JavaScript or Cropper is unavailable. */
for (const input of document.querySelectorAll('input[type=file][data-crop]')) {
  const preview = input.closest('section')?.querySelector('[data-image-preview]');
  input.addEventListener('change', () => {
    const file = input.files[0];
    if (!file || !file.type.startsWith('image/') || file.size > 5 * 1024 * 1024) return;
    if (typeof Cropper === 'undefined' || typeof DataTransfer === 'undefined') return;
    const url = URL.createObjectURL(file);
    const dialog = document.createElement('dialog');
    if (!dialog.showModal) { URL.revokeObjectURL(url); return; }
    dialog.className = 'crop-dialog';
    dialog.innerHTML = '<h2>Обрезка изображения</h2><img alt="Предпросмотр"><div class="actions"><button class="button secondary" type="button" data-cancel>Без обрезки</button><button class="button" type="button" data-confirm>Применить</button></div>';
    const image = dialog.querySelector('img');
    let cropper;
    dialog.addEventListener('close', () => { cropper?.destroy(); URL.revokeObjectURL(url); dialog.remove(); }, { once: true });
    dialog.querySelector('[data-cancel]').onclick = () => dialog.close();
    dialog.querySelector('[data-confirm]').onclick = () => {
      if (!cropper) return;
      const button = dialog.querySelector('[data-confirm]'); button.disabled = true;
      const width = Number(input.dataset.crop) === 1 ? 600 : 960;
      cropper.getCroppedCanvas({width, fillColor: '#fff'}).toBlob(blob => {
        if (!blob) { button.disabled = false; return; }
        if (!dialog.open) return;
        const transfer = new DataTransfer();
        transfer.items.add(new File([blob], 'image.jpg', {type: 'image/jpeg'}));
        input.files = transfer.files;
        if (preview) { const imageUrl = URL.createObjectURL(blob); preview.onload = () => URL.revokeObjectURL(imageUrl); preview.src = imageUrl; }
        dialog.close();
      }, 'image/jpeg', 0.9);
    };
    image.onload = () => { if (dialog.open) cropper = new Cropper(image, {aspectRatio: Number(input.dataset.crop), viewMode: 1}); };
    image.onerror = () => dialog.close();
    document.body.append(dialog); dialog.showModal(); image.src = url;
  });
}
