import os

with open("game_data.py", "w", encoding="utf-8") as f:
    f.write('''
COUNTRIES = {
    "فرانسه": {"treasury": 1500, "army": 8000, "pop": 28000, "ruler": None, "farms": 3, "factories": 2, "tech": 2, "weapons": 500},
    "بریتانیا": {"treasury": 1800, "army": 6000, "pop": 20000, "ruler": None, "farms": 2, "factories": 3, "tech": 3, "weapons": 600},
    "روسیه": {"treasury": 1000, "army": 10000, "pop": 35000, "ruler": None, "farms": 4, "factories": 1, "tech": 1, "weapons": 400},
    "اتریش": {"treasury": 1200, "army": 7000, "pop": 24000, "ruler": None, "farms": 3, "factories": 2, "tech": 2, "weapons": 450},
    "پروس": {"treasury": 1100, "army": 7500, "pop": 15000, "ruler": None, "farms": 2, "factories": 2, "tech": 3, "weapons": 500},
    "اسپانیا": {"treasury": 900, "army": 4500, "pop": 18000, "ruler": None, "farms": 3, "factories": 1, "tech": 1, "weapons": 300},
    "عثمانی": {"treasury": 950, "army": 7500, "pop": 25000, "ruler": None, "farms": 4, "factories": 1, "tech": 1, "weapons": 350},
    "ایران قاجار": {"treasury": 800, "army": 5000, "pop": 12000, "ruler": None, "farms": 3, "factories": 0, "tech": 1, "weapons": 250},
    "چین": {"treasury": 2500, "army": 12000, "pop": 150000, "ruler": None, "farms": 6, "factories": 1, "tech": 1, "weapons": 700},
    "ژاپن": {"treasury": 900, "army": 5000, "pop": 25000, "ruler": None, "farms": 3, "factories": 1, "tech": 2, "weapons": 350},
    "پرتغال": {"treasury": 700, "army": 3000, "pop": 8000, "ruler": None, "farms": 2, "factories": 1, "tech": 2, "weapons": 200},
    "سوئد": {"treasury": 750, "army": 3500, "pop": 6000, "ruler": None, "farms": 2, "factories": 1, "tech": 2, "weapons": 220},
    "دانمارک-نروژ": {"treasury": 700, "army": 3200, "pop": 7000, "ruler": None, "farms": 2, "factories": 1, "tech": 2, "weapons": 200},
    "ناپل": {"treasury": 650, "army": 3000, "pop": 5000, "ruler": None, "farms": 2, "factories": 1, "tech": 1, "weapons": 180},
    "ساکسونی": {"treasury": 600, "army": 2800, "pop": 4000, "ruler": None, "farms": 1, "factories": 1, "tech": 2, "weapons": 150},
    "ایالات پاپی": {"treasury": 650, "army": 2500, "pop": 3000, "ruler": None, "farms": 1, "factories": 1, "tech": 1, "weapons": 150}
}

TEXTS = {
    "start": "🌟 **به شبیه‌ساز بزرگ ژئوپلیتیک و استراتژیک ۱۸۰۵ خوش آمدید!**\\n\\nدر این دنیای پر از کشمکش، سیاست، جنگ و تجارت، شما فرمانروای مطلق یک امپراتوری هستید. اقتصاد را با ساخت مزارع و کارخانه‌ها شکوفا کنید، ارتش خود را با سلاح‌های مدرن تجهیز کنید، با کشورهای دیگر وارد ائتلاف یا جنگ‌های ویرانگر شوید و نام خود را در تاریخ جاودانه سازید.\\n\\n👇 یکی از گزینه‌های زیر را انتخاب کنید:"
}
''')

with open("bot.py", "w", encoding="utf-8") as f:
    f.write(r'''
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from game_data import COUNTRIES, TEXTS

TOKEN = "9218569956:AAEJq1VBjYKs1e3zjSyOaN1B-UgNqtStB1o"
ADMIN_ID = 8099172296

bot = telebot.TeleBot(TOKEN)
users = {} # user_id -> country_name

@bot.message_handler(commands=['start'])
def cmd_start(message):
    uid = message.from_user.id
    mk = InlineKeyboardMarkup(row_width=1)
    
    # اگر کاربر کشور داشت، دیگر دکمه انتخاب کشور را نشان ندهیم یا غیرفعال کنیم
    if uid not in users:
        mk.add(InlineKeyboardButton("🌍 انتخاب امپراتوری (آزاد)", callback_data="sel_country"))
    else:
        mk.add(InlineKeyboardButton(f"👑 امپراتوری شما: {users[uid]} (ثبت شده)", callback_data="my_status"))
        
    mk.add(
        InlineKeyboardButton("📊 وضعیت جامع و گزارشات", callback_data="my_status"),
        InlineKeyboardButton("🏗 وزارت اقتصاد و زیرساخت", callback_data="eco_manage"),
        InlineKeyboardButton("⚔️ ستاد فرماندهی و جنگ", callback_data="war_room"),
        InlineKeyboardButton("🤝 وزارت امور خارجه (دیپلماسی)", callback_data="diplomacy"),
        InlineKeyboardButton("📰 روزنامه و اخبار جهانی ۱۸۰۵", callback_data="world_news")
    )
    if uid == ADMIN_ID:
        mk.add(InlineKeyboardButton("🛠 پنل مدیریت ارشد سرور", callback_data="admin_panel"))
        
    bot.send_message(message.chat.id, TEXTS["start"], reply_markup=mk, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid = call.from_user.id
    
    # انتخاب کشور
    if call.data == "sel_country":
        if uid in users:
            bot.answer_callback_query(call.id, f"⚠️ شما قبلاً کشور '{users[uid]}' را انتخاب کرده‌اید و حق تغییر آن را ندارید!", show_alert=True)
            return
            
        mk = InlineKeyboardMarkup(row_width=2)
        btns = []
        for c_name in COUNTRIES.keys():
            if COUNTRIES[c_name]["ruler"]:
                btns.append(InlineKeyboardButton(f"❌ {c_name} (اشغال شده)", callback_data=f"taken_{c_name}"))
            else:
                btns.append(InlineKeyboardButton(f"🟢 {c_name} (آزاد)", callback_data=f"ch_{c_name}"))
        for i in range(0, len(btns), 2):
            mk.row(*btns[i:i+2])
        mk.add(InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu"))
        bot.edit_message_text("🌍 **انتخاب امپراتوری در سال ۱۸۰۵**\n\nسرنوشت میلیون‌ها انسان به انتخاب شما بستگی دارد. کشوری را انتخاب کنید که هنوز تحت فرمانروایی کسی نباشد:", call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    elif call.data.startswith("taken_"):
        bot.answer_callback_query(call.id, "❌ این کشور توسط بازیکن دیگری تسخیر شده است. کشور دیگری را انتخاب کنید!", show_alert=True)

    elif call.data.startswith("ch_"):
        if uid in users:
            bot.answer_callback_query(call.id, "⚠️ شما قبلاً کشور خود را انتخاب کرده‌اید!", show_alert=True)
            return
            
        c_name = call.data.split("_")[1]
        if COUNTRIES[c_name]["ruler"]:
            bot.answer_callback_query(call.id, "❌ متأسفانه این کشور هم‌اکنون انتخاب شده است!", show_alert=True)
        else:
            COUNTRIES[c_name]["ruler"] = uid
            users[uid] = c_name
            bot.answer_callback_query(call.id, f"🎉 تبریک! شما به عنوان امپراتور جدید {c_name} تاج‌گذاری کردید.", show_alert=True)
            show_status(call)

    # وضعیت من
    elif call.data == "my_status":
        if uid not in users:
            bot.answer_callback_query(call.id, "⚠️ شما هنوز کشوری ندارید! ابتدا از منو یک کشور انتخاب کنید.", show_alert=True)
            return
        show_status(call)

    # مدیریت اقتصاد (بسیار پرجزییات)
    elif call.data == "eco_manage":
        if uid not in users:
            bot.answer_callback_query(call.id, "⚠️ ابتدا کشور خود را انتخاب کنید!", show_alert=True)
            return
        cn = users[uid]
        d = COUNTRIES[cn]
        txt = f"🏗 **وزارت اقتصاد و توسعه زیرساخت - {cn}**\n\n" \
              f"💰 بودجه خزانه: **{d['treasury']}** سکه طلا\n" \
              f"🌾 مزارع کشاورزی: **{d['farms']}** دستگاه (درآمد مواد غذایی و مالیات روستایی)\n" \
              f"🏭 کارخانه‌های صنعتی: **{d['factories']}** باب (تولید ثروت شهری و تجهیزات)\n" \
              f"🔬 سطح فناوری صنعتی: **سطح {d['tech']}**\n\n" \
              f"👇 پروژه‌های عمرانی قابل اجرا:"
        mk = InlineKeyboardMarkup(row_width=2)
        mk.add(
            InlineKeyboardButton("🌾 ساخت مزرعه (۳۰۰ سکه)", callback_data="b_farm"),
            InlineKeyboardButton("🏭 ساخت کارخانه (۵۰۰ سکه)", callback_data="b_fac"),
            InlineKeyboardButton("🔬 ارتقای فناوری (۸۰۰ سکه)", callback_data="b_tech"),
            InlineKeyboardButton("💰 جمع‌آوری مالیات عمومی", callback_data="collect_tax")
        )
        mk.add(InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu"))
        bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    elif call.data == "b_farm":
        cn = users[uid]
        if COUNTRIES[cn]["treasury"] >= 300:
            COUNTRIES[cn]["treasury"] -= 300
            COUNTRIES[cn]["farms"] += 1
            bot.answer_callback_query(call.id, "🌾 مزرعه جدید با موفقیت احداث شد!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ خزانه برای ساخت مزرعه کافی نیست!", show_alert=True)
        call.data = "eco_manage"
        handle_callbacks(call)

    elif call.data == "b_fac":
        cn = users[uid]
        if COUNTRIES[cn]["treasury"] >= 500:
            COUNTRIES[cn]["treasury"] -= 500
            COUNTRIES[cn]["factories"] += 1
            bot.answer_callback_query(call.id, "🏭 کارخانه جدید راه‌اندازی شد!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ خزانه برای ساخت کارخانه کافی نیست!", show_alert=True)
        call.data = "eco_manage"
        handle_callbacks(call)

    elif call.data == "b_tech":
        cn = users[uid]
        if COUNTRIES[cn]["treasury"] >= 800:
            COUNTRIES[cn]["treasury"] -= 800
            COUNTRIES[cn]["tech"] += 1
            bot.answer_callback_query(call.id, "🔬 فناوری امپراتوری ارتقا یافت!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ بودجه برای تحقیق و توسعه کافی نیست!", show_alert=True)
        call.data = "eco_manage"
        handle_callbacks(call)

    elif call.data == "collect_tax":
        cn = users[uid]
        d = COUNTRIES[cn]
        tax_income = (d['farms'] * 50) + (d['factories'] * 90) + (d['pop'] // 200)
        d['treasury'] += tax_income
        bot.answer_callback_query(call.id, f"💰 مالیات وصول شد: +{tax_income} سکه به خزانه واریز شد!", show_alert=True)
        call.data = "eco_manage"
        handle_callbacks(call)

    # ستاد فرماندهی و ارتش (پر از جزییات)
    elif call.data == "war_room":
        if uid not in users:
            bot.answer_callback_query(call.id, "⚠️ ابتدا کشور خود را انتخاب کنید!", show_alert=True)
            return
        cn = users[uid]
        d = COUNTRIES[cn]
        txt = f"⚔️ **ستاد کل ارتش و فرماندهی جنگ - {cn}**\n\n" \
              f"👥 ارتش آماده رزم: **{d['army']}** نفر سرباز\n" \
              f"🔫 انبار تسلیحات و توپخانه: **{d['weapons']}** واحد\n\n" \
              f"برای تقویت مرزها نیرو استخدام کنید یا به کشورهای دیگر یورش ببرید:"
        mk = InlineKeyboardMarkup(row_width=2)
        mk.add(
            InlineKeyboardButton("➕ استخدام ۵۰۰ سرباز (۲۵۰ سکه)", callback_data="recruit_army"),
            InlineKeyboardButton("🔫 تولید تسلیحات جنگی (۲۰۰ سکه)", callback_data="make_weapons")
        )
        for c in COUNTRIES:
            if c != cn:
                mk.add(InlineKeyboardButton(f"⚔️ حمله نظامی به {c}", callback_data=f"attack_{c}"))
        mk.add(InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu"))
        bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    elif call.data == "recruit_army":
        cn = users[uid]
        if COUNTRIES[cn]["treasury"] >= 250:
            COUNTRIES[cn]["treasury"] -= 250
            COUNTRIES[cn]["army"] += 500
            bot.answer_callback_query(call.id, "✅ ۵۰۰ سرباز جدید به ارتش ملحق شدند!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ بودجه برای استخدام سرباز کافی نیست!", show_alert=True)
        call.data = "war_room"
        handle_callbacks(call)

    elif call.data == "make_weapons":
        cn = users[uid]
        if COUNTRIES[cn]["treasury"] >= 200:
            COUNTRIES[cn]["treasury"] -= 200
            COUNTRIES[cn]["weapons"] += 100
            bot.answer_callback_query(call.id, "✅ ۱۰۰ واحد تسلیحات و توپخانه ساخته شد!", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ خزانه خالی است!", show_alert=True)
        call.data = "war_room"
        handle_callbacks(call)

    # نبرد تعاملی مفصل
    elif call.data.startswith("attack_"):
        target_country = call.data.split("_")[1]
        attacker_country = users[uid]
        
        att_army = COUNTRIES[attacker_country]["army"]
        def_army = COUNTRIES[target_country]["army"]
        
        if att_army < 1500:
            bot.answer_callback_query(call.id, "❌ ارتش شما برای لشکرکشی کوچک است (حداقل ۱۵۰۰ سرباز نیاز است).", show_alert=True)
            return
            
        # محاسبه نتیجه جنگ بر اساس ارتش و سلاح
        att_power = att_army + (COUNTRIES[attacker_country]["weapons"] * 2)
        def_power = def_army + (COUNTRIES[target_country]["weapons"] * 2)
        
        if att_power >= def_power:
            loot = COUNTRIES[target_country]["treasury"] // 3
            COUNTRIES[attacker_country]["treasury"] += loot
            COUNTRIES[target_country]["treasury"] -= loot
            casualty = def_army // 4
            COUNTRIES[target_country]["army"] = max(500, def_army - casualty)
            
            txt = f"🏆 **گزارش پیروزی تاریخی در جنگ!**\n\n" \
                  f"امپراتوری **{attacker_country}** مواضع کشور **{target_country}** را درهم کوبید!\n\n" \
                  f"💰 غنائم جنگی به دست آمده: **{loot}** سکه طلا\n" \
                  f"💀 تلفات دشمن: **{casualty}** نفر کشته شدند."
        else:
            loss = att_army // 3
            COUNTRIES[attacker_country]["army"] -= loss
            txt = f"❌ **شکست سنگین در میدان نبرد!**\n\n" \
                  f"ارتش {target_country} مقاومت بی‌نظیری کرد و پاتک زد. ارتش شما عقب‌نشینی کرد و **{loss}** نفر از سربازان جان خود را از دست دادند."
            
        mk = InlineKeyboardMarkup()
        mk.add(InlineKeyboardButton("🔙 بازگشت به ستاد فرماندهی", callback_data="war_room"))
        bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    # دیپلماسی پرجزییات
    elif call.data == "diplomacy":
        if uid not in users:
            bot.answer_callback_query(call.id, "⚠️ ابتدا کشور خود را انتخاب کنید!", show_alert=True)
            return
        cn = users[uid]
        txt = f"🤝 **وزارت امور خارجه و روابط بین‌الملل - {cn}**\n\n" \
              f"در این بخش می‌توانید معاهدات صلح امضا کنید، درخواست وام بانکی بدهید یا سفیر به سایر کشورها اعزام کنید."
        mk = InlineKeyboardMarkup(row_width=2)
        mk.add(
            InlineKeyboardButton("📜 پیشنهاد پیمان صلح جهانی", callback_data="dip_peace"),
            InlineKeyboardButton("💸 دریافت وام اضطراری (۵۰۰ سکه)", callback_data="dip_loan"),
            InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
        )
        bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    elif call.data == "dip_peace":
        bot.answer_callback_query(call.id, "📜 پیشنهاد صلح سراسری ثبت و به پایتخت‌های دیگر ارسال شد.", show_alert=True)

    elif call.data == "dip_loan":
        cn = users[uid]
        COUNTRIES[cn]["treasury"] += 500
        bot.answer_callback_query(call.id, "💸 وام ۵۰۰ سکه‌ای با موفقیت از بانک جهانی دریافت شد (باید در دوره‌های بعد پس دهید).", show_alert=True)

    # اخبار جهان
    elif call.data == "world_news":
        txt = "📰 **روزنامه رسمی و اخبار امپراتوری‌های جهان (سال ۱۸۰۵)**\n\n" \
              "🔹 **بحران غلات در اروپا:** قیمت مواد غذایی در بازارهای مرکزی افزایش یافت.\n" \
              "🔹 **رشد صنعتی:** گزارش‌ها حاکی از رقابت شدید صنعتی میان بریتانیا و فرانسه است.\n" \
              "🔹 **تحرکات نظامی:** گزارش‌های محرمانه از آماده‌باش ارتش روسیه در مرزهای شرقی خبر می‌دهند.\n" \
              "🔹 **اکشف معدن طلا:** تجار گزارش دادند معادن جدیدی در آسیا کشف شده است."
        mk = InlineKeyboardMarkup()
        mk.add(InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu"))
        bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    # پنل ادمین
    elif call.data == "admin_panel" and uid == ADMIN_ID:
        mk = InlineKeyboardMarkup()
        mk.add(
            InlineKeyboardButton("🔄 ریست کامل و پاکسازی کل سرور", callback_data="adm_reset"),
            InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="main_menu")
        )
        bot.edit_message_text("🛠 **پنل مدیریت ارشد سرور**\n\nکنترل کامل بر روی تمام داده‌ها و بازیکنان:", call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

    elif call.data == "adm_reset" and uid == ADMIN_ID:
        users.clear()
        for c in COUNTRIES:
            COUNTRIES[c]["ruler"] = None
        bot.answer_callback_query(call.id, "⚠️ سرور کامل ریست شد و تمام کشورها آزاد شدند!", show_alert=True)
        cmd_start_direct(call)

    elif call.data == "main_menu":
        cmd_start_direct(call)

def show_status(call):
    uid = call.from_user.id
    cn = users[uid]
    d = COUNTRIES[cn]
    txt = f"📊 **گزارش جامع امپراتوری {cn}**\n\n" \
          f"👑 فرمانروا (شما): <code>{uid}</code>\n" \
          f"💰 خزانه دولتی: **{d['treasury']}** سکه\n" \
          f"⚔️ ارتش آماده: **{d['army']}** نفر\n" \
          f"🔫 تسلیحات جنگی: **{d['weapons']}** واحد\n" \
          f"👥 جمعیت کل: **{d['pop']}** نفر\n\n" \
          f"🏗 **زیرساخت‌ها:**\n" \
          f"🌾 مزارع: {d['farms']} | 🏭 کارخانه‌ها: {d['factories']} | 🔬 فناوری: سطح {d['tech']}"
          
    mk = InlineKeyboardMarkup(row_width=2)
    mk.add(
        InlineKeyboardButton("🏗 وزارت اقتصاد", callback_data="eco_manage"),
        InlineKeyboardButton("⚔️ ستاد جنگ", callback_data="war_room"),
        InlineKeyboardButton("🤝 دیپلماسی", callback_data="diplomacy"),
        InlineKeyboardButton("🔙 منوی اصلی", callback_data="main_menu")
    )
    bot.edit_message_text(txt, call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="HTML")

def cmd_start_direct(call):
    uid = call.from_user.id
    mk = InlineKeyboardMarkup(row_width=1)
    if uid not in users:
        mk.add(InlineKeyboardButton("🌍 انتخاب امپراتوری (آزاد)", callback_data="sel_country"))
    else:
        mk.add(InlineKeyboardButton(f"👑 امپراتوری شما: {users[uid]} (ثبت شده)", callback_data="my_status"))
        
    mk.add(
        InlineKeyboardButton("📊 وضعیت جامع و گزارشات", callback_data="my_status"),
        InlineKeyboardButton("🏗 وزارت اقتصاد و زیرساخت", callback_data="eco_manage"),
        InlineKeyboardButton("⚔️ ستاد فرماندهی و جنگ", callback_data="war_room"),
        InlineKeyboardButton("🤝 وزارت امور خارجه (دیپلماسی)", callback_data="diplomacy"),
        InlineKeyboardButton("📰 روزنامه و اخبار جهانی ۱۸۰۵", callback_data="world_news")
    )
    if uid == ADMIN_ID:
        mk.add(InlineKeyboardButton("🛠 پنل مدیریت ارشد سرور", callback_data="admin_panel"))
    bot.edit_message_text(TEXTS["start"], call.message.chat.id, call.message.message_id, reply_markup=mk, parse_mode="Markdown")

if __name__ == "__main__":
    print("Bot with rich features is running...")
    bot.infinity_polling()
''')

print("All updated game files created successfully!")
