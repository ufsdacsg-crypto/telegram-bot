import logging
import asyncio
import random
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

# --- CONFIGURATION ---
TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
ADMIN_ID = 8099172296

# --- STYLES ---
S = {
    "header": "╔════════════════════════════════════╗\n",
    "footer": "╚════════════════════════════════════╝",
    "war_title": "⚔️ 𝕿𝖍𝖊 𝕭𝖆𝖙𝖙𝖑𝖊 𝕽𝖊𝖕𝖔𝖗𝖙 ⚔️",
    "market_title": "🛒 𝓦𝓪𝓻 𝓜𝓪𝓻𝓴𝓮𝓽 🛒",
    "econ_title": "💰 𝓘𝓶𝓹𝓮𝓻𝓲𝓪𝓵 𝓔𝓬𝓸𝓷𝓸𝓶𝔂 💰",
    "sep": "──────────────────────────────"
}

WAR_IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/9/9b/Battle_of_Austerlitz_by_Francois_Gerard.jpg"

COUNTRIES = {
    "🇫🇷 France": {"leader": "Napoleon", "treasury": 15000, "units": [20000, 5000, 1000, 50], "farms": 45, "factories": 25, "pop": 150000, "stability": 85, "welfare": 80},
    "🇬🇧 Great Britain": {"leader": "George III", "treasury": 25000, "units": [15000, 3000, 2000, 40], "farms": 30, "factories": 45, "pop": 110000, "stability": 95, "welfare": 90},
    "🇷🇺 Russian Empire": {"leader": "Alexander I", "treasury": 20000, "units": [50000, 10000, 800, 10], "farms": 80, "factories": 10, "pop": 400000, "stability": 75, "welfare": 65},
    "🇮🇷 Qajar Iran": {"leader": "Fath-Ali Shah", "treasury": 11000, "units": [15000, 12000, 400, 5], "farms": 70, "factories": 5, "pop": 80000, "stability": 80, "welfare": 70},
    "🇹🇷 Ottoman Empire": {"leader": "Selim III", "treasury": 13000, "units": [25000, 8000, 1100, 20], "farms": 60, "factories": 12, "pop": 200000, "stability": 75, "welfare": 68},
    "🇨🇳 Qing China": {"leader": "Jiaqing", "treasury": 40000, "units": [100000, 20000, 500, 0], "farms": 150, "factories": 30, "pop": 350000000, "stability": 90, "welfare": 85},
    "🇯🇵 Japan": {"leader": "Tokugawa Ienari", "treasury": 15000, "units": [10000, 2000, 100, 0], "farms": 40, "factories": 5, "pop": 30000000, "stability": 92, "welfare": 88},
}

user_data = {} 
player_countries = {}
game_news = ["🌍 دنیای ۱۸۰۵ در آستانه تحولات بزرگ نظامی و اقتصادی قرار گرفت..."]

def calculate_combat_power(units):
    return (units[0] * 1) + (units[1] * 3) + (units[2] * 8) + (units[3] * 25)

class GrandStrategyBot:
    def __init__(self, app):
        self.app = app

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id in user_data:
            await update.message.reply_text("👑 خوش آمدید فرمانروا!\nدستور /menu را بزنید.", parse_mode=ParseMode.MARKDOWN)
        else:
            kb = [[InlineKeyboardButton("🌍 انتخاب امپراتوری", callback_data="select_country")]]
            text = f"{S['header']}⚔️ **𝓔𝓶𝓹𝓲𝓻𝓮 𝓸𝓯 𝓖𝓵𝓸𝓻𝔂 𝟏𝟖𝟎𝟓** ⚔️\n{S['footer']}"
            await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

    async def menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id not in user_data:
            await update.message.reply_text("❌ ابتدا /start را بزنید.")
            return
        my_country = user_data[user_id]["country"]
        kb = [
            [InlineKeyboardButton("📊 وضعیت امپراتوری", callback_data="m_status"), InlineKeyboardButton("💰 اقتصاد و معیشت", callback_data="m_econ")],
            [InlineKeyboardButton("🛒 بازار جنگی", callback_data="m_market"), InlineKeyboardButton("⚔️ راهنمای حمله", callback_data="m_attack_help")],
            [InlineKeyboardButton("🤝 دیپلماسی", callback_data="m_dip"), InlineKeyboardButton("📜 اخبار جهانی", callback_data="m_news")],
            [InlineKeyboardButton("⏳ پایان نوبت", callback_data="m_next_turn")]
        ]
        text = f"{S['header']}🏰 **مرکز فرماندهی: {my_country}**\n{S['footer']}"
        if update.callback_query:
            await update.callback_query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

    async def attack_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id not in user_data:
            await update.message.reply_text("❌ ابتدا با /start امپراتوری خود را انتخاب کنید.")
            return
        
        if not update.message.reply_to_message:
            await update.message.reply_text("❌ برای حمله به یک بازیکن، باید روی پیام او **ریپلای (Reply)** کنید و دستور `/attack` را بفرستید!")
            return

        last_attack = user_data[user_id].get("last_attack")
        if last_attack and datetime.now() < last_attack + timedelta(minutes=10):
            wait_mins = int((last_attack + timedelta(minutes=10) - datetime.now()).total_seconds() // 60)
            await update.message.reply_text(f"⏳ فرمانروا، ارتش شما خسته است! باید `{wait_mins}` دقیقه دیگر صبر کنید.")
            return

        target_user_id = update.message.reply_to_message.from_user.id
        target_country = None
        for c_name, p_id in player_countries.items():
            if p_id == target_user_id:
                target_country = c_name
                break
        
        if not target_country:
            await update.message.reply_text("❌ این کاربر هیچ امپراتوری فعالی برای جنگ ندارد!")
            return

        my_country = user_data[user_id]["country"]
        if my_country == target_country:
            await update.message.reply_text("❌ نمی‌توانید به کشور خودتان حمله کنید!")
            return

        user_data[user_id]["last_attack"] = datetime.now()

        await update.message.reply_photo(
            photo=WAR_IMAGE_URL,
            caption=f"🔥 **فرمان جنگ صادر شد!**\n\nارتش مقتدر `{my_country}` به سوی مواضع `{target_country}` گسیل شد.\n\n⏳ **نیروهای شما ۶۰ ثانیه دیگر به خط مقدم می‌رسند...**",
            parse_mode=ParseMode.MARKDOWN
        )

        context.job_queue.run_once(self.resolve_battle, 60, data={
            "chat_id": update.effective_chat.id,
            "attacker": my_country,
            "defender": target_country
        })

    async def resolve_battle(self, context: ContextTypes.DEFAULT_TYPE):
        job_data = context.job.data
        chat_id = job_data["chat_id"]
        my_country = job_data["attacker"]
        target = job_data["defender"]

        my_power = calculate_combat_power(COUNTRIES[my_country]["units"])
        target_power = calculate_combat_power(COUNTRIES[target]["units"])

        inf_lost = random.randint(300, 1000)
        cav_lost = random.randint(50, 200)
        art_lost = random.randint(5, 30)
        loot = random.randint(5000, 15000)

        COUNTRIES[my_country]["treasury"] += loot
        COUNTRIES[my_country]["units"][0] = max(0, COUNTRIES[my_country]["units"][0] - inf_lost)
        COUNTRIES[my_country]["units"][1] = max(0, COUNTRIES[my_country]["units"][1] - cav_lost)

        report = (
            f"{S['header']}⚔️ **گزارش رسمی میدان جنگ (۱۸۰۵)** ⚔️\n"
            f"{S['sep']}\n"
            f"🎯 مهاجم: `{my_country}` (قدرت: {my_power:,})\n"
            f"🛡 مدافع: `{target}` (قدرت: {target_power:,})\n"
            f"──────────────────────────────\n"
            f"📜 نتیجه نبرد: **پیروزی کوبنده امپراتوری!**\n"
            f"📉 تلفات پیاده‌نظام: `-{inf_lost:,}` نفر\n"
            f"📉 تلفات سواره‌نظام: `-{cav_lost:,}` سوار\n"
            f"💥 ادوات از دست رفته: `{art_lost}` توپ جنگی\n"
            f"💰 غنایم جنگی تصاحب شده: `+{loot:,}` سکه طلا\n"
            f"{S['sep']}\n"
            f"🎖 وضعیت جبهه‌ها: آرامش پس از توفان...\n"
            f"{S['footer']}"
        )

        game_news.append(f"⚡️ نبرد خونین قرن! {my_country} مواضع {target} را درهم کوبید و غنایم بزرگی به چنگ آورد.")

        await context.bot.send_message(chat_id=chat_id, text=report, parse_mode=ParseMode.MARKDOWN)

    async def handle_callbacks(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        user_id = query.from_user.id
        data = query.data
        await query.answer()

        if data == "select_country":
            kb = []
            for c_name in COUNTRIES.keys():
                if c_name not in player_countries:
                    kb.append([InlineKeyboardButton(c_name, callback_data=f"join_{c_name}")])
            kb.append([InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")])
            await query.message.edit_text("🌍 **یک امپراتوری برگزینید:**", reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

        elif data.startswith("join_"):
            c_name = data.split("_")[1]
            user_data[user_id] = {"country": c_name}
            player_countries[c_name] = user_id
            await query.message.edit_text(f"👑 مبارک است! شما فرمانروای **{c_name}** شدید.\nحالا دستور /menu را بزنید.", parse_mode=ParseMode.MARKDOWN)

        elif data == "m_status":
            c_name = user_data[user_id]["country"]
            c = COUNTRIES[c_name]
            power = calculate_combat_power(c["units"])
            text = (f"{S['header']}📊 **وضعیت کلان {c_name}**\n{S['sep']}\n"
                    f"👤 رهبر: `{c['leader']}`\n"
                    f"⚔️ **قدرت جنگ‌آوری کل:** `{power:,}` امتیاز\n"
                    f"💂 پیاده‌نظام: `{c['units'][0]:,}`\n"
                    f"🏇 سواره‌نظام: `{c['units'][1]:,}`\n"
                    f"💣 توپخانه: `{c['units'][2]:,}`\n"
                    f"🚜 تجهیزات سنگین: `{c['units'][3]:,}`\n"
                    f"⚖️ ثبات سیاسی: `{c['stability']}%`\n"
                    f"{S['sep']}\n{S['footer']}")
            kb = [[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

        elif data == "m_econ":
            c_name = user_data[user_id]["country"]
            c = COUNTRIES[c_name]
            text = (f"{S['header']}{S['econ_title']}\n{S['sep']}\n"
                    f"💰 موجودی خزانه: `{c['treasury']:,}` سکه\n"
                    f"🌾 مزارع کشاورزی: `{c['farms']}`\n"
                    f"🏭 کارخانه‌ها: `{c['factories']}`\n"
                    f"🌾 **معیشت و رفاه عمومی:** `{c['welfare']}%`\n"
                    f"👥 جمعیت کل: `{c['pop']:,}`\n"
                    f"{S['sep']}\n{S['footer']}")
            kb = [[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

        elif data == "m_market":
            kb = [
                [InlineKeyboardButton("💂 خرید ۵۰۰ پیاده‌نظام (۵,۰۰۰)", callback_data="buy_0")],
                [InlineKeyboardButton("🏇 خرید ۲۰۰ سواره‌نظام (۶,۰۰۰)", callback_data="buy_1")],
                [InlineKeyboardButton("💣 خرید ۵۰ توپخانه (۵,۰۰۰)", callback_data="buy_2")],
                [InlineKeyboardButton("🚜 خرید ۱۰ تجهیزات سنگین (۵,۰۰۰)", callback_data="buy_3")],
                [InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]
            ]
            text = f"{S['header']}{S['market_title']}\n{S['sep']}\nتجهیزات نظامی را بخرید:\n{S['footer']}"
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

        elif data.startswith("buy_"):
            idx = int(data.split("_")[1])
            counts = [500, 200, 50, 10]
            prices = [5000, 6000, 5000, 5000]
            c_name = user_data[user_id]["country"]
            price = prices[idx]
            if COUNTRIES[c_name]["treasury"] >= price:
                COUNTRIES[c_name]["treasury"] -= price
                COUNTRIES[c_name]["units"][idx] += counts[idx]
                await query.message.edit_text(f"✅ خرید موفق!\nتعداد `{counts[idx]}` واحد به ارتش پیوست.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]))
            else:
                await query.message.edit_text("❌ بودجه کافی نیست!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]))

        elif data == "back_menu":
            await self.menu(update, context)

        elif data == "m_attack_help":
            text = (f"{S['header']}⚔️ **راهنمای حملات نظامی**\n{S['sep']}\n"
                    f"برای حمله به یک کشور:\n"
                    f"۱. روی یکی از پیام‌های بازیکن هدف در گروه **Reply** کنید.\n"
                    f"۲. دستور زیر را بفرستید:\n"
                    f"`/attack`\n\n"
                    f"⏳ فاصله زمانی مجاز بین هر حمله: **۱۰ دقیقه**\n"
                    f"⏱ مدت زمان حرکت ارتش تا خط مقدم: **۶۰ ثانیه**\n"
                    f"{S['footer']}")
            kb = [[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(kb), parse_mode=ParseMode.MARKDOWN)

        elif data == "m_news":
            news_text = "\n\n".join([f"• {n}" for n in game_news[-5:]])
            text = f"{S['header']}📜 **اخبار جهانی**\n{S['sep']}\n\n{news_text}\n\n{S['footer']}"
            await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]))

        elif data == "m_next_turn":
            for c in COUNTRIES.values():
                c["treasury"] += (c["farms"] * 150) + (c["factories"] * 400)
            game_news.append("⏳ سال جدید آغاز شد و درآمدهای اقتصادی به خزانه‌ها واریز گردید.")
            await query.message.edit_text("⏳ **نوبت جدید!**\nدرآمدهای مزارع و کارخانه‌ها محاسبه شد.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]))

        elif data == "m_dip":
            await query.message.edit_text("🤝 سیستم دیپلماسی فعال است...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="back_menu")]]))

def main():
    print("🚀 Grand Strategy Engine v4.1 Online...")
    app = Application.builder().token(TOKEN).build()
    bot = GrandStrategyBot(app)
    
    app.add_handler(CommandHandler("start", bot.start))
    app.add_handler(CommandHandler("menu", bot.menu))
    app.add_handler(CommandHandler("attack", bot.attack_command))
    app.add_handler(CallbackQueryHandler(bot.handle_callbacks))
    
    print("✅ Bot is running successfully!")
    app.run_polling()

if __name__ == "__main__":
    main()
