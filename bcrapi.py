import requests
import threading
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, CallbackContext

# ================== CẤU HÌNH ==================
TOKEN = "8538656661:AAFNOvQDkBIVLxVhEAYadEwf_Yf5v1TtZwo"
ADMIN_IDS = [7383152421]

bot_on = True
user_tables = {}      # user_id : table_key (b1..b16)
last_phien = {}       # user_id : phien_hien_tai

API_TABLES = {
    f"b{i}": f"https://dudoanbcr.onrender.com/c{str(i).zfill(2)}"
    for i in range(1, 17)
}

# ================== TIỆN ÍCH ==================
def is_admin(uid):
    return uid in ADMIN_IDS

def bot_off_text():
    return (
        "━━━━━━━━━━━━━━━━━━\n"
        "🚫 BOT ĐANG TẠM TẮT\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "⚠️ Hệ thống đang bảo trì\n"
        "📌 Vui lòng quay lại sau\n"
        "━━━━━━━━━━━━━━━━━━"
    )

# ================== START ==================
def start(update: Update, context: CallbackContext):
    uid = update.effective_user.id

    if not bot_on and not is_admin(uid):
        update.message.reply_text(bot_off_text())
        return

    keyboard = []
    row = []
    for i in range(1, 17):
        row.append(
            InlineKeyboardButton(f"🎰 BÀN C{str(i).zfill(2)}", callback_data=f"b{i}")
        )
        if len(row) == 4:
            keyboard.append(row)
            row = []
    keyboard.append(row)

    update.message.reply_text(
        "━━━━━━━━━━━━━━━━━━\n"
        "🎰 BCR PREDICT SYSTEM\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "⚡ Dự đoán realtime – tự động\n"
        "👇 Chọn bàn để theo dõi\n"
        "━━━━━━━━━━━━━━━━━━",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ================== CHỌN BÀN ==================
def select_table(update: Update, context: CallbackContext):
    query = update.callback_query
    uid = query.from_user.id

    if not bot_on and not is_admin(uid):
        query.answer("⛔ Bot đang OFF", show_alert=True)
        return

    table = query.data
    user_tables[uid] = table
    last_phien[uid] = None

    query.edit_message_text(
        "━━━━━━━━━━━━━━━━━━\n"
        f"✅ ĐÃ CHỌN {table.upper()}\n"
        "📡 Bot sẽ tự gửi khi có phiên mới\n"
        "━━━━━━━━━━━━━━━━━━"
    )

# ================== AUTO CHECK PHIÊN ==================
def auto_check(bot):
    while True:
        if not bot_on:
            time.sleep(3)
            continue

        for uid, table in list(user_tables.items()):
            try:
                res = requests.get(API_TABLES[table], timeout=5).json()
                phien = res.get("phien_hien_tai")

                if last_phien.get(uid) != phien:
                    last_phien[uid] = phien

                    text = (
                        "━━━━━━━━━━━━━━━━━━\n"
                        f"🎰 BCR – {res.get('ban')}\n"
                        "━━━━━━━━━━━━━━━━━━\n\n"
                        "🟢 PHIÊN HIỆN TẠI\n"
                        f"➜ #{phien}\n\n"
                        "🔮 DỰ ĐOÁN NHANH\n"
                        f"➜ {res.get('du_doan')}\n\n"
                        "📊 CẦU HIỆN TẠI\n"
                        f"➜ {res.get('cau')}\n\n"
                        "⚡ Tự động khi sang phiên mới\n"
                        "━━━━━━━━━━━━━━━━━━"
                    )

                    bot.send_message(uid, text)

            except:
                pass

        time.sleep(5)

# ================== ADMIN ==================
def on(update: Update, context: CallbackContext):
    global bot_on
    if is_admin(update.effective_user.id):
        bot_on = True
        update.message.reply_text("✅ BOT ĐÃ BẬT")

def off(update: Update, context: CallbackContext):
    global bot_on
    if is_admin(update.effective_user.id):
        bot_on = False
        update.message.reply_text("⛔ BOT ĐÃ TẮT – USER BỊ CHẶN")

# ================== MAIN ==================
def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("on", on))
    dp.add_handler(CommandHandler("off", off))
    dp.add_handler(CallbackQueryHandler(select_table))

    threading.Thread(
        target=auto_check,
        args=(updater.bot,),
        daemon=True
    ).start()

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
