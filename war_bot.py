import sqlite3, random, asyncio, datetime, os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "9045460292:AAHZGFjmMkuJtusUjKCgTLZK7Fu2So6w8fo"

class WarDB:
    def __init__(self):
        if os.path.exists('war.db'): os.remove('war.db')
        self.conn = sqlite3.connect('war.db', check_same_thread=False)
        self.cur = self.conn.cursor()
        self.cur.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT, country TEXT, money INT, diamonds INT, 
            oil INT, iron INT, gold INT, food INT, uranium INT, enriched_u INT,
            lvl INT, defense_lvl INT, ground_army INT, created_at TEXT, last_attack TEXT,
            is_sanctioned INT, sanction_expire TEXT)""")
        self.cur.execute("""CREATE TABLE IF NOT EXISTS military (
            id INTEGER PRIMARY KEY, 
            m_short INT DEFAULT 0, m_balistic INT DEFAULT 0, m_hypersonic INT DEFAULT 0, 
            drone INT DEFAULT 0, jet INT DEFAULT 0, defense INT DEFAULT 0)""")
        self.conn.commit()

    def get_user(self, uid):
        self.cur.execute("SELECT * FROM users WHERE id=?", (uid,))
        u = self.cur.fetchone()
        self.cur.execute("SELECT * FROM military WHERE id=?", (uid,))
        m = self.cur.fetchone()
        return u, m

    def get_all_users(self):
        self.cur.execute("SELECT id, name, country FROM users")
        return self.cur.fetchall()

    def is_country_taken(self, country_name):
        self.cur.execute("SELECT id FROM users WHERE country=?", (country_name,))
        return self.cur.fetchone() is not None

    def reg(self, uid, name, country):
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cur.execute("INSERT OR REPLACE INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                         (uid, name, country, 10000000, 500, 50000, 30000, 20000, 15000, 5000, 1000, 1, 5, 100, date_str, "1970-01-01 00:00:00", 0, "1970-01-01 00:00:00"))
        self.cur.execute("INSERT OR REPLACE INTO military VALUES (?,?,?,?,?,?,?)", (uid, 10, 5, 2, 8, 3, 5))
        self.conn.commit()

    def check_sanction(self, uid):
        self.cur.execute("SELECT is_sanctioned, sanction_expire FROM users WHERE id=?", (uid,))
        res = self.cur.fetchone()
        if res and res[0] == 1:
            try:
                expire = datetime.datetime.strptime(res[1], "%Y-%m-%d %H:%M:%S")
                if datetime.datetime.now() > expire:
                    self.cur.execute("UPDATE users SET is_sanctioned=0 WHERE id=?", (uid,))
                    self.conn.commit()
                    return False
                return True
            except: return False
        return False

    def apply_sanction(self, target_id, hours=24):
        expire = datetime.datetime.now() + datetime.timedelta(hours=hours)
        expire_str = expire.strftime("%Y-%m-%d %H:%M:%S")
        self.cur.execute("UPDATE users SET is_sanctioned=1, sanction_expire=? WHERE id=?", (expire_str, target_id))
        self.conn.commit()

    def update_inv(self, uid, col, amount):
        self.cur.execute(f"UPDATE military SET {col} = {col} + ? WHERE id = ?", (amount, uid))
        self.conn.commit()

    def spend_money(self, uid, amount):
        self.cur.execute("UPDATE users SET money = money - ? WHERE id = ? AND money >= ?", (amount, uid, amount))
        if self.cur.rowcount > 0:
            self.conn.commit()
            return True
        return False

db = WarDB()
SHOP_ITEMS = {
    "🚀 موشک کروز": {"price": 500000, "col": "m_short", "time": 40, "type": "missile"},
    "🌠 موشک بالستیک": {"price": 1500000, "col": "m_balistic", "time": 70, "type": "missile"},
    "⚡ موشک هایپرسونیک": {"price": 3000000, "col": "m_hypersonic", "time": 100, "type": "missile"},
    "🛸 پهپاد انتحاری": {"price": 800000, "col": "drone", "time": 40, "type": "missile"},
    "✈️ جنگنده": {"price": 2500000, "col": "jet", "time": 80, "type": "jet"}
}

MAIN_MENU = ReplyKeyboardMarkup([
    [KeyboardButton("💰 خزانه"), KeyboardButton("🛒 فروشگاه")],
    [KeyboardButton("⚔️ حمله (PvP)"), KeyboardButton("🤝 تجارت (Trade)")],
    [KeyboardButton("🛡️ پدافند"), KeyboardButton("📦 انبار")],
    [KeyboardButton("🚫 تحریم (Sanction)"), KeyboardButton("⚙️ تنظیمات")]
], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    u, _ = db.get_user(uid)
    if not u:
        available = [c for c in ["🇩🇪 آلمان", "🇷🇺 شوروی", "🇺🇸 آمریکا", "🇬🇧 بریتانیا", "🇫🇷 فرانسه", "🇯🇵 ژاپن"] if not db.is_country_taken(c)]
        if not available:
            await update.message.reply_text("⚠️ تمامی کشورها اشغال شده‌اند!")
            return
        buttons = [[InlineKeyboardButton(c, callback_data=f"sel_{c}")] for c in available]
        await update.message.reply_text("🌍 **کشور خود را برای شروع جنگ انتخاب کنید:**", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")
    else:
        await send_dashboard(update, context, uid)

async def send_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE, uid: int):
    u, m = db.get_user(uid)
    if not u: return
    status = "🔴 [تحریم سنگین اقتصادی]" if db.check_sanction(uid) else "🟢 [آزاد و قدرتمند]"
    txt = (f"🌍 **امپراتوری: {u[2]}** | فرمانده: `{u[1]}`\n"
           f"📊 وضعیت: {status}\n"
           f"💵 پول: `{u[3]:,}` $ | 💎 الماس: `{u[4]:,}`\n"
           f"━━━━━━━━━━━━━━━━━━━\n"
           f"🚀 کروز: `{m[1]}` | 🌠 بالستیک: `{m[2]}` | ⚡ هایپرسونیک: `{m[3]}`\n"
           f"🛸 پهپاد: `{m[4]}` | ✈️ جنگنده: `{m[5]}` | 🛡️ پدافند: `{m[6]}`\n")
    if update.message: await update.message.reply_text(txt, parse_mode="Markdown", reply_markup=MAIN_MENU)
    elif update.callback_query: await update.callback_query.message.reply_text(txt, parse_mode="Markdown", reply_markup=MAIN_MENU)

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    name = q.from_user.first_name or "فرمانده"
    data = q.data

    if data == "back_to_main":
        await send_dashboard(update, context, uid)
        
    elif data.startswith("sel_"):
        country = data.replace("sel_", "")
        if db.is_country_taken(country):
            await q.message.reply_text("❌ این کشور قبلاً توسط بازیکن دیگری انتخاب شده است!")
            return
        db.reg(uid, name, country)
        await q.message.reply_text(f"✅ امپراتوری `{country}` با موفقیت برای شما ثبت شد!", parse_mode="Markdown")
        await send_dashboard(update, context, uid)

    elif data.startswith("buy_"):
        if db.check_sanction(uid):
            await q.message.reply_text("🚨 **خطای تحریم!** امکان خرید از فروشگاه جهانی وجود ندارد.")
            return
        col = data.replace("buy_", "")
        item = next((v for v in SHOP_ITEMS.values() if v['col'] == col), None)
        if item and db.spend_money(uid, item['price']):
            db.update_inv(uid, col, 1)
            await q.message.reply_text(f"✅ خرید با موفقیت انجام شد و به انبار اضافه گردید!")
            await send_dashboard(update, context, uid)
        else:
            await q.message.reply_text("❌ موجودی خزانه کافی نیست!")

    elif data.startswith("atk_target_"):
        target_id = int(data.replace("atk_target_", ""))
        context.user_data['target_id'] = target_id
        u, m = db.get_user(uid)
        btns = [
            [InlineKeyboardButton(f"🚀 کروز ({m[1]})", callback_data="weapon_m_short"), InlineKeyboardButton(f"🌠 بالستیک ({m[2]})", callback_data="weapon_m_balistic")],
            [InlineKeyboardButton(f"⚡ هایپرسونیک ({m[3]})", callback_data="weapon_m_hypersonic"), InlineKeyboardButton(f"🛸 پهپاد ({m[4]})", callback_data="weapon_drone")],
            [InlineKeyboardButton(f"✈️ جنگنده ({m[5]})", callback_data="weapon_jet")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_main")]
        ]
        await q.message.reply_text("🎯 سلاح خود را برای حمله انتخاب کنید:", reply_markup=InlineKeyboardMarkup(btns))

    elif data.startswith("weapon_"):
        weapon_col = data.replace("weapon_", "")
        target_id = context.user_data.get('target_id')
        u, m = db.get_user(uid)
        u_target, m_target = db.get_user(target_id)
        
        w_name = next((k for k, v in SHOP_ITEMS.items() if v['col'] == weapon_col), "سلاح")
        w_time = next((v['time'] for k, v in SHOP_ITEMS.items() if v['col'] == weapon_col), 40)
        
        w_idx = {"m_short":1, "m_balistic":2, "m_hypersonic":3, "drone":4, "jet":5}[weapon_col]
        if m[w_idx] < 1:
            await q.message.reply_text("❌ از این سلاح در انبار خود ندارید!")
            return
        
        db.update_inv(uid, weapon_col, -1)
        await q.message.reply_text(f"🚀 عملیات شلیک آغاز شد. در حال رهگیری...")

        try:
            defense_markup = InlineKeyboardMarkup([
                [InlineKeyboardButton("🛡️ رفتن به پناهگاه", callback_data="shelter_done")],
                [InlineKeyboardButton("⚡ فعال‌سازی پدافند", callback_data="defense_done")]
            ])
            await context.bot.send_message(target_id, f"🚨 **هشدار حمله موشکی/هوایی!**\nمهاجم: `{u[1]}`\nسلاح: {w_name}\nسریعاً پناه بگیرید:", parse_mode="Markdown", reply_markup=defense_markup)
        except: pass

        await asyncio.sleep(w_time)
        
        damage_pct = round(random.uniform(65.0, 92.5), 1)
        money_loss = int(150000 * (damage_pct / 100))
        intercepted = random.randint(0, m_target[6])

        report = (f"🚨 **گزارش دفاع موشکی / هوایی**\n\n"
                  f"نوع حمله: {w_name}\n"
                  f"حمله‌کننده: `{u[1]}`\n\n"
                  f"• درصد تخریب: {damage_pct}%\n"
                  f"• غرامت از دست رفته: -{money_loss:,} 💵\n"
                  f"🎯 رهگیری پدافند: {intercepted} موشک دفع شد\n\n"
                  f"📌 **نتایج اصابت به اهداف:**\n"
                  f"• نیروگاه هسته‌ای: آسیب دید ⚠️\n"
                  f"• معدن طلا و نفت: تخریب شد 💥\n\n"
                  f"🛡️ **𝗪𝗼𝗿𝗹𝗱 𝗪𝗮𝗿 | جنگ جهانی**")

        db.spend_money(target_id, money_loss)
        db.cur.execute("UPDATE users SET money = money + ? WHERE id = ?", (money_loss, uid))
        db.conn.commit()
        
        await q.message.reply_text(f"💥 حمله موفقیت‌آمیز بود!\nغرامت دریافتی: `+{money_loss:,} $`", parse_mode="Markdown")
        try: await context.bot.send_message(target_id, report, parse_mode="Markdown")
        except: pass

    elif data in ["shelter_done", "defense_done"]:
        await q.message.reply_text("🛡️ پناهگاه و سیستم دفاعی با موفقیت فعال شد!")

    elif data.startswith("sanction_target_"):
        tid = int(data.replace("sanction_target_", ""))
        db.apply_sanction(tid, 24)
        await q.message.reply_text("🚫 تحریم اقتصادی ۲۴ ساعته با موفقیت اعمال شد!")

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text
    u, m = db.get_user(uid)
    if not u:
        await update.message.reply_text("لطفاً ابتدا دستور /start را ارسال کنید.")
        return

    if text == "💰 خزانه" or text == "📦 انبار":
        await send_dashboard(update, context, uid)
        
    elif text == "🛒 فروشگاه":
        if db.check_sanction(uid):
            await update.message.reply_text("❌ حساب شما تحریم است و امکان خرید ندارید!")
            return
        btns = []
        for k, v in SHOP_ITEMS.items():
            btns.append([InlineKeyboardButton(f"{k} — {v['price']:,} $", callback_data=f"buy_{v['col']}")])
        btns.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_main")])
        await update.message.reply_text("🛒 **فروشگاه تجهیزات جنگی:**", reply_markup=InlineKeyboardMarkup(btns), parse_mode="Markdown")

    elif text == "⚔️ حمله (PvP)":
        all_users = db.get_all_users()
        btns = [[InlineKeyboardButton(f"🎯 {tname} ({tcountry})", callback_data=f"atk_target_{tuid}")] for tuid, tname, tcountry in all_users if tuid != uid]
        if not btns:
            await update.message.reply_text("⚠️ هیچ بازیکن دیگری در بازی حضور ندارد!")
            return
        btns.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_main")])
        await update.message.reply_text("⚔️ **انتخاب هدف برای حمله:**", reply_markup=InlineKeyboardMarkup(btns), parse_mode="Markdown")

    elif text == "🛡️ پدافند":
        await update.message.reply_text(f"🛡️ **وضعیت پدافند امپراتوری:**\nسطح پدافند: `{m[6]}`\nآماده برای رهگیری موشک‌های دشمن.", reply_markup=MAIN_MENU)

    elif text == "🚫 تحریم (Sanction)":
        all_users = db.get_all_users()
        btns = [[InlineKeyboardButton(f"🚫 تحریم {tname} ({tcountry})", callback_data=f"sanction_target_{tuid}")] for tuid, tname, tcountry in all_users if tuid != uid]
        if not btns:
            await update.message.reply_text("⚠️ بازیکنی برای تحریم وجود ندارد!")
            return
        btns.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_main")])
        await update.message.reply_text("🚫 **اتاق فرمان تحریم:**", reply_markup=InlineKeyboardMarkup(btns), parse_mode="Markdown")

    elif text == "⚙️ تنظیمات":
        await update.message.reply_text("⚙️ تنظیمات پیشرفته امپراتوری فعال است.", reply_markup=MAIN_MENU)

    else:
        await update.message.reply_text("❌ کلمه نامعتبر است! از منوی زیر استفاده کنید.", reply_markup=MAIN_MENU)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
    print("🚀 War Bot Fix Running...")
    app.run_polling()

if __name__ == '__main__':
    main()
