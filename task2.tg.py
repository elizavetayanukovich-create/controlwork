import os.path
import telebot
from random import randint,choice
from PIL import Image
from datetime import datetime

from googletrans import Translator

TOKEN = "8640439979:AAHPZDig9HJtWcpx5HGTODlmk8LVMRDt9PI"

BUTTON_PASSWORD = "Пароль"
BUTTON_DAY = "День Недели"
BUTTON_TRANSLATE = "Перевод"
BUTTON_FACT = "Факт"

USER_CURRENT_IMAGE_PATH = {}

bot = telebot.TeleBot(TOKEN)


def create_menu():
    keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)


    button_password = telebot.types.KeyboardButton(BUTTON_PASSWORD)
    button_day = telebot.types.KeyboardButton(BUTTON_DAY)
    button_translate = telebot.types.KeyboardButton(BUTTON_TRANSLATE)
    button_fact = telebot.types.KeyboardButton(BUTTON_FACT)

    keyboard.add(button_password, button_fact)
    keyboard.add(button_day, button_translate)

    return keyboard


def translate_russian_to_english(text):

    try:
        translator = Translator()
        translated = translator.translate(text, src='ru', dest='en')

        if translated and translated.text:
            return translated.text
        else:
            return "Не удалось перевести текст. Попробуйте еще раз."

    except Exception as e:
        return f"Ошибка перевода: {str(e)}"


def create_filters_keyboard():
    keyboard = telebot.types.InlineKeyboardMarkup()

    button_gray_filter = telebot.types.InlineKeyboardButton(
        text="Черно-белый",
        callback_data="filter_grayscale"
    )
    keyboard.add(button_gray_filter)
    return keyboard


def apply_grayscale_filter(source_path, result_path):
    image = Image.open(source_path).convert("RGB")

    width, height = image.width, image.height
    for i in range(width):
        for j in range(height):
            r, g, b = image.getpixel((i, j))
            gray = (r + g + b) // 3
            image.putpixel((i, j), (gray, gray, gray))

    image.save(result_path)


def arrange_folders():
    if not os.path.exists("origins"):
        os.mkdir("origins")

    if not os.path.exists("results"):
        os.mkdir("results")


@bot.message_handler(commands=['start', 'help'])
def handle_start_and_help(message):
    bot.send_message(
        message.chat.id,
        "Привет!🖐\n "
        "Мои команды:\n"
        "/start - запуск бота\n"
        "/help - справка\n"
        "/pass - Сгенерировать пароль\n"
        "/week - День недели\n"
        "/fact - Факт\n"
        "/translate - Переводчик с русского на английский"
        "Или отправь мне фото для наложения фильтра\n",
        reply_markup=create_menu()
    )


@bot.message_handler(func=lambda message: message.text == BUTTON_PASSWORD)
@bot.message_handler(commands=['pass'])
def Pasword(message):
    password = ""
    for i in range(0, 12):
        c = randint(0, 9)
        c = str(c)
        password += c
    bot.send_message(
        message.chat.id,
        password,
        reply_markup=create_menu()
    )

@bot.message_handler(func=lambda message: message.text == BUTTON_FACT)
@bot.message_handler(commands=['fact'])
def Fact(message):
    facts = [
        'У собаки 4 лапы',
        'Минск столица РБ',
        'Свет от солнца до земли идет примерно 8 минут',
        'Солигорск - столица мира'
    ]
    fact = choice(facts)
    bot.send_message(
        message.chat.id,
        fact,
        reply_markup=create_menu()
    )




@bot.message_handler(func=lambda message: message.text == BUTTON_DAY)
@bot.message_handler(commands=['week'])
def Date_now(message):
    now = datetime.now()
    days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
    weekday_name = days[now.weekday()]

    bot.send_message(
        message.chat.id,
        f"Сегодня: {weekday_name}",
        reply_markup=create_menu()
    )
@bot.message_handler(func=lambda message: message.text == BUTTON_TRANSLATE)
@bot.message_handler(commands=['translate'])
def handle_translate_command(message):
    msg = bot.send_message(
        message.chat.id,
        "Введите слово или фразу на русском языке для перевода на английский:",
        reply_markup=create_menu()
    )
    bot.register_next_step_handler(msg, process_translation)

def process_translation(message):
    russian_text = message.text
    translated_text = translate_russian_to_english(russian_text)

    bot.send_message(
        message.chat.id,
        f" Исходный текст: {russian_text}\n Перевод: {translated_text}",
        reply_markup=create_menu()
    )



@bot.message_handler(content_types=['text'])
def handle_any_text(message):
    bot.send_message(
        message.chat.id,
        "Я вас не понял (Используйте команды /start или /help)",
        reply_markup=create_menu()
    )


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    arrange_folders()

    chat_id = message.chat.id
    photo_info = message.photo[len(message.photo) - 1]

    file_info = bot.get_file(photo_info.file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    image_path = f"origins/{chat_id}_orig.jpg"

    with open(image_path, "wb") as image_file:
        image_file.write(downloaded_file)

    USER_CURRENT_IMAGE_PATH[chat_id] = image_path
    bot.send_message(
        chat_id,
        "Фото получено, выберите фильтр",
        reply_markup=create_filters_keyboard()
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    callback_data = call.data
    chat_id = call.message.chat.id

    if callback_data.startswith("filter"):
        if chat_id not in USER_CURRENT_IMAGE_PATH:
            bot.answer_callback_query(call.id, "Сначала отправьте картинку!")
            return

        source_path = USER_CURRENT_IMAGE_PATH[chat_id]
        result_path = f"results/{chat_id}_pic.jpg"

        apply_grayscale_filter(source_path, result_path)

        with open(result_path, "rb") as image_file:
            bot.send_photo(
                chat_id,
                image_file,
                caption="Готово!",
                reply_markup=create_menu()
            )
        USER_CURRENT_IMAGE_PATH.pop(chat_id)
        return


bot.infinity_polling()