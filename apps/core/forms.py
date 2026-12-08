from io import BytesIO
from pathlib import Path

from django import forms
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image, ImageOps


class SafeImageField(forms.ImageField):
    """Validate the actual image and re-encode it, stripping uploaded metadata."""
    max_bytes = 5 * 1024 * 1024
    max_pixels = 16_000_000

    def to_python(self, data):
        if data and getattr(data, 'size', 0) > self.max_bytes:
            raise forms.ValidationError('Размер изображения не должен превышать 5 МБ.')
        upload = super().to_python(data)
        if upload is None:
            return None
        try:
            upload.seek(0)
            with Image.open(upload) as image:
                if image.format not in {'JPEG', 'PNG', 'WEBP'} or image.width * image.height > self.max_pixels:
                    raise forms.ValidationError('Выберите JPEG, PNG или WebP не более 16 мегапикселей.')
                image = ImageOps.exif_transpose(image)
                rgba = image.convert('RGBA')
                background = Image.new('RGB', rgba.size, 'white')
                background.paste(rgba, mask=rgba.getchannel('A'))
                background.thumbnail((1600, 1600))
                output = BytesIO()
                background.save(output, 'JPEG', quality=88, optimize=True)
            return SimpleUploadedFile(Path(upload.name).stem + '.jpg', output.getvalue(), content_type='image/jpeg')
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            raise forms.ValidationError('Не удалось обработать изображение.') from exc
