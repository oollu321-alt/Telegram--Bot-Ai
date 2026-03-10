import telebot
import requests
import os
# ================= CONFIG =================
import os

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL = "nvidia/nemotron-3-nano-30b-a3b"

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

# ================= MEMORY =================
user_memory = {}

# ================= AI FUNCTION =================
def ask_ai(user_id, prompt):

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    if user_id not in user_memory:
        user_memory[user_id] = [
            {
                "role": "system",
                "content": "You are an expert coding AI assistant. Help with programming, scripts, debugging and technical questions."
            }
        ]

    user_memory[user_id].append({
        "role": "user",
        "content": prompt
    })

    payload = {
        "model": MODEL,
        "messages": user_memory[user_id],
        "temperature": 0.5,
        "top_p": 0.9,
        "max_tokens": 3500
    }

    try:

        r = requests.post(url, headers=headers, json=payload, timeout=120)

        if r.status_code == 200:

            reply = r.json()["choices"][0]["message"]["content"]

            user_memory[user_id].append({
                "role": "assistant",
                "content": reply
            })

            # memory control
            if len(user_memory[user_id]) > 100:
                user_memory[user_id] = user_memory[user_id][-12:]

            return reply

        else:
            return f"❌ AI Error {r.status_code}\n{r.text}"

    except Exception as e:
        return f"❌ Request failed\n{e}"

# ================= SEND LONG MESSAGE =================
def send_long(chat_id, text):

    limit = 4096

    for i in range(0, len(text), limit):
        bot.send_message(chat_id, text[i:i+limit])

# ================= COMMANDS =================
@bot.message_handler(commands=['start'])
def start_cmd(message):

    bot.reply_to(
        message,
        "🤖 Qwen Coder AI Bot Ready!\n\n"
        "• Coding AI Enabled\n"
        "• Memory Enabled\n\n"
        "Send any programming question.\n"
        "Use /reset to clear memory."
    )

@bot.message_handler(commands=['reset'])
def reset_cmd(message):

    user_memory.pop(message.from_user.id, None)

    bot.reply_to(message, "🧠 Memory cleared.")

# ================= CHAT =================
@bot.message_handler(func=lambda m: True)
def chat(message):

    user_id = message.from_user.id

    bot.send_chat_action(message.chat.id, "typing")

    reply = ask_ai(user_id, message.text)

    send_long(message.chat.id, reply)

# ================= RUN =================
print("🤖Bot Running 🎊........")

bot.infinity_polling()