from telegram.ext import ApplicationBuilder, MessageHandler, filters, CallbackQueryHandler, CommandHandler
# Імпорт для обробки помилок OpenAI (припускаємо, що вони використовуються в gpt.py)
from openai import AuthenticationError, RateLimitError

# Припускаючи, що gpt.py та util.py існують і мають потрібні функції
from gpt import *
from util import *

# 1. TELEGRAM_TOKEN використовується для бота
TELEGRAM_TOKEN = "7994958014:AAGBtUSpaS04qZo4n1XgvSnp-Uf2gLEDzO4"

# 2. OPENAI_API_KEY потрібен для ChatGptService.
OPENAI_API_KEY = ("sk-proj-sR4oPArHqVHGCH8sKpiELgRFEvMJdgA24Xkt7jBIjGeEnJL3-ZOEUqWHCyHOu2"
                  "-JUPjZshgQgaT3BlbkFJu0ptmBaabkjxy-_N8rFNiK9TzI4dHEonmteC4um31Jm4sEq3vuqcR8nXlG3FZEFSBR22vP_zUA")


class Dialog:
    """Клас для зберігання стану діалогу (режиму)"""

    def __init__(self):
        self.mode = None


# Створюємо глобальні екземпляри (Переміщено на початок для коректної ініціалізації)
dialog = Dialog()
dialog.mode = None
chatgpt = ChatGptService(token=OPENAI_API_KEY)


# --- Функції обробки ---

async def start(update, context):
    # Очищуємо режим при команді /start
    dialog.mode = None

    msg = load_message("main")
    await send_photo(update, context, name="avatar_main")
    await send_text(update, context, msg)
    await show_main_menu(update, context, commands={
        "start": "Головне меню",
        # "profile": "Генерація профіля \uD83D\uDE0D", # ВИДАЛЕНО
        # "opener": "Повідомлення для знайомства \uD83E\uDD70", # ВИДАЛЕНО
        # "massage": "Переписка від вашого імені \uD83D\uDE08", # ВИДАЛЕНО
        "gpt": "Задати питання чату gpt \uD83E\uDDE0",
        "weather": "Прогноз погоди \u2601\uFE0F",
        "info": "Інформація та Фінанси \U0001F4B5"
    })


# --- Функції для ChatGPT ---

async def gpt(update, context):
    # Встановлюємо режим "gpt"
    dialog.mode = "gpt"

    await send_photo(update, context, name="gpt")

    # load_message для отримання вітального повідомлення/інструкції
    msg = load_message("gpt")
    await send_text(update, context, msg)

    await send_text(update, context,
                    text="Гарний вибір. Ваша задача запросити дівчину чи хлопця на побачення за 5 повідомлень")


async def gpt_dialog(update, context):
    # Отримуємо текст, який користувач ввів у режимі "gpt"
    text = update.message.text

    # Припускаємо, що load_prompt("gpt") повертає системний промт
    prompt = load_prompt("gpt")

    try:
        # Надсилаємо питання користувача в GPT
        answer = await chatgpt.send_question(prompt, text)

        # Надсилаємо відповідь користувачеві
        await send_text(update, context, answer)

    except RateLimitError:
        error_message = ("\u26A0\uFE0F Вибачте, але вичерпано ліміт запитів до ChatGPT (Quota Exceeded). "
                         "Будь ласка, спробуйте пізніше або перевірте свій баланс OpenAI.")
        await send_text(update, context, error_message)

    except AuthenticationError:
        error_message = "\u26A0\uFE0F Помилка автентифікації. Будь ласка, перевірте API ключ OpenAI."
        await send_text(update, context, error_message)

    except Exception as e:
        # Обробка інших можливих помилок (наприклад, мережі)
        error_message = f"\u26A0\uFE0F Виникла невідома помилка при обробці запиту: {e}"
        print(f"Помилка в gpt_dialog: {e}")
        await send_text(update, context, error_message)

    # Після відповіді або помилки, скидаємо режим.
    dialog.mode = None


# --- Функції для "Погоди" ---

async def get_mock_weather(city):
    """
    Імітація функції для отримання погоди.
    У реальному додатку тут потрібен запит до зовнішнього API (наприклад, OpenWeatherMap).
    """
    city_lower = city.lower().strip()
    if "київ" in city_lower or "kyiv" in city_lower:
        return f"\u2600\uFE0F Прогноз для Києва: +15°C, сонячно. Вітер: 5 м/с. Прогноз на сьогодні: без дощу."
    elif "львів" in city_lower or "lviv" in city_lower:
        return f"\u2614\uFE0F Прогноз для Львова: +12°C, сильний дощ. Вітер: 8 м/с. Візьміть парасольку!"
    elif "одеса" in city_lower or "odesa" in city_lower:
        return f"\u26C5 Прогноз для Одеси: +18°C, мінлива хмарність. Вітер з моря. Море: +16°C."
    else:
        return f"\u2753 Не вдалося знайти точний прогноз для міста '{city}'. Спробуйте інше місто або перевірте написання."


