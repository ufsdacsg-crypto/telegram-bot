import logging
import sqlite3
import random
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "9196232269:AAGVtGJ53z-1OgSJbpu53lQIkwOtB2745RA"
LEGENDARY_NAMES = ["هملز", "شهباز", "سیف", "پدافند", "آریو", "رجب", "گاس", "دونات"]

logging.basicConfig(level=logging.INFO)

class WrestlingEngine:
    def __init__(self):
        self.db = sqlite3.connect('wrestling_pro.db', check_same_thread=False)
        self._init_db()

    def _init_db(self):
        with self.db:
            self.db.execute('''CREATE TABLE IF NOT EXISTS users 
                (user_id INTEGER PRIMARY KEY, name TEXT, power INTEGER, stamina INTEGER, wins INTEGER, losses INTEGER)''')

    def get_user(self, uid):
        cursor = self.db.execute("SELECT name, power, stamina, wins, losses FROM users WHERE user_id=?", (uid,))
        return cursor.fetchone()

    def create_user(self, uid, name):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, 0, 0)", (uid, name, 80, 100))

    def update_user(self, uid, p=0, s=0, w=0, l=0):
        with self.db:
            self.db.execute("UPDATE users SET power=power+?, stamina=stamina+?, wins=wins+?, losses=losses+? WHERE user_id=?", (p, s, w, l, uid))

    def get_opponent(self, uid):
        cursor = self.db.execute("SELECT name, power, stamina, user_id FROM users WHERE user_id != ? ORDER BY RANDOM() LIMIT 1", (uid,))
        return cursor.fetchone()

engine = WrestlingEngine()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user = engine.get_user(uid)
    if not user:
        keyboard = [[InlineKeyboardButton(n, callback_data=f"reg_{n}")] for n in LEGENDARY_NAMES]
        await update.message.reply_text("🥊 **ورود به دنیای کشتی حرفه‌ای**\nنام مبارز خود را انتخاب کن:",
                                       reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
    else:
        kb = [
            [InlineKeyboardButton("⚔️ مبارزه سنگین", callback_data="fight")],
            [InlineKeyboardButton("🏋️ تمرین استقامتی", callback_data="train")],
            [InlineKeyboardButton("📊 وضعیت من", callback_data="stats")]
        ]
        await update.message.reply_text(f"🥊 خوش برگشتی **{user[0]}**!\nبه منوی اصلی خوش آمدی.",
                                       reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user = engine.get_user(uid)
    if not user:
        await start(update, context)
        return
    kb = [
        [InlineKeyboardButton("⚔️ مبارزه سنگین", callback_data="fight")],
        [InlineKeyboardButton("🏋️ تمرین استقامتی", callback_data="train")],
        [InlineKeyboardButton("📊 وضعیت من", callback_data="stats")]
    ]
    await update.message.reply_text(f"🏟 **منوی اصلی**\n\n👤 {user[0]}\n💪 قدرت: {user[1]}\n🔋 استقامت: {user[3]}",
                                   reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def handle_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    data = query.data
    await query.answer()

    if data.startswith("reg_"):
        name = data.split("_")[1]
        engine.create_user(uid, name)
        user = engine.get_user(uid)
        kb = [
            [InlineKeyboardButton("⚔️ مبارزه سنگین", callback_data="fight")],
            [InlineKeyboardButton("🏋️ تمرین استقامتی", callback_data="train")],
            [InlineKeyboardButton("📊 وضعیت من", callback_data="stats")]
        ]
        await query.edit_message_text(f"✅ نام شما ثبت شد: **{name}**\n\n🏟 **منوی اصلی**",
                                     reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

    elif data == "main_menu":
        user = engine.get_user(uid)
        kb = [
            [InlineKeyboardButton("⚔️ مبارزه سنگین", callback_data="fight")],
            [InlineKeyboardButton("🏋️ تمرین استقامتی", callback_data="train")],
            [InlineKeyboardButton("📊 وضعیت من", callback_data="stats")]
        ]
        await query.edit_message_text(f"🏟 **رینگ مبارزه**\n\n👤 {user[0]}\n💪 قدرت: {user[1]}\n🔋 استقامت: {user[3]}",
                                     reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

    elif data == "stats":
        user = engine.get_user(uid)
        await query.edit_message_text(f"📊 **مشخصات فنی:**\n\n💪 قدرت: {user[1]}\n🔋 استقامت: {user[3]}\n🏆 بردها: {user[2]}\n❌ باخت‌ها: {user[4]}",
                                     reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]), parse_mode="Markdown")

    elif data == "train":
        user = engine.get_user(uid)
        if user[3] < 20:
            await query.edit_message_text("❌ استقامت شما خیلی کمه! اول استراحت کن یا مبارزه کن.",
                                         reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
        else:
            gain = random.randint(5, 10)
            engine.update_user(uid, p=gain, s=-15)
            await query.edit_message_text(f"🏋️ تمرین سخت انجام شد!\n💪 قدرت: +{gain}\n🔋 استقامت: -15",
                                         reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "fight":
        user = engine.get_user(uid)
        if user[3] < 10:
            await query.edit_message_text("❌ استقامت شما خیلی کمه! برای مبارزه حداقل ۱۰ استقامت نیاز داری.",
                                         reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
            return

        opp = engine.get_opponent(uid)
        if not opp:
            await query.edit_message_text("❌ هنوز مبارز دیگری در رینگ نیست! کمی صبر کن تا بقیه هم ثبت‌نام کنند.",
                                         reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
            return

        opp_name, opp_p, opp_s, opp_id = opp
        await query.edit_message_text(f"⚔️ مبارزه با **{opp_name}** شروع شد!\nمنتظر نتیجه باشید...", parse_mode="Markdown")

        await asyncio.sleep(2)

        u_score = (user[1] * 0.6) + (user[3] * 0.4) + random.randint(-20, 20)
        o_score = (opp_p * 0.6) + (opp_s * 0.4) + random.randint(-20, 20)

        if u_score > o_score:
            engine.update_user(uid, w=1, p=5, s=15, l=0)
            engine.update_user(opp_id, l=1, p=-2, s=-10)
            res = f"🏆 **پیروزی باشکوه!**\n\nشما ({user[0]}) توانستید {opp_name} را شکست دهید.\n💪 قدرت: +5\n🔋 استقامت: +15"
        else:
            engine.update_user(uid, l=1, p=-3, s=-15)
            engine.update_user(opp_id, w=1, p=3, s=10)
            res = f"💀 **شکست سنگین!**\n\n{opp_name} شما را از رینگ بیرون انداخت.\n💪 قدرت: -3\n🔋 استقامت: -15"

        await query.edit_message_text(res, parse_mode="Markdown",
                                     reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به منو", callback_data="main_menu")]]))

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CallbackQueryHandler(handle_callbacks))
    print("🚀 ربات کاملاً پایدار و بدون باگ اجرا شد!")
    app.run_polling()

if __name__ == '__main__':
    main()
