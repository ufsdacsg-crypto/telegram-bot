import logging
import sqlite3
import random
import asyncio
import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "9196232269:AAGVtGJ53z-1OgSJbpu53lQIkwOtB2745RA"
ADMIN_ID = 8099172296
LEGENDARY_NAMES = ["هملز", "شهباز", "سیف", "پدافند", "آریو", "رجب", "گاس", "دونات", "ولاد", "جنت‌خطر"]
LEVEL_COOLDOWN = 300  # ۵ دقیقه

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)


class WrestlingEngine:
    def __init__(self):
        self.db = sqlite3.connect('wrestling_hardcore.db', check_same_thread=False)
        self._init_db()

    def _init_db(self):
        with self.db:
            self.db.execute('''CREATE TABLE IF NOT EXISTS fighters (
                user_id INTEGER PRIMARY KEY, name TEXT, power INTEGER, stamina INTEGER, technique TEXT,
                wins INTEGER, losses INTEGER, level INTEGER, belts INTEGER, gold INTEGER, silver INTEGER,
                bronze INTEGER, last_levelup REAL, xp INTEGER)''')
            cols = [r[1] for r in self.db.execute("PRAGMA table_info(fighters)").fetchall()]
            for col, ddl in [
                ("level", "INTEGER DEFAULT 1"), ("belts", "INTEGER DEFAULT 0"),
                ("gold", "INTEGER DEFAULT 0"), ("silver", "INTEGER DEFAULT 0"),
                ("bronze", "INTEGER DEFAULT 0"), ("last_levelup", "REAL DEFAULT 0"),
                ("xp", "INTEGER DEFAULT 0"),
            ]:
                if col not in cols:
                    self.db.execute(f"ALTER TABLE fighters ADD COLUMN {col} {ddl}")

    def get_fighter(self, uid):
        cur = self.db.execute(
            "SELECT name, power, stamina, technique, wins, losses, level, belts, gold, silver, bronze, last_levelup, xp "
            "FROM fighters WHERE user_id=?", (uid,))
        return cur.fetchone()

    def register_fighter(self, uid, name):
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO fighters (user_id, name, power, stamina, technique, wins, losses, level, belts, gold, silver, bronze, last_levelup, xp) "
                "VALUES (?, ?, 100, 100, 'عادی', 0, 0, 1, 0, 0, 0, 0, 0, 0)", (uid, name))

    def update_fighter(self, uid, p=0, s=0, w=0, l=0, tech=None, belt=0, gold=0, silver=0, bronze=0, level=0, xp=0):
        f = self.get_fighter(uid)
        if not f:
            return
        new_p = max(10, f[1] + p)
        new_s = max(10, min(100, f[2] + s))
        new_w = f[4] + w
        new_l = f[5] + l
        new_tech = tech if tech else f[3]
        new_lvl = f[6] + level
        new_belts = f[7] + belt
        new_gold = f[8] + gold
        new_silver = f[9] + silver
        new_bronze = f[10] + bronze
        new_xp = f[12] + xp
        with self.db:
            self.db.execute(
                "UPDATE fighters SET power=?, stamina=?, technique=?, wins=?, losses=?, level=?, belts=?, gold=?, silver=?, bronze=?, xp=? WHERE user_id=?",
                (new_p, new_s, new_tech, new_w, new_l, new_lvl, new_belts, new_gold, new_silver, new_bronze, new_xp, uid))

    def set_last_levelup(self, uid, ts):
        with self.db:
            self.db.execute("UPDATE fighters SET last_levelup=? WHERE user_id=?", (ts, uid))

    def get_opponent(self, uid):
        cur = self.db.execute(
            "SELECT name, power, stamina, technique, user_id FROM fighters WHERE user_id != ? ORDER BY RANDOM() LIMIT 1", (uid,))
        return cur.fetchone()

    def get_total_stats(self):
        cur = self.db.execute(
            "SELECT COUNT(*), SUM(wins), SUM(losses), SUM(belts), SUM(gold), SUM(silver), SUM(bronze) FROM fighters")
        return cur.fetchone()

    def get_leaderboard(self):
        cur = self.db.execute(
            "SELECT name, level, wins, belts, gold, silver, bronze FROM fighters "
            "ORDER BY (wins*10 + belts*20 + gold*5 + level*3) DESC LIMIT 10")
        return cur.fetchall()


