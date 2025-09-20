import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import token
from logic import *
import time
from telebot import types

bot = telebot.TeleBot(token)
user_scores = {}

#**kwargs (keyword arguments) - это специальный синтаксис в Python, 
# который позволяет функции принимать произвольное количество 
# именованных аргументов.



def send_message_with_typing(chat_id, text, delay=0.03, typing_duration=None, **kwargs):
    try:
       # Включаем индикатор набора текста
        bot.send_chat_action(chat_id, 'typing')
        
        # Рассчитываем длительность набора текста
        if typing_duration is None:
            typing_duration = min(max(len(text) * 0.1, 1.0), 3.0)
        time.sleep(typing_duration)
    
        if len(text) <= 100:
            typed_text = ""
            for char in text:
                typed_text += char
                time.sleep(delay)
            # Отправляем сообщение с переданными параметрами
            bot.send_message(chat_id, typed_text, **kwargs)
        else:
            # Для длинных сообщений отправляем сразу
            bot.send_message(chat_id, text, **kwargs)
            
    except Exception as e:
        print(f"Ошибка при отправке сообщения: {e}")
        bot.send_message(chat_id, text, **kwargs)


def gen_markup_for_text():
        markup = InlineKeyboardMarkup()
        markup.row_width = 1
        markup.add(InlineKeyboardButton('Получить ответ', callback_data='text_ans'),
                   InlineKeyboardButton('Перевести сообщение', callback_data='text_translate'))
        
        return markup


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):

    #delete keyboard
    user_id = call.from_user.id
    if user_id not in user_scores:
        user_scores[user_id] = 0
    data_parts = call.data.split('_')
    action = data_parts[0]
    question_id = data_parts[1] if len(data_parts) > 1 else None
    try:
        bot.edit_message_reply_markup(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=None
        )
    except Exception as e:
        print(f"Ошибка при удалении клавиатуры: {e}")



    if "text" in call.data:
        obj = TextAnalysis.memory[call.from_user.username][-1]
        if call.data == "text_ans":
            bot.send_message(call.message.chat.id, obj.response)
        elif call.data == "text_translate":
            bot.send_message(call.message.chat.id,  obj.translation)


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # Дополнительное задание
    TextAnalysis(message.text, message.from_user.username)
    send_message_with_typing(message.chat.id, "Я получил твое сообщение! Что ты хочешь с ним сделать?", reply_markup=gen_markup_for_text())

bot.infinity_polling(none_stop=True)
