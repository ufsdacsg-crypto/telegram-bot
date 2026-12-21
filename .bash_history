        return
    
    country = user_data[user_id]["country"]
    keyboard = [
        [InlineKeyboardButton("⚔️ حمله", callback_data="menu_war"), InlineKeyboardButton("💰 اقتصاد", callback_data="menu_econ")],
        [InlineKeyboardButton("🤝 دیپلماسی", callback_data="menu_dip"), InlineKeyboardButton("📜 اطلاعات کشور", callback_data="menu_info")],
        [InlineKeyboardButton("🔄 نوبت بعدی", callback_data="menu_next_turn")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(f"🏰 **منوی فرماندهی - {country}**\n\nچه دستوری صادر می‌کنید؟", reply_markup=reply_markup, parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if user_id not in user_data:
        await query.edit_message_text("شما هنوز کشوری ندارید!")
        return

    my_country = user_data[user_id]["country"]

    if query.data == "menu_info":
        c = COUNTRIES[my_country]
        text = (f"📊 **گزارش وضعیت {my_country}**\n\n"
                f"💰 خزانه: {c['treasury']}\n"
                f"🛡️ پیاده‌نظام: {c['infantry']}\n"
                f"🐎 سواره‌نظام: {c['cavalry']}\n"
                f"💣 توپخانه: {c['artillery']}\n"
                f"👨‍👩‍👧‍👦 جمعیت: {c['pop']}\n"
                f"🛠️ تکنولوژی: {c['tech']}")
        await query.edit_message_text(text, parse_mode="Markdown")

    elif query.data == "menu_war":
        keyboard = []
        for c_name in COUNTRIES.keys():
            if c_name != my_country and c_name not in player_countries:
                keyboard.append([InlineKeyboardButton(f"حمله به {c_name}", callback_data=f"attack_{c_name}")])
        
        if not keyboard:
            await query.edit_message_text("هیچ کشور غیرفعالی برای حمله وجود ندارد!")
        else:
            await query.edit_message_text("🎯 هدف خود را برای حمله انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data.startswith("attack_"):
        target_name = query.data.split("_")[1]
        # سیستم جنگ حماسی
        inf_loss = random.randint(50, 200)
        cav_loss = random.randint(10, 50)
        art_loss = random.randint(5, 20)
        
        # گزارش حماسی
        report = (f"⚔️ **گزارش نبرد خونین!**\n\n"
                  f"ارتش **{my_country}** به مرزهای **{target_name}** هجوم برد!\n"
                  f"در میان دود و خون، نبردی عظیم درگرفت...\n\n"
                  f"💀 تلفات شدید: {inf_loss} نفر شهید شدند.\n"
                  f"🩹 مجروحان: {inf_loss // 2} نفر زخمی شدند.\n"
                  f"🩸 زخمی‌ها: {inf_loss // 4} نفر در میدان نبرد باقی ماندند.\n\n"
                  f"🛡️ نیروهای از دست رفته:\n"
                  f"• پیاده‌نظام: -{inf_loss}\n"
                  f"• سواره‌نظام: -{cav_loss}\n"
                  f"• توپخانه: -{art_loss}\n\n"
                  f"🏆 پیروزی در پیش است، ای فرمانروا!")
        
        # اعمال خسارت (ساده شده برای تست)
        COUNTRIES[my_country]["infantry"] -= inf_loss
        COUNTRIES[my_country]["cavalry"] -= cav_loss
        COUNTRIES[my_country]["artillery"] -= art_loss
        
        await query.edit_message_text(report, parse_mode="Markdown")

    elif query.data == "menu_next_turn":
        await query.edit_message_text("⏳ در حال محاسبه نوبت بعدی... (سیستم خودکار)")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(handle_selection, pattern="^join_"))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    print("Bot is running...")
    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
EOF

pkill -9 pythin

pkill -9 pythin
pkill -9 python
cat << 'EOF' > bot.py
import logging
import asyncio
import random
import time
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from game_data import COUNTRIES, TEXTS

# تنظیمات اصلی
TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
ADMIN_ID = 8099172296

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# دیتابیس در حافظه
user_data = {} 
player_countries = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_data:
        country = user_data[user_id]["country"]
        await update.message.reply_text(f"🌟 خوش آمدید فرمانروا! شما در حال هدایت کشور **{country}** هستید.\n\nبرای مشاهده منو دستور /menu را بزنید.", parse_mode="Markdown")
        return

    keyboard = [[InlineKeyboardButton("🌍 انتخاب امپراتوری", callback_data="select_country")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(TEXTS["start"], reply_markup=reply_markup, parse_mode="Markdown")

async def handle_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "select_country":
        keyboard = []
        for country in COUNTRIES.keys():
            if country not in player_countries:
                keyboard.append([InlineKeyboardButton(country, callback_data=f"join_{country}")])
        
        if not keyboard:
            await query.edit_message_text("❌ تمام کشورها توسط امپراتوری‌های دیگر اشغال شده‌اند!")
            return
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("🌍 لطفاً یکی از کشورهای زیر را برای فرماندهی انتخاب کنید:", reply_markup=reply_markup)

    elif query.data.startswith("join_"):
        country_name = query.data.split("_")[1]
        if country_name in player_countries:
            await query.edit_message_text("❌ این کشور قبلاً توسط دیگری تصاحب شده است!")
            return
        
        user_data[user_id] = {"country": country_name, "last_turn": time.time()}
        player_countries[country_name] = user_id
        await query.edit_message_text(f"👑 تبریک! شما اکنون فرمانروای کشور **{country_name}** هستید.\n\nبرای شروع دستور /menu را بزنید.", parse_mode="Markdown")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_data:
        await update.message.reply_text("❌ ابتدا باید کشوری را انتخاب کنید!")
        return
    
    country = user_data[user_id]["country"]
    keyboard = [
        [InlineKeyboardButton("⚔️ لشکرکشی (جنگ)", callback_data="menu_war"), InlineKeyboardButton("💰 مدیریت اقتصاد", callback_data="menu_econ")],
        [InlineKeyboardButton("🤝 دیپلماسی", callback_data="menu_dip"), InlineKeyboardButton("📜 گزارش کشور", callback_data="menu_info")],
        [InlineKeyboardButton("🔄 نوبت بعدی", callback_data="menu_next_turn")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(f"🏰 **کاخ فرماندهی {country}**\n\nدستور خود را انتخاب کنید:", reply_markup=reply_markup, parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if user_id not in user_data:
        await query.edit_message_text("❌ شما هیچ کشوری ندارید!")
        return

    my_country = user_data[user_id]["country"]

    if query.data == "menu_info":
        c = COUNTRIES[my_country]
        text = (f"📊 **وضعیت امپراتوری {my_country}**\n\n"
                f"💰 خزانه: {c['treasury']}\n"
                f"🛡️ پیاده‌نظام: {c['infantry']}\n"
                f"🐎 سواره‌نظام: {c['cavalry']}\n"
                f"💣 توپخانه: {c['artillery']}\n"
                f"👨‍👩‍👧‍👦 جمعیت: {c['pop']}\n"
                f"🛠️ تکنولوژی: {c['tech']}\n"
                f"🏭 کارخانه: {c['factories']}")
        await query.edit_message_text(text, parse_mode="Markdown")

    elif query.data == "menu_war":
        keyboard = []
        for c_name in COUNTRIES.keys():
            if c_name != my_country and c_name not in player_countries:
                keyboard.append([InlineKeyboardButton(f"🔥 حمله به {c_name}", callback_data=f"attack_{c_name}")])
        
        if not keyboard:
            await query.edit_message_text("🚫 هیچ کشور غیرفعالی برای حمله وجود ندارد (همه در حال جنگ هستند)!")
        else:
            await query.edit_message_text("🎯 هدف خود را برای تهاجم انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data.startswith("attack_"):
        target_name = query.data.split("_")[1]
        
        # محاسبات جنگی حماسی
        inf_loss = random.randint(100, 400)
        cav_loss = random.randint(30, 100)
        art_loss = random.randint(10, 50)
        
        # گزارش داستانی و خفن
        report = (f"⚔️ **گزارش نبرد خونین در مرزهای {target_name}!**\n\n"
                  f"ارتش **{my_country}** با تمام توان به قلب قلمرو دشمن یورش برد!\n"
                  f"صدای شلیک توپ‌ها و فریاد سربازان، زمین را لرزاند...\n\n"
                  f"💀 تلفات مرگبار:\n"
                  f"• شهید شده: {inf_loss} نفر\n"
                  f"• مجروح شده: {inf_loss // 2} نفر\n"
                  f"• زخمی شده: {inf_loss // 4} نفر\n\n"
                  f"🛡️ تجهیزات از دست رفته:\n"
                  f"• پیاده‌نظام: -{inf_loss}\n"
                  f"• سواره‌نظام: -{cav_loss}\n"
                  f"• توپخانه: -{art_loss}\n\n"
                  f"🚩 پیروزی خونین در راه است!")
        
        # اعمال خسارت به ارتش خودی (هزینه حمله)
        COUNTRIES[my_country]["infantry"] = max(0, COUNTRIES[my_country]["infantry"] - inf_loss)
        COUNTRIES[my_country]["cavalry"] = max(0, COUNTRIES[my_country]["cavalry"] - cav_loss)
        COUNTRIES[my_country]["artillery"] = max(0, COUNTRIES[my_country]["artillery"] - art_loss)
        
        await query.edit_message_text(report, parse_mode="Markdown")

    elif query.data == "menu_econ":
        await query.edit_message_text("💰 بخش اقتصاد در حال توسعه است. (به زودی)")

    elif query.data == "menu_dip":
        await query.edit_message_text("🤝 بخش دیپلماسی در حال توسعه است.")

    elif query.data == "menu_next_turn":
        await query.edit_message_text("⏳ در حال بررسی وضعیت جهانی و تغییر روز...")

async def main():
    # استفاده از روش مستقیم برای جلوگیری از خطای loop در Termux
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(handle_selection, pattern="^join_"))
    app.add_handler(CallbackQueryHandler(button_handler))

    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running perfectly!")
        # این خط باعث میشه برنامه باز بمونه
        while True:
            await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error: {e}")
EOF

cat << 'EOF' > bot.py
import logging
import asyncio
import random
import time
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from game_data import COUNTRIES, TEXTS

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
user_data = {} 
player_countries = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_data:
        country = user_data[user_id]["country"]
        await update.message.reply_text(f"👑 خوش آمدید فرمانروا! شما در حال هدایت **{country}** هستید.\n\nبرای مدیریت دستور /menu را بزنید.", parse_mode="Markdown")
    else:
        keyboard = [[InlineKeyboardButton("🌍 شروع بازی و انتخاب کشور", callback_data="select_country")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(TEXTS["start"], reply_markup=reply_markup, parse_mode="Markdown")

async def handle_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "select_country":
        keyboard = []
        for country in COUNTRIES.keys():
            if country not in player_countries:
                keyboard.append([InlineKeyboardButton(country, callback_data=f"join_{country}")])
        
        if not keyboard:
            await query.edit_message_text("❌ تمام کشورها اشغال شده‌اند!")
            return
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("🌍 یکی از امپراتوری‌ها را انتخاب کنید:", reply_markup=reply_markup)

    elif query.data.startswith("join_"):
        country_name = query.data.split("_")[1]
        user_data[user_id] = {"country": country_name, "last_turn": time.time()}
        player_countries[country_name] = user_id
        await query.edit_message_text(f"✅ کشور **{country_name}** به شما واگذار شد!\n\nحالا دستور /menu را بزنید.", parse_mode="Markdown")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_data:
        # اگر کاربر بود ولی در دیتابیس نبود (اصلاح اصلی اینجا انجام میشه)
        await update.message.reply_text("⚠️ شما هنوز کشوری انتخاب نکرده‌اید! لطفاً /start را بزنید.")
        return
    
    country = user_data[user_id]["country"]
    keyboard = [
        [InlineKeyboardButton("⚔️ جنگ", callback_data="menu_war"), InlineKeyboardButton("💰 اقتصاد", callback_data="menu_econ")],
        [InlineKeyboardButton("📜 اطلاعات", callback_data="menu_info"), InlineKeyboardButton("🔄 نوبت", callback_data="menu_next_turn")]
    ]
    await update.message.reply_text(f"🏰 **منوی {country}**", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    if user_id not in user_data: return
    my_country = user_data[user_id]["country"]

    if query.data == "menu_info":
        c = COUNTRIES[my_country]
        text = f"📊 **وضعیت {my_country}**\n\n💰 خزانه: {c['treasury']}\n🛡️ پیاده: {c['infantry']}\n🐎 سواره: {c['cavalry']}\n💣 توپخانه: {c['artillery']}\n👨‍👩‍👧‍👦 جمعیت: {c['pop']}"
        await query.edit_message_text(text, parse_mode="Markdown")

    elif query.data == "menu_war":
        keyboard = []
        for c_name in COUNTRIES.keys():
            if c_name != my_country and c_name not in player_countries:
                keyboard.append([InlineKeyboardButton(f"🔥 حمله به {c_name}", callback_data=f"attack_{c_name}")])
        if not keyboard:
            await query.edit_message_text("🚫 دشمنی برای حمله یافت نشد!")
        else:
            await query.edit_message_text("🎯 هدف را انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data.startswith("attack_"):
        target = query.data.split("_")[1]
        inf_loss = random.randint(50, 150)
        report = (f"⚔️ **جنگ با {target} آغاز شد!**\n\n"
                  f"🩸 تلفات: {inf_loss} شهید\n"
                  f"🩹 مجروح: {inf_loss//2}\n"
                  f"💀 مرگ: {inf_loss//4}\n\n"
                  f"ارتش {my_country} پیروز میدان است!")
        COUNTRIES[my_country]["infantry"] -= inf_loss
        await query.edit_message_text(report, parse_mode="Markdown")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(handle_selection, pattern="^join_|^select_country"))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    async with app:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        print("✅ Bot is running!")
        while True: await asyncio.sleep(1)

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"Error: {e}")
EOF

cat << 'EOF' > bot.py
import logging
import asyncio
import random
import time
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from game_data import COUNTRIES, TEXTS

# تنظیمات اصلی و امنیتی
TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
ADMIN_ID = 8099172296

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# دیتابیس اصلی (تمام داده‌های تو اینجا ذخیره میشه)
user_data = {} 
player_countries = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_data:
        country = user_data[user_id]["country"]
        await update.message.reply_text(f"👑 خوش آمدید فرمانروا!\nشما در حال هدایت امپراتوری **{country}** هستید.\n\nبرای مشاهده منوی فرماندهی دستور /menu را بزنید.", parse_mode="Markdown")
    else:
        keyboard = [[InlineKeyboardButton("🌍 انتخاب امپراتوری برای فرماندهی", callback_data="select_country")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(TEXTS["start"], reply_markup=reply_markup, parse_mode="Markdown")

async def handle_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "select_country":
        keyboard = []
        for country in COUNTRIES.keys():
            if country not in player_countries:
                keyboard.append([InlineKeyboardButton(country, callback_data=f"join_{country}")])
        
        if not keyboard:
            await query.edit_message_text("❌ تمام امپراتوری‌ها توسط دیگران تصاحب شده‌اند!")
            return
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("🌍 امپراتوری خود را انتخاب کنید:", reply_markup=reply_markup)

    elif query.data.startswith("join_"):
        country_name = query.data.split("_")[1]
        user_data[user_id] = {"country": country_name, "last_turn": time.time()}
        player_countries[country_name] = user_id
        await query.edit_message_text(f"👑 تبریک! شما اکنون فرمانروای کشور **{country_name}** هستید.\n\nبرای شروع دستور /menu را بزنید.", parse_mode="Markdown")

# --- بخش دوم (منو، اقتصاد و جنگ حماسی) در پیام بعدی ---
EOF

cat << 'EOF' > bot.py
import logging
import asyncio
import random
import time
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from game_data import COUNTRIES, TEXTS

# تنظیمات اصلی و امنیتی
TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
ADMIN_ID = 8099172296

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# دیتابیس اصلی (تمام داده‌های تو اینجا ذخیره میشه)
user_data = {} 
player_countries = {} 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_data:
        country = user_data[user_id]["country"]
        await update.message.reply_text(f"👑 خوش آمدید فرمانروا!\nشما در حال هدایت امپراتوری **{country}** هستید.\n\nبرای مشاهده منوی فرماندهی دستور /menu را بزنید.", parse_mode="Markdown")
    else:
        keyboard = [[InlineKeyboardButton("🌍 انتخاب امپراتوری برای فرماندهی", callback_data="select_country")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(TEXTS["start"], reply_markup=reply_markup, parse_mode="Markdown")

async def handle_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "select_country":
        keyboard = []
        for country in COUNTRIES.keys():
            if country not in player_countries:
                keyboard.append([InlineKeyboardButton(country, callback_data=f"join_{country}")])
        
        if not keyboard:
            await query.edit_message_text("❌ تمام امپراتوری‌ها توسط دیگران تصاحب شده‌اند!")
            return
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("🌍 امپراتوری خود را انتخاب کنید:", reply_markup=reply_markup)

    elif query.data.startswith("join_"):
        country_name = query.data.split("_")[1]
        user_data[user_id] = {"country": country_name, "last_turn": time.time()}
        player_countries[country_name] = user_id
        await query.edit_message_text(f"👑 تبریک! شما اکنون فرمانروای کشور **{country_name}** هستید.\n\nبرای شروع دستور /menu را بزنید.", parse_mode="Markdown")

# --- بخش دوم (منو، اقتصاد و جنگ حماسی) در پیام بعدی ---
EOF