engine = WrestlingEngine()


def main_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤼 مبارزه در تشک (۳ راند)", callback_data="pre_fight")],
        [InlineKeyboardButton("🏋️ تمرینات کشتی", callback_data="train_menu")],
        [InlineKeyboardButton("⬆️ لول‌آپ (هر ۵ دقیقه)", callback_data="levelup")],
        [InlineKeyboardButton("📋 گزارش جامع و افتخارات", callback_data="stats")],
        [InlineKeyboardButton("🏅 جدول رده‌بندی فدراسیون", callback_data="leaderboard")],
        [InlineKeyboardButton("⚡ سبک کشتی", callback_data="styles")],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    f = engine.get_fighter(uid)
    if not f:
        keyboard = [[InlineKeyboardButton(n, callback_data=f"select_{n}")] for n in LEGENDARY_NAMES]
        await update.message.reply_text(
            "🔥 **به لیگ حرفه‌ای کشتی خوش آمدید!** 🔥\n\nنام کشتی‌گیر خود را انتخاب کنید:",
            reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
    else:
        await show_main_menu(update, context, uid)


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, uid: int):
    f = engine.get_fighter(uid)
    text = (
        f"🏟 **سالن اصلی فدراسیون کشتی**\n\n"
        f"👤 کشتی‌گیر: **{f[0]}**\n"
        f"⭐ لول: `{f[6]}` | XP: `{f[12]}`\n"
        f"💪 قدرت: `{f[1]}` | 🔋 استقامت: `{f[2]}`\n"
        f"🥋 سبک: *{f[3]}*\n"
        f"🏆 برد/باخت: {f[4]} / {f[5]}\n"
        f"👑 کمربند: {f[7]} | 🥇 {f[8]} | 🥈 {f[9]} | 🥉 {f[10]}"
    )
    kb = main_menu_kb()
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=kb, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=kb, parse_mode="Markdown")


async def handle_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = query.from_user.id
    data = query.data
    await query.answer()

    if data.startswith("select_"):
        name = data.split("_", 1)[1]
        engine.register_fighter(uid, name)
        await query.edit_message_text(f"✅ قرارداد امضا شد، **{name}**!\nوارد تشک می‌شوید...", parse_mode="Markdown")
        await asyncio.sleep(1)
        await show_main_menu(update, context, uid)

    elif data == "main_menu":
        await show_main_menu(update, context, uid)

    elif data == "stats":
        f = engine.get_fighter(uid)
        tf, tw, tl, tb, tg, ts, tbr = engine.get_total_stats()
        total = f[4] + f[5]
        win_rate = int(f[4] / total * 100) if total > 0 else 0
        text = (
            f"📋 **گزارش جامع کشتی‌گیر:**\n\n"
            f"👤 نام: `{f[0]}`\n⭐ لول: `{f[6]}` | XP: `{f[12]}`\n"
            f"💪 قدرت: `{f[1]}` | 🔋 استقامت: `{f[2]}`\n🥋 سبک: *{f[3]}*\n"
            f"📊 برد: `{f[4]}` | باخت: `{f[5]}` | درصد پیروزی: `{win_rate}%`\n"
            f"👑 کمربند: `{f[7]}`\n🥇 `{f[8]}` | 🥈 `{f[9]}` | 🥉 `{f[10]}`\n\n"
            f"🌐 **آمار کلی فدراسیون کشتی:**\n"
            f"👥 کشتی‌گیران: `{tf or 0}`\n⚔️ کل مبارزات: `{(tw or 0) + (tl or 0)}`\n"
            f"👑 کل کمربندها: `{tb or 0}`\n"
            f"🥇 طلا: `{tg or 0}` | 🥈 نقره: `{ts or 0}` | 🥉 برنز: `{tbr or 0}`"
        )
        await query.edit_message_text(text, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "leaderboard":
        rows = engine.get_leaderboard()
        if not rows:
            text = "🏅 هنوز هیچ کشتی‌گیری ثبت نشده."
        else:
            text = "🏅 **جدول رده‌بندی فدراسیون کشتی:**\n\n"
            for i, r in enumerate(rows, 1):
                text += f"{i}. **{r[0]}** — لول {r[1]} | برد {r[2]} | 👑{r[3]} 🥇{r[4]} 🥈{r[5]} 🥉{r[6]}\n"
        await query.edit_message_text(text, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "styles":
        kb = [
            [InlineKeyboardButton("🥊 کشتی قدرتی (Powerhouse)", callback_data="style_Powerhouse")],
            [InlineKeyboardButton("🐍 کشتی فنی (Technical)", callback_data="style_Technical")],
            [InlineKeyboardButton("💥 کشتی خیابانی (StreetFight)", callback_data="style_StreetFight")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]
        ]
        await query.edit_message_text("⚡ سبک کشتی خود را انتخاب کنید:", reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("style_"):
        style_name = data.split("_", 1)[1]
        engine.update_fighter(uid, tech=style_name)
        await query.edit_message_text(f"✅ سبک کشتی شما به **{style_name}** تغییر یافت!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "train_menu":
        kb = [
            [InlineKeyboardButton("🏋️ تمرین قدرتی (قدرت +)", callback_data="train_power")],
            [InlineKeyboardButton("🧘 تمرین استقامتی (استقامت +)", callback_data="train_stamina")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]
        ]
        await query.edit_message_text("💪 کدام تمرین کشتی را انجام می‌دهید؟", reply_markup=InlineKeyboardMarkup(kb))

    elif data == "train_power":
        f = engine.get_fighter(uid)
        if f[2] < 25:
            await query.edit_message_text("❌ استقامت برای تمرین کافی نیست! اول استراحت کنید.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
        else:
            gain = random.randint(4, 9)
            engine.update_fighter(uid, p=gain, s=-25, xp=5)
            await query.edit_message_text(f"🏋️ تمرین قدرتی انجام شد!\n💪 قدرت: +{gain}\n🔋 استقامت: -25\n✨ XP: +5",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "train_stamina":
        engine.update_fighter(uid, s=30, p=-2, xp=3)
        await query.edit_message_text("🧘 تمرین استقامتی انجام شد!\n🔋 استقامت: +30\n💪 قدرت: -2\n✨ XP: +3",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "levelup":
        f = engine.get_fighter(uid)
        now = time.time()
        remaining = LEVEL_COOLDOWN - (now - (f[11] or 0))
        if remaining > 0:
            m, s = divmod(int(remaining), 60)
            await query.edit_message_text(f"⏳ برای لول‌آپ بعدی {m} دقیقه و {s} ثانیه صبر کنید.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
        else:
            p_gain = random.randint(5, 10)
            s_gain = random.randint(5, 10)
            engine.update_fighter(uid, p=p_gain, s=s_gain, level=1, xp=20)
            engine.set_last_levelup(uid, now)
            await query.edit_message_text(
                f"⬆️ **لول‌آپ!**\n⭐ لول: +1\n💪 قدرت: +{p_gain}\n🔋 استقامت: +{s_gain}\n✨ XP: +20\n⏳ لول‌آپ بعدی: ۵ دقیقه دیگر",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))

    elif data == "pre_fight":
        f = engine.get_fighter(uid)
        if f[2] < 20:
            await query.edit_message_text("❌ استقامت زیر ۲۰ است؛ اجازه ورود به تشک ندارید.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
            return
        opp = engine.get_opponent(uid)
        if not opp:
            await query.edit_message_text("❌ حریفی در تشک نیست! منتظر بمانید.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
            return
        opp_name, opp_p, opp_s, opp_tech, opp_id = opp
        context.user_data['opp'] = opp
        context.user_data['round'] = 1
        context.user_data['u_pts'] = 0
        context.user_data['o_pts'] = 0
        context.user_data['log'] = []
        await query.edit_message_text(
            f"🚨 **مبارزه کشتی آغاز شد!**\n\n`{f[0]}` در برابر `{opp_name}`\n\n🔔 **راند ۱ از ۳** — حرکت خود را انتخاب کنید:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔒 قفل و گرفتن", callback_data="move_lock")],
                [InlineKeyboardButton("🌀 پرتاب سنگین", callback_data="move_throw")],
                [InlineKeyboardButton("🐍 فن فنی", callback_data="move_tech")],
            ]))

    elif data.startswith("move_"):
        move = data.split("_", 1)[1]
        f = engine.get_fighter(uid)
        opp = context.user_data.get('opp')
        if not opp:
            await query.edit_message_text("❌ مبارزه‌ای فعال نیست.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]]))
            return
        opp_name, opp_p, opp_s, opp_tech, opp_id = opp
        rnd = context.user_data.get('round', 1)

        move_bonus = {"lock": 8, "throw": 12, "tech": 10}.get(move, 8)
        u_roll = f[1] * 0.5 + f[2] * 0.3 + move_bonus + random.randint(-10, 20)
        o_roll = opp_p * 0.5 + opp_s * 0.3 + random.randint(-10, 20)
        if u_roll >= o_roll:
            context.user_data['u_pts'] += 1
            log = f"🔔 راند {rnd}: ✅ امتیاز برای `{f[0]}` (حرکت {move})"
        else:
            context.user_data['o_pts'] += 1
            log = f"🔔 راند {rnd}: ❌ امتیاز برای `{opp_name}`"
        context.user_data['log'].append(log)

        if rnd < 3:
            context.user_data['round'] = rnd + 1
            await query.edit_message_text(
                "\n".join(context.user_data['log']) + f"\n\n🔔 **راند {rnd + 1} از ۳** — حرکت بعدی:",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔒 قفل و گرفتن", callback_data="move_lock")],
                    [InlineKeyboardButton("🌀 پرتاب سنگین", callback_data="move_throw")],
                    [InlineKeyboardButton("🐍 فن فنی", callback_data="move_tech")],
                ]))
            return

        u_pts = context.user_data['u_pts']
        o_pts = context.user_data['o_pts']
        log_text = "\n".join(context.user_data['log'])
        if u_pts > o_pts:
            engine.update_fighter(uid, w=1, p=6, s=-20, belt=1, gold=1, xp=30)
            engine.update_fighter(opp_id, l=1, p=-3, s=-25, silver=1)
            res = (f"🏆 **پیروزی در تشک!**\n\n{log_text}\n\n"
                   f"📊 نتیجه: `{u_pts}` - `{o_pts}`\n"
                   f"🔥 برنده: `{f[0]}` | 💀 مغلوب: `{opp_name}`\n"
                   f"💪 قدرت: +6 | 🔋 استقامت: -20\n👑 کمربند طلایی + 🥇 مدال طلا + ✨ XP 30")
        else:
            engine.update_fighter(uid, l=1, p=-4, s=-30, silver=1, xp=10)
            engine.update_fighter(opp_id, w=1, p=4, s=-10, belt=1, gold=1)
            res = (f"💀 **شکست در تشک!**\n\n{log_text}\n\n"
                   f"📊 نتیجه: `{u_pts}` - `{o_pts}`\n"
                   f"🔥 برنده: `{opp_name}` | 🥀 مغلوب: `{f[0]}`\n"
                   f"💪 قدرت: -4 | 🔋 استقامت: -30\n🥈 مدال نقره + ✨ XP 10")
        context.user_data.clear()
        await query.edit_message_text(res, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به سالن", callback_data="main_menu")]]))


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 اهدای کمربند به خودم", callback_data="admin_belt")],
        [InlineKeyboardButton("🔄 ریست کامل دیتابیس", callback_data="admin_reset")],
    ])
    await update.message.reply_text("👑 **پنل ادمین فدراسیون کشتی:**", reply_markup=kb, parse_mode="Markdown")


async def admin_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("دسترسی ندارید!", show_alert=True)
        return
    await query.answer()
    if query.data == "admin_belt":
        engine.update_fighter(query.from_user.id, belt=1, gold=1)
        await query.edit_message_text("🎁 کمربند طلایی و مدال طلا به شما اهدا شد!")
    elif query.data == "admin_reset":
        with engine.db:
            engine.db.execute("DELETE FROM fighters")
        await query.edit_message_text("🔄 دیتابیس به‌طور کامل ریست شد!")


def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", start))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CallbackQueryHandler(admin_callbacks, pattern="^admin_"))
    app.add_handler(CallbackQueryHandler(handle_callbacks))
    print("🤼 موتور کشتی حرفه‌ای (۳ راند + لول‌آپ + رده‌بندی) فعال شد!")
    app.run_polling()


if __name__ == '__main__':
    main()
