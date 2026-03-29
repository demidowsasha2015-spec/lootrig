import json
from aiogram import Router, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import COMPONENTS_PATH
from utils.db import is_premium
from utils.images import generate_build_image

router = Router()

with open(COMPONENTS_PATH, "r", encoding="utf-8") as f:
    components = json.load(f)

def select_build(budget: int, premium_mode: bool = False):
    """Подбирает сборку под бюджет"""
    # Сортируем видеокарты по цене, выбираем подходящую
    available_gpus = [g for g in components["gpus"] if g["price"] <= budget - 15000]
    if not available_gpus:
        return None
    
    # Выбираем лучшую видеокарту в бюджет
    gpu = sorted(available_gpus, key=lambda x: x["performance"], reverse=True)[0]
    remaining = budget - gpu["price"] - 5000  # резерв на корпус/БП
    
    # Подбираем CPU
    available_cpus = [c for c in components["cpus"] if c["price"] <= remaining - 10000]
    if not available_cpus:
        cpu = components["cpus"][0]
    else:
        cpu = sorted(available_cpus, key=lambda x: x["performance"], reverse=True)[0]
    remaining -= cpu["price"]
    
    # Материнская плата
    if "AM5" in cpu["name"] or "7000" in cpu["name"]:
        mb = [m for m in components["motherboards"] if m["socket"] == "AM5"][0]
    elif "AM4" in cpu["name"]:
        mb = [m for m in components["motherboards"] if m["socket"] == "AM4"][0]
    else:
        mb = [m for m in components["motherboards"] if m["socket"] == "LGA1700"][0]
    remaining -= mb["price"]
    
    # Оперативная память
    if "DDR5" in mb["name"]:
        ram = [r for r in components["ram"] if "DDR5" in r["name"]][0]
    else:
        ram = [r for r in components["ram"] if "DDR4" in r["name"]][0]
    remaining -= ram["price"]
    
    # Накопитель
    if remaining > 15000:
        storage = [s for s in components["storage"] if "2TB" in s["name"]][0]
    elif remaining > 8000:
        storage = [s for s in components["storage"] if "1TB" in s["name"]][0]
    else:
        storage = components["storage"][0]
    remaining -= storage["price"]
    
    # Блок питания
    if gpu["name"].startswith("RTX 4070") or gpu["name"].startswith("RX 7800"):
        psu = [p for p in components["psu"] if "850W" in p["name"]][0]
    else:
        psu = components["psu"][0]
    remaining -= psu["price"]
    
    # Корпус
    case = components["cases"][0]
    remaining -= case["price"]
    
    total = gpu["price"] + cpu["price"] + mb["price"] + ram["price"] + storage["price"] + psu["price"] + case["price"]
    
    return {
        "budget": budget,
        "total": total,
        "gpu": gpu,
        "cpu": cpu,
        "motherboard": mb,
        "ram": ram,
        "storage": storage,
        "psu": psu,
        "case": case,
        "remaining": remaining
    }

@router.message(lambda msg: getattr(msg.bot, "data", {}).get(msg.from_user.id, {}).get("state") == "waiting_budget")
async def handle_budget(message: types.Message):
    try:
        budget = int(message.text.strip())
        if budget < 30000:
            await message.answer("⚠️ Бюджет должен быть не менее 30 000 ₽ для базовой сборки. Попробуй ещё раз:")
            return
    except ValueError:
        await message.answer("❌ Введи число, например: 80000")
        return
    
    # Сбрасываем состояние
    msg_bot = message.bot
    if not hasattr(msg_bot, "data"):
        msg_bot.data = {}
    if message.from_user.id in msg_bot.data:
        del msg_bot.data[message.from_user.id]
    
    # Проверяем премиум
    premium = await is_premium(message.from_user.id)
    
    # Подбираем сборку
    build = select_build(budget, premium_mode=premium)
    if not build:
        await message.answer("😞 На этот бюджет не удалось собрать игровой ПК. Попробуй увеличить бюджет.")
        return
    
    # Формируем текст
    text = f"""🎮 **Сборка ПК под {budget:,} ₽**

💪 **Видеокарта:** {build['gpu']['name']} — {build['gpu']['price']:,} ₽
🧠 **Процессор:** {build['cpu']['name']} — {build['cpu']['price']:,} ₽
🔧 **Материнская плата:** {build['motherboard']['name']} — {build['motherboard']['price']:,} ₽
💾 **Оперативная память:** {build['ram']['name']} — {build['ram']['price']:,} ₽
💽 **Накопитель:** {build['storage']['name']} — {build['storage']['price']:,} ₽
⚡ **Блок питания:** {build['psu']['name']} — {build['psu']['price']:,} ₽
🏠 **Корпус:** {build['case']['name']} — {build['case']['price']:,} ₽

─────────────────────
💰 **Итого:** {build['total']:,} ₽
📊 **Остаток бюджета:** {build['remaining']:,} ₽

🔄 *Сборка подобрана автоматически. Рекомендуем проверить совместимость по длине видеокарты и высоте кулера!*
"""
    
    # Генерируем картинку для виральности
    image_path = await generate_build_image(build)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Сравнить с другим вариантом", callback_data=f"compare_{budget}")],
        [InlineKeyboardButton(text="📢 Поделиться", switch_inline_query=f"Сборка ПК за {budget:,} ₽")],
        [InlineKeyboardButton(text="💎 Получить 3 варианта (Премиум)", callback_data="premium")]
    ])
    
    if image_path:
        with open(image_path, "rb") as photo:
            await message.answer_photo(
                photo,
                caption=text,
                parse_mode="Markdown",
                reply_markup=keyboard
            )
    else:
        await message.answer(text, parse_mode="Markdown", reply_markup=keyboard)