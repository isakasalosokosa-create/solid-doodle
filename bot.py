import asyncio
import logging
import time
import urllib.parse
from datetime import datetime
from typing import Dict, Optional

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# --- КОНФИГ ---
TOKEN = "8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U"
CHANNEL_LINK = "https://t.me/themeloveee"
MANAGER_USERNAME = "elbukaevaa"
BOT_NAME = "CheatingVip"

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Инициализация бота и диспетчера ---
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# --- Хранилище данных пользователей ---
user_sessions: Dict[int, Dict] = {}  # {user_id: {'platform': str, 'waiting_custom': bool}}

# --- Статистика бота ---
stats = {
    'total_users': 0,
    'total_orders': 0,
    'users_data': {}
}

# --- Функция обновления статистики ---
def update_stats(user_id: int, action: str):
    if user_id not in stats['users_data']:
        stats['total_users'] += 1
        stats['users_data'][user_id] = {
            'first_seen': datetime.now(),
            'orders': 0
        }
    
    if action == 'order':
        stats['total_orders'] += 1
        stats['users_data'][user_id]['orders'] += 1

# --- Функция ЗАГРУЗКИ ---
async def show_loading(callback_query: CallbackQuery, action_type: str = None, platform: str = None, quantity: str = None):
    frames = [
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[          ] 0%\n<i>Подготовка...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[█         ] 15%\n<i>Активация...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[███       ] 30%\n<i>Настройка...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[█████     ] 50%\n<i>Калибровка...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[███████   ] 70%\n<i>Подготовка результата...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[█████████ ] 90%\n<i>Финализация...</i>",
        "🔥 <b>ЗАГРУЗКА</b> 🔥\n[██████████] 100%\n<i>✅ ГОТОВО!</i>"
    ]
    
    for frame in frames:
        try:
            await callback_query.message.edit_text(frame)
            await asyncio.sleep(0.3)
        except:
            pass
    
    if action_type == 'channel':
        text = "✅ <b>ГОТОВО!</b>\n\n👇 Нажми кнопку, чтобы перейти в наш канал:"
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 ПЕРЕЙТИ В КАНАЛ 📢", url=CHANNEL_LINK)],
            [InlineKeyboardButton(text="◀️ НАЗАД", callback_data="back_to_start")]
        ])
        try:
            await callback_query.message.edit_text(text, reply_markup=markup)
        except:
            pass
    
    elif action_type == 'buy' and platform and quantity:
        update_stats(callback_query.from_user.id, 'order')
        
        # Создаем ссылку с готовым текстом для менеджера
        auto_text = f"Здравствуйте! Я выбрал {quantity} подписчиков для {platform.upper()}. Сколько это будет стоить?"
        encoded_text = urllib.parse.quote(auto_text)
        manager_link = f"https://t.me/{MANAGER_USERNAME}?start={encoded_text}&text={encoded_text}"
        
        text = f"✅ <b>ЗАКАЗ СФОРМИРОВАН!</b>\n\n📱 Платформа: <b>{platform.upper()}</b>\n👥 Количество: <b>{quantity}</b> подписчиков\n\n👇 Нажми кнопку, чтобы связаться с менеджером:"
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 СВЯЗАТЬСЯ С МЕНЕДЖЕРОМ", url=manager_link)],
            [InlineKeyboardButton(text="◀️ НАЗАД В МЕНЮ", callback_data="back_to_start")]
        ])
        
        try:
            await callback_query.message.edit_text(text, reply_markup=markup)
        except:
            pass

# --- Клавиатуры ---
def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 ПЕРЕХОД В КАНАЛ 🚀", callback_data="show_loading_and_channel")],
        [InlineKeyboardButton(text="💎 КУПИТЬ ПОДПИСЧИКОВ 💎", callback_data="show_platforms")],
        [InlineKeyboardButton(text="📊 СТАТИСТИКА БОТА 📊", callback_data="show_stats")],
        [InlineKeyboardButton(text="👨‍💼 СВЯЗЬ С МЕНЕДЖЕРОМ 👨‍💼", url=f"https://t.me/{MANAGER_USERNAME}")]
    ])

def platforms_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📷 INSTAGRAM", callback_data="platform_instagram"),
            InlineKeyboardButton(text="🎵 TIKTOK", callback_data="platform_tiktok")
        ],
        [
            InlineKeyboardButton(text="✈️ TELEGRAM", callback_data="platform_telegram"),
            InlineKeyboardButton(text="▶️ YOUTUBE", callback_data="platform_youtube")
        ],
        [InlineKeyboardButton(text="◀️ НАЗАД", callback_data="back_to_start")]
    ])

def quantity_keyboard(platform: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="100 👥", callback_data=f"qty_{platform}:100"),
            InlineKeyboardButton(text="500 👥", callback_data=f"qty_{platform}:500"),
            InlineKeyboardButton(text="1000 👥", callback_data=f"qty_{platform}:1000")
        ],
        [
            InlineKeyboardButton(text="2500 👥", callback_data=f"qty_{platform}:2500"),
            InlineKeyboardButton(text="5000 👥", callback_data=f"qty_{platform}:5000")
        ],
        [InlineKeyboardButton(text="✏️ ВЫБРАТЬ СВОЕ", callback_data=f"custom_qty_{platform}")],
        [InlineKeyboardButton(text="◀️ НАЗАД", callback_data="show_platforms")]
    ])

# --- Обработчик команды /start ---
@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.first_name
    
    update_stats(user_id, 'start')
    
    welcome_text = (
        f"✨ <b>ДОБРО ПОЖАЛОВАТЬ В {BOT_NAME}!</b> ✨\n\n"
        f"👋 Привет, <b>{username}</b>!\n\n"
        f"🔥 <b>ТВОЙ ИМБОВЫЙ ПОМОЩНИК</b> 🔥\n\n"
        f"✅ <b>Мои возможности:</b>\n"
        f"└ 🚀 Мгновенный переход в канал\n"
        f"└ 💎 Покупка подписчиков\n"
        f"└ 📊 Прозрачная статистика\n"
        f"└ 💬 24/7 поддержка менеджера\n\n"
        f"👇 <b>Выбери действие:</b>"
    )
    
    await message.answer(welcome_text, reply_markup=main_menu())

# --- Обработчик статистики ---
@dp.callback_query(F.data == "show_stats")
async def show_statistics(callback_query: CallbackQuery):
    total_users = stats['total_users']
    total_orders = stats['total_orders']
    
    stats_text = (
        f"📊 <b>СТАТИСТИКА {BOT_NAME}</b> 📊\n\n"
        f"👥 <b>Всего пользователей:</b> {total_users}\n"
        f"💰 <b>Всего заказов:</b> {total_orders}\n"
        f"⭐ <b>Активность:</b> Высокая\n\n"
        f"📈 <b>Реальные данные</b>\n"
        f"└ Пользователи: {total_users}\n"
        f"└ Заказы: {total_orders}\n\n"
        f"🔥 <i>Бот работает стабильно!</i>"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 ОБНОВИТЬ", callback_data="show_stats")],
        [InlineKeyboardButton(text="◀️ НАЗАД", callback_data="back_to_start")]
    ])
    
    try:
        await callback_query.message.edit_text(stats_text, reply_markup=markup)
    except:
        await callback_query.message.answer(stats_text, reply_markup=markup)
    
    await callback_query.answer()

# --- Обработчик перехода в канал с загрузкой ---
@dp.callback_query(F.data == "show_loading_and_channel")
async def handle_channel_loading(callback_query: CallbackQuery):
    try:
        await callback_query.message.edit_reply_markup(reply_markup=None)
    except:
        pass
    
    # Создаем задачу на загрузку
    asyncio.create_task(show_loading(callback_query, 'channel'))
    await callback_query.answer()

# --- Показать выбор платформы ---
@dp.callback_query(F.data == "show_platforms")
async def show_platforms(callback_query: CallbackQuery):
    text = "📌 <b>ВЫБЕРИ ПЛАТФОРМУ:</b>"
    try:
        await callback_query.message.edit_text(text, reply_markup=platforms_keyboard())
    except:
        await callback_query.message.answer(text, reply_markup=platforms_keyboard())
    await callback_query.answer()

# --- Обработка выбора платформы ---
@dp.callback_query(F.data.startswith("platform_"))
async def handle_platform(callback_query: CallbackQuery):
    platform = callback_query.data.split("_")[1]
    user_id = callback_query.from_user.id
    
    user_sessions[user_id] = {'platform': platform, 'waiting_custom': False}
    
    text = f"✅ ВЫБРАНО: <b>{platform.upper()}</b>\n\n📊 <b>ВЫБЕРИ КОЛИЧЕСТВО ПОДПИСЧИКОВ:</b>"
    
    try:
        await callback_query.message.edit_text(text, reply_markup=quantity_keyboard(platform))
    except:
        await callback_query.message.answer(text, reply_markup=quantity_keyboard(platform))
    
    await callback_query.answer()

# --- Обработка выбора количества (готовые кнопки) ---
@dp.callback_query(F.data.startswith("qty_"))
async def handle_quantity_button(callback_query: CallbackQuery):
    data = callback_query.data.replace("qty_", "")
    parts = data.split(":")
    platform = parts[0]
    quantity = parts[1]
    
    # Запускаем загрузку
    asyncio.create_task(show_loading(callback_query, 'buy', platform, quantity))
    await callback_query.answer()

# --- Обработка выбора "свое количество" ---
@dp.callback_query(F.data.startswith("custom_qty_"))
async def handle_custom_quantity(callback_query: CallbackQuery):
    platform = callback_query.data.replace("custom_qty_", "")
    user_id = callback_query.from_user.id
    
    user_sessions[user_id] = {'platform': platform, 'waiting_custom': True}
    
    text = f"✅ ВЫБРАНО: <b>{platform.upper()}</b>\n\n✏️ <b>ВВЕДИ СВОЕ КОЛИЧЕСТВО</b>\n\nДоступно: от 100 до 1,000,000\n\n💡 Просто напиши число в чат:"
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ НАЗАД", callback_data=f"platform_{platform}")]
    ])
    
    try:
        await callback_query.message.edit_text(text, reply_markup=markup)
    except:
        await callback_query.message.answer(text, reply_markup=markup)
    
    await callback_query.answer()

# --- Обработка ручного ввода количества ---
@dp.message()
async def handle_custom_quantity_input(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_sessions or not user_sessions[user_id].get('waiting_custom', False):
        return
    
    platform = user_sessions[user_id]['platform']
    quantity_text = message.text.strip()
    
    try:
        quantity = int(quantity_text)
        if quantity < 100:
            await message.reply("❌ Минимальное количество - 100 подписчиков!\n\nПопробуй еще раз:")
            return
        if quantity > 1000000:
            await message.reply("❌ Максимальное количество - 1,000,000 подписчиков!\n\nПопробуй еще раз:")
            return
    except ValueError:
        await message.reply("❌ Пожалуйста, введи число!\n\nПример: 1000")
        return
    
    # Удаляем сообщение пользователя
    try:
        await message.delete()
    except:
        pass
    
    # Создаем фейковое сообщение для callback
    class FakeCallback:
        def __init__(self, msg):
            self.message = msg
            self.from_user = msg.from_user
    
    fake_callback = FakeCallback(message)
    
    # Запускаем загрузку
    asyncio.create_task(show_loading(fake_callback, 'buy', platform, quantity))
    
    # Очищаем сессию
    del user_sessions[user_id]

# --- Назад в главное меню ---
@dp.callback_query(F.data == "back_to_start")
async def back_to_start(callback_query: CallbackQuery):
    username = callback_query.from_user.first_name
    welcome_text = (
        f"✨ <b>ДОБРО ПОЖАЛОВАТЬ В {BOT_NAME}!</b> ✨\n\n"
        f"👋 Привет, <b>{username}</b>!\n\n"
        f"🔥 <b>ТВОЙ ИМБОВЫЙ ПОМОЩНИК</b> 🔥\n\n"
        f"✅ <b>Мои возможности:</b>\n"
        f"└ 🚀 Мгновенный переход в канал\n"
        f"└ 💎 Покупка подписчиков\n"
        f"└ 📊 Прозрачная статистика\n"
        f"└ 💬 24/7 поддержка менеджера\n\n"
        f"👇 <b>Выбери действие:</b>"
    )
    
    try:
        await callback_query.message.edit_text(welcome_text, reply_markup=main_menu())
    except:
        await callback_query.message.answer(welcome_text, reply_markup=main_menu())
    
    # Очищаем сессию пользователя
    if callback_query.from_user.id in user_sessions:
        del user_sessions[callback_query.from_user.id]
    
    await callback_query.answer()

# --- Запуск бота ---
async def main():
    logger.info(f"🔥 {BOT_NAME} ЗАПУЩЕН! 🔥")
    logger.info(f"📢 Канал: {CHANNEL_LINK}")
    logger.info(f"💸 Менеджер: @{MANAGER_USERNAME}")
    logger.info("⚡ Бот работает...\n")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())