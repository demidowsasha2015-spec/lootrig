import os
from PIL import Image, ImageDraw, ImageFont

from config import TEMP_DIR


async def generate_build_image(build: dict) -> str:
    """Генерирует изображение со сборкой"""
    try:
        # Создаём пустое изображение
        img = Image.new('RGB', (800, 600), color='#1a1a2e')
        draw = ImageDraw.Draw(img)
        
        # Пытаемся загрузить шрифт (если нет — используем дефолтный)
        try:
            font = ImageFont.truetype("arial.ttf", 24)
            font_small = ImageFont.truetype("arial.ttf", 18)
        except:
            font = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Рисуем заголовок
        draw.text((20, 20), f"Игровая сборка за {build['budget']:,} ₽", fill='#00ff9d', font=font)
        
        # Список комплектующих
        y = 80
        components_list = [
            f"GPU: {build['gpu']['name']}",
            f"CPU: {build['cpu']['name']}",
            f"MB: {build['motherboard']['name']}",
            f"RAM: {build['ram']['name']}",
            f"Storage: {build['storage']['name']}",
            f"PSU: {build['psu']['name']}",
            f"Case: {build['case']['name']}",
        ]
        
        for comp in components_list:
            draw.text((20, y), comp, fill='white', font=font_small)
            y += 35
        
        # Итого
        draw.text((20, y + 20), f"Итого: {build['total']:,} ₽", fill='#ffaa00', font=font)
        
        os.makedirs(TEMP_DIR, exist_ok=True)
        path = os.path.join(TEMP_DIR, f"build_{hash(str(build))}.png")
        img.save(path)
        return path
    except Exception as e:
        print(f"Image generation error: {e}")
        return None