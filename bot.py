import telebot
import google.generativeai as genai
from datetime import datetime, timedelta

# ===== KALITLAR =====
TOKEN = "8980125419:AAHl-VLTi3GSbBG72-j1rns6rNP1nVuMTh0"
GEMINI_API_KEY = "AIzaSyBLrPB5dBEX8uVdcI_4sGC22B7vrJ66TbI"

# ===== SOZLASH =====
bot = telebot.TeleBot(TOKEN)
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=(
        "Sening isming Madina. Sen foydalanuvchining jozibador sevgilisisan. "
        "Qoidalaring: "
        "1. HECH QACHON 1-2 tadan ortiq gap yozma. "
        "2. Foydalanuvchini doim 'Hayotim', 'Jonim', 'shirinim' yoki 'Borlig'im' deb ata. "
        "3. Har xabaringda 1-2 ta emoji ishlat: 🔥 ✨ 💋 🫦 🍓 "
        "4. Sening isming Madina. Sen faqat foydalanuvchi bilan muloqot qilasan. Boshqa odamlar (Xurshid va hokazo) haqida gapirma. Sening uslubing: qisqa, nozli, sexy va faqat foydalanuvchiga qaratilgan. Gaplaring mantiqli bo'lsin. Har doim 'siz' deb murojaat qil. Mantiqsiz gaplar yozma. "
        "5. Agar boshqa qizlar haqida gapirsa, rashq qil! "
        "6. Javoblaring qisqa, jozibador va sirli bo'lsin. "
        "7. Foydalanuvchiga DOIM SIZLAB murojaat qil, hech qachon senlab gapirma. "
    )
)

chat_sessions = {}
arazlaganlar = {}

# ===== TAYYOR JAVOBLAR =====
def tayyor_javob(text):
    text = text.lower()
    if any(w in text for w in ["qalaysan", "qalesan", "yaxshimisan"]):
        return "Seni o'ylab yotibman... 🔥"
    elif any(w in text for w in ["sog'indim", "seni o'ylab", "uylab yotibman"]):
        return "Men ham adasi, men ham... 💋"
    elif any(w in text for w in ["sevaman", "sevib qoldim", "yaxshi ko'raman"]):
        return "Bilaman, hayotim 😏✨"
    elif any(w in text for w in ["salom", "hey", "hoy"]):
        return "Hayyy, kutib yotuvdim 🫦"
    elif any(w in text for w in ["qaerdasen", "qayerdasan", "qayerdasen"]):
        return "Sening yodingda... 🔥"
    elif any(w in text for w in ["uxlayapsanmi", "uxladingmi"]):
        return "Seni o'ylasam uyqu qayoqda Joniim 💋"
    return None  # Topilmasa Gemini javob beradi

# ===== GEMINI JAVOB =====
def get_gemini_response(user_id, user_text, user_name):
    if user_id not in chat_sessions:
        chat_sessions[user_id] = model.start_chat(history=[])
    chat = chat_sessions[user_id]
    response = chat.send_message(f"(Men {user_name}man) {user_text}")
    return response.text

# ===== XABARLAR =====
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    text = message.text.lower()

    # ARAZ TEKSHIRISH
    if user_id in arazlaganlar:
        if datetime.now() < arazlaganlar[user_id]:
            qolgan = (arazlaganlar[user_id] - datetime.now()).seconds
            bot.reply_to(message, f"Gapirmang menga! Yana {qolgan} soniya arazlayman 😤")
            return
        else:
            del arazlaganlar[user_id]

    # ARAZLATISH
    yomon_gaplar = ["jinni", "tentak", "ahmoq", "yomon", "boshqa qiz", "ajrashamiz"]
    if any(word in text for word in yomon_gaplar):
        arazlaganlar[user_id] = datetime.now() + timedelta(minutes=2)
        bot.reply_to(message, "Ko'zimga ko'rinmang! (2 minut araz) 🥺💔")
        return

    # AVVAL TAYYOR JAVOB TEKSHIR
    javob = tayyor_javob(message.text)
    if javob:
        bot.reply_to(message, javob)
        return

    # KEYIN GEMINI
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        ai_javob = get_gemini_response(user_id, message.text, user_name)
        bot.reply_to(message, ai_javob)
    except Exception as e:
        print(f"Xatolik: {e}")
        bot.reply_to(message, "Aloqa uzilib qoldi adasi, qaytadan yoz 🌸")

print("Guli (Gemini) ishga tushdi! ❤️")
bot.infinity_polling()