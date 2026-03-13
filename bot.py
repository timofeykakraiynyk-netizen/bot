import telebot
from telebot import types
import random
import re
from rapidfuzz import fuzz

TOKEN = "8789084645:AAGqbKIwfRf9ZW7L8wYvzH1NTWahhYzI-qM"
MODERATOR_ID = 1185633013  # твой Telegram ID

bot = telebot.TeleBot(TOKEN)

# Временные вопросы
pending_questions = {}  # user_id -> текст

# Статистика
stats = {
    "total": 0,
    "Да": 0,
    "Нет": 0,
    "Возможно": 0,
    "Не уверен": 0,
    "Отклонено": 0
}

# Все варианты твоего имени
names = [
    "Тима", "Тимо", "Тим", "Тимка", "Тёма", "Тёмик", "Тёмич",
    "Тимофей", "тимофей",
    "Тимочка", "Тимофейчик", "Тимофа", "Тимофейчонок", "Тимка", 
    "Тимифий", "тимифий", "Тимифийчик", "тимифийчик",
    "Темафей", "темафей", "Тимофеич", "тимофеич", "Тимоффей", 
    "Тимоффчик", "Тимчонок", "Тимоф", "Тимкаф", "Тимишка",
    "Тимуша", "Тимося", "Тимонька", "Тимчик", "Тимашка", "Тими",
    "Тимкачик", "Тимифчик", "Тимоффчонок", "Тимофеичок"
]

# Нормализация текста: убираем пробелы, точки и другие символы
def normalize_text(text):
    return re.sub(r'[^а-яёА-ЯЁ]', '', text).lower()

# ИИ-проверка: возвращает True, если вопрос про тебя
def is_about_me(text):
    text_norm = normalize_text(text)
    for name in names:
        name_norm = normalize_text(name)
        ratio = fuzz.partial_ratio(name_norm, text_norm)
        if ratio > 70:  # порог похожести
            return True
    return False

# Команда старт
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Я бот Монетка 🪙\nЗадай вопрос и дождись моего ответа."
    )

# Обработка всех сообщений
@bot.message_handler(func=lambda message: True)
def handle_question(message):
    user_id = message.chat.id
    question = message.text.strip()

    if question == "":
        bot.send_message(user_id, "Ты не задал вопрос, попробуй ещё раз")
        return

    if is_about_me(question):
        # Вопрос про тебя → модерация
        pending_questions[user_id] = question
        stats["total"] += 1

        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("✅ Да", callback_data=f"answer_Да_{user_id}"))
        keyboard.add(types.InlineKeyboardButton("❌ Нет", callback_data=f"answer_Нет_{user_id}"))
        keyboard.add(types.InlineKeyboardButton("⚡ Возможно", callback_data=f"answer_Возможно_{user_id}"))
        keyboard.add(types.InlineKeyboardButton("🤔 Не уверен", callback_data=f"answer_Не уверен_{user_id}"))
        keyboard.add(types.InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{user_id}"))

        bot.send_message(
            MODERATOR_ID,
            f"Новый вопрос с упоминанием имени:\n\n{question}\n\nОт @{message.from_user.username}",
            reply_markup=keyboard
        )
    else:
        # Вопрос без имени → случайный ответ
        rare = random.randint(1, 20)
        if rare == 1:
            answer = random.choice(["💯 200% ДА", "💀 200% НЕТ"])
        else:
            answer = random.choice(["Да", "Нет", "Возможно", "Не уверен"])
        bot.send_message(user_id, f"🪙 Мой ответ: {answer}")

# Обработка кнопок модератора
@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    data = call.data

    if data.startswith("answer_"):
        parts = data.split("_")
        answer = parts[1]
        user_id = int(parts[2])

        question = pending_questions.pop(user_id, None)
        if question:
            stats[answer] += 1
            bot.send_message(user_id, f"🪙 Мой ответ: {answer}")
            bot.answer_callback_query(call.id, f"Ответ отправлен: {answer}")

    elif data.startswith("reject_"):
        user_id = int(data.split("_")[1])
        question = pending_questions.pop(user_id, None)
        if question:
            stats["Отклонено"] += 1
            bot.send_message(user_id, "❌ Бот отклонил вопрос")
            bot.answer_callback_query(call.id, "Вопрос отклонён ❌")

# Команда для просмотра статистики
@bot.message_handler(commands=['stats'])
def show_stats(message):
    if message.chat.id == MODERATOR_ID:
        msg = "📊 Статистика вопросов с твоим именем:\n"
        for k, v in stats.items():
            msg += f"{k}: {v}\n"
        bot.send_message(MODERATOR_ID, msg)
    else:
        bot.send_message(message.chat.id, "❌ Нет доступа")

bot.polling()