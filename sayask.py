import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes
import json
import os
import random

# ================= AYARLAR =================
BOT_TOKEN = "7642212104:AAEZCUilCcvBDuZv8QGhbawhFcUGWXm_H8o"
ADMIN_ID = 6840212721
USER_FILE = "users.json"
YKS_DATE = datetime(2026, 6, 21, 10, 15)
# ==========================================

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

MOTIVASYON_SOZLERI = [
    "Başarı, hazırlıklı olanlar içindir. Çalışmaya devam et!",
    "Hayallerinin peşinden gitmekten asla vazgeçme.",
    "Her gün bir adım daha ileri, sınav günü bir zafer daha yakın!",
    "Zorluklar geçicidir, başarı kalıcı.",
    "Sen inandığın sürece imkansız yoktur!",
    "Bugün attığın her adım, yarının başarısı olacak.",
    "Unutma, en güçlü rakibin dün yaptıklarındır.",
    "Azimle çalışanlar, her zaman kazanır.",
    "Sınav bir son değil, güzel başlangıçların kapısıdır.",
    "Yorulursan dinlen, ama vazgeçme!"
]

# ================ USER KAYIT =================
def get_all_users():
    if not os.path.exists(USER_FILE):
        return []
    try:
        with open(USER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_user(user_id):
    users = set(get_all_users())
    users.add(user_id)
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(list(users), f)

def is_registered(user_id):
    return user_id in set(get_all_users())
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    save_user(user_id)
    await update.message.reply_text(
        "👋 Hoş geldin!\n\n"
        "📚 YKS Sayaç botuna başarıyla kayıt oldun.\n"
        "⏳ Sınava kalan süreyi görmek için /sayac yazabilirsin.\n\n"
        "Başarılar! 💪"
    )

async def sayac(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # 🔒 Start zorunluluğu
    if not is_registered(user_id):
        bot_username = context.bot.username
        start_link = f"https://t.me/{bot_username}?start=1"

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🚀 Start", url=start_link)]
        ])

        await update.message.reply_text(
            "❗ Beni kullanmak için önce bota start vermen gerekiyor.",
            reply_markup=keyboard
        )
        return

    now = datetime.now()
    kalan = YKS_DATE - now

    if kalan.total_seconds() <= 0:
        await update.message.reply_text("⏳ YKS başladı! Herkese başarılar 💪📚")
        return

    days = kalan.days
    hours = kalan.seconds // 3600
    minutes = (kalan.seconds % 3600) // 60

    motivasyon = random.choice(MOTIVASYON_SOZLERI)

    await update.message.reply_text(
        "📚 YKS'ye Kalan Süre\n\n"
        f"📅 {days} gün\n"
        f"⏰ {hours} saat\n"
        f"⌛ {minutes} dakika\n\n"
        f"💬 {motivasyon}"
    )

async def gonder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Bu komut sadece admin için.")
        return

    if not context.args:
        await update.message.reply_text("Kullanım: /gonder mesaj")
        return

    mesaj = " ".join(context.args)
    users = get_all_users()
    giden = 0

    for uid in users:
        try:
            await context.bot.send_message(uid, mesaj)
            giden += 1
        except:
            pass

    await update.message.reply_text(f"✅ {giden} kişiye mesaj gönderildi.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sayac", sayac))
    app.add_handler(CommandHandler("gonder", gonder))

    app.run_polling()

if __name__ == "__main__":
    main()
