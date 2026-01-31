import logging
import random
import json
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import WebAppInfo, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# Установите свой токен бота, полученный от BotFather
BOT_TOKEN = "8224636884:AAETicK3Q_o3b5r5qiO0PAPORDUqEJZGU-0"
# Установите URL вашего Mini App. Оно должно быть доступно по HTTPS!
MINI_APP_URL = "file:///C:/!CS_CHEAT!/mini_app.html" # ОБЯЗАТЕЛЬНО ОБНОВИТЕ ЭТО!

# Включите логирование для отладки
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def command_start_handler(message: types.Message) -> None:
    """
    Обрабатывает команду /start.
    Предлагает открыть Mini App для игры.
    """
    logger.info(f"Получена команда /start от пользователя {message.from_user.full_name} ({message.from_user.id})")

    # Создаем кнопку, которая открывает Mini App
    keyboard_builder = ReplyKeyboardBuilder()
    keyboard_builder.add(
        KeyboardButton(text="Играть в Камень, Ножницы, Бумага", web_app=WebAppInfo(url=MINI_APP_URL))
    )
    reply_markup = keyboard_builder.as_markup(resize_keyboard=True, one_time_keyboard=False)

    await message.answer(
        f"Привет, {message.from_user.full_name}! Нажми кнопку ниже, чтобы начать играть в 'Камень, Ножницы, Бумага'!",
        reply_markup=reply_markup,
    )

@dp.message(Command("help"))
async def command_help_handler(message: types.Message) -> None:
    """
    Обрабатывает команду /help.
    """
    await message.answer("Я бот для игры 'Камень, Ножницы, Бумага'. Используйте /start, чтобы начать игру.")


@dp.message(lambda message: message.web_app_data)
async def web_app_data_handler(message: types.Message) -> None:
    """
    Обрабатывает данные, полученные от Mini App.
    В aiogram v3+ web_app_data напрямую доступен в message.
    """
    raw_data = message.web_app_data.data
    user = message.from_user
    logger.info(f"Получены данные от Mini App от {user.full_name} ({user.id}): {raw_data}")

    try:
        data = json.loads(raw_data)
        if data.get("action") == "play_rps":
            player_choice = data.get("choice")
            if player_choice in ["Камень", "Ножницы", "Бумага"]:
                await play_rps_game(message, player_choice)
            else:
                await message.answer(f"Неизвестный выбор: {player_choice}")
        else:
            await message.answer(f"Я получил от вашего мини-приложения неигровые данные: {raw_data}")
    except json.JSONDecodeError:
        await message.answer(f"Я получил невалидные данные от вашего мини-приложения: {raw_data}")

async def play_rps_game(message: types.Message, player_choice: str) -> None:
    """
    Логика игры Камень, Ножницы, Бумага.
    """
    choices = ["Камень", "Ножницы", "Бумага"]
    bot_choice = random.choice(choices)

    result = ""
    if player_choice == bot_choice:
        result = "Ничья! 🤝"
    elif (player_choice == "Камень" and bot_choice == "Ножницы") or \
         (player_choice == "Ножницы" and bot_choice == "Бумага") or \
         (player_choice == "Бумага" and bot_choice == "Камень"):
        result = "Ты победил! 🎉"
    else:
        result = "Бот победил! 🤖"

    await message.answer(
        f"Твой выбор: {player_choice}\n"
        f"Выбор бота: {bot_choice}\n"
        f"Результат: {result}"
    )

async def main() -> None:
    """
    Основная функция для запуска бота.
    """
    logger.info("Бот запущен. Ожидание обновлений...")
    # Запускаем поллинг (ожидание обновлений)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