async def weather_command(update, context):
    """Встановлює режим погоди та просить користувача ввести назву міста."""
    dialog.mode = "weather"
    msg = "Чудово! \u2601\uFE0F Для якого міста ви хочете дізнатися прогноз погоди? Будь ласка, введіть його назву:"
    await send_text(update, context, msg)


async def weather_dialog(update, context):
    """Обробляє введену назву міста та повертає прогноз."""
    city = update.message.text
    weather_report = await get_mock_weather(city)

    await send_text(update, context, weather_report)
    dialog.mode = None  # Виходимо з режиму погоди


# --- НОВІ ФУНКЦІЇ ДЛЯ "ІНФОРМАЦІЇ/ФІНАНСІВ" ---

async def get_mock_currency_rates():
    """Імітація функції для отримання курсів валют."""
    return ("\U0001F4B1 **Курси Валют (Mock):**\n"
            "USD: 40.20 UAH\n"
            "EUR: 43.50 UAH\n"
            "PLN: 9.85 UAH\n"
            "Останнє оновлення: 15:00")


async def get_mock_fuel_prices():
    """Імітація функції для отримання вартості палива."""
    return ("\u26FD\uFE0F **Вартість Палива (Mock):**\n"
            "A-95: 55.99 UAH/л\n"
            "Дизель: 53.49 UAH/л\n"
            "Газ (LPG): 27.80 UAH/л\n"
            "Дані по Києву.")


async def get_mock_bitcoin_price():
    """Імітація функції для отримання курсу Bitcoin."""
    return ("\U0001F4B8 **Курс Bitcoin (Mock):**\n"
            "BTC/USD: $68,540.25\n"
            "Зміна за 24г: +1.5%\n"
            "Дані з Binance.")


async def info_command(update, context):
    """Встановлює режим "info" та виводить кнопки для вибору інформації."""
    dialog.mode = None  # Ця команда працює через кнопки, тому текстовий режим не потрібен
    msg = "Оберіть, яку фінансову інформацію ви бажаєте отримати:"
    await send_text_buttons(update, context, msg, {
        "info_currency": "Курси Валют \U0001F4B1",
        "info_fuel": "Вартість Палива \u26FD\uFE0F",
        "info_bitcoin": "Курс Bitcoin \U0001F4B8",
    })


async def info_button_handler(update, context):
    """Обробляє натискання кнопок для фінансової інформації."""
    query = update.callback_query.data
    await update.callback_query.answer()

    report = "Невідомий запит."

    if query == "info_currency":
        report = await get_mock_currency_rates()
    elif query == "info_fuel":
        report = await get_mock_fuel_prices()
    elif query == "info_bitcoin":
        report = await get_mock_bitcoin_price()

    await send_text(update, context, report)


# --- Головний обробник текстових повідомлень ---

async def hello(update, context):
    if dialog.mode == "gpt":
        await gpt_dialog(update, context)
    # elif dialog.mode == "date": # ВИДАЛЕНО
    #     await date_dialog(update, context)
    elif dialog.mode == "weather":
        await weather_dialog(update, context)
    else:
        await send_text(update, context,
                        "Будь ласка!!!, оберіть команду (/start) або режим діалогу (/gpt, /weather чи /info).")


async def buttons_handler(update, context):
    query = update.callback_query.data

    # Цей обробник тепер лише для загальних кнопок, не info_
    if query.startswith("info_"):
        # Пропускаємо info_ запити, оскільки вони обробляються info_button_handler
        return

    if query == "START":
        await send_text(update, context, text='Alredy Started!')
    elif query == "STOP":
        await send_text(update, context, text='Stoped!')
    else:
        await send_text(update, context, text=f'Unknown query received: {query}')

    await update.callback_query.answer()


# --- Налаштування додатку та обробників ---
app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

# Обробник команд
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("gpt", gpt))
# app.add_handler(CommandHandler("date", date)) # ВИДАЛЕНО
app.add_handler(CommandHandler("weather", weather_command))
app.add_handler(CommandHandler("info", info_command))  # НОВИЙ ОБРОБНИК

# Обробник текстових повідомлень (ігноруючи команди)
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, hello))

# Обробник натискань на inline-кнопки (використовуємо окремий обробник для нових функцій)
# app.add_handler(CallbackQueryHandler(date_button, pattern="^date_.*")) # ВИДАЛЕНО
app.add_handler(CallbackQueryHandler(info_button_handler, pattern="^info_.*"))  # НОВИЙ ОБРОБНИК

# Додамо універсальний обробник для інших кнопок
app.add_handler(CallbackQueryHandler(buttons_handler))

app.run_polling()
