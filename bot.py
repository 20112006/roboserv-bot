import telebot
from telebot import types
import time
import threading

TOKEN = "8640083780:AAEdhVBRWH2Kz5EiX5yJ55FArpvNrxcFOHc"
CHANNEL = "@roboserv_mykolaiv"

bot = telebot.TeleBot(TOKEN)

user_data = {}

def repost_later(text, delay):
    def task():
        time.sleep(delay)
        bot.send_message(CHANNEL, f"🔁 ПІДНЯТТЯ\n\n{text}")
    threading.Thread(target=task).start()

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📢 Подати оголошення")
    bot.send_message(message.chat.id, "Вітаю! Подайте оголошення 👇", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "📢 Подати оголошення")
def ad_type(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("Робота", "Послуга")
    bot.send_message(message.chat.id, "Оберіть тип:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text in ["Робота", "Послуга"])
def ad_text(message):
    user_data[message.chat.id] = {"type": message.text}
    bot.send_message(message.chat.id, "Напишіть текст:")
    bot.register_next_step_handler(message, ad_contact)

def ad_contact(message):
    user_data[message.chat.id]["text"] = message.text
    bot.send_message(message.chat.id, "Контакт:")
    bot.register_next_step_handler(message, choose_tariff)

def choose_tariff(message):
    user_data[message.chat.id]["contact"] = message.text

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("100 грн", callback_data="pay_100"))
    markup.add(types.InlineKeyboardButton("200 грн", callback_data="pay_200"))
    markup.add(types.InlineKeyboardButton("300 грн", callback_data="pay_300"))

    bot.send_message(message.chat.id, "Оберіть тариф:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("pay_"))
def fake_payment(call):
    price = call.data.split("_")[1]
    data = user_data[call.message.chat.id]

    post = f"""
📢 {data['type']}

{data['text']}

📞 {data['contact']}
"""

    bot.send_message(CHANNEL, post)
    bot.send_message(call.message.chat.id, f"✅ Оплачено ({price} грн). Опубліковано!")

    if price == "200":
        repost_later(post, 86400)

    if price == "300":
        repost_later(post, 86400)
        repost_later(post, 172800)

bot.polling()
