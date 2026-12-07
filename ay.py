
# بوت شحن سوريا - للزباين
# العاب: ببجي - فري فاير - جواكر
# تشغيل: pip install python-telegram-bot==20.7
# بعدين حط التوكن تبعك تحت و شغل: python bot.py

import json, os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ForceReply
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

import os
TOKEN = os.getenv("BOT_TOKEN", "***")
if not TOKEN:
    raise SystemExit("❌ حط التوكن: set BOT_TOKEN=...  أو export BOT_TOKEN=...")
ADMIN_ID = 5979046733  # حط الايدي تبعك هون - بتعرفو من @userinfobot
PAYMENT_INFO = "06bfa5ff2f73112fafcdc64603f2f03a"  # عنوان شام كاش - غيره هون

DATA_FILE = "data.json"
CHANNEL_USERNAME = "@sultan_top"
CHANNEL_URL = "https://t.me/sultan_top"
# لوحة الكبسات الثابتة تحت - بدل الكتابة
# لوحة ازرار فقط - سطر الكتابة بيضل موجود بتليغرام اجباري، بس بنخفيه بالplaceholder وبالازرار
# وقت يحتاج الزبون يكتب ID، بنبعتله ForceReply وبيطلعله سطر الكتابة، غير هيك بس ازرار
MAIN_KEYBOARD = ReplyKeyboardMarkup([
    [KeyboardButton("▶️ بدء"), KeyboardButton("💬 الدعم")],
    [KeyboardButton("🎮 شحن العاب"), KeyboardButton("🌐 فواتير نت")],
    [KeyboardButton("💬 شحن برامج"), KeyboardButton("📦 طلباتي")],
    [KeyboardButton("💰 محفظتي"), KeyboardButton("💬 الدعم")],
], resize_keyboard=True, one_time_keyboard=False, input_field_placeholder="اختر من الأزرار تحت 👇 - لا تكتب شي")
# وقت الكتابة - بس للـ ID / المبلغ
ASK_ID_KEYBOARD = ForceReply(selective=False, input_field_placeholder="اكتب الـ ID هون 👇")
ASK_AMOUNT_KEYBOARD = ForceReply(selective=False, input_field_placeholder="اكتب المبلغ هون 👇")


# أسعار النت والبرامج الافتراضية - لازم تكون قبل تحميل db
DEFAULT_INET_PRICES = {f"inet_bill_{s}": 0 for s in ["K 512","M 1","M 2","M 4","M 8","M 16"]} | {f"inet_pack_{s}": 0 for s in ["G 5","G 10","G 20","G 30","G 50","G 75","G 100","G 200"]}
DEFAULT_APP_PRICES = {"app_1000": 0, "app_5000": 0, "app_10000": 0, "app_50000": 0, "app_100000": 0}
# الاسعار الافتراضية - فيك تغيرها من البوت نفسه بامر /setprice
DEFAULT_PRICES = {'pubg': {'الاسم': '🎮 ببجي موبايل - Pubg', 'باقات': {'60 شدة': 170, '325 شدة': 800, '660 شدة': 1550, '1800 شدة': 3900, '3850 شدة': 7600, '8100 شدة': 15000}}, 'pubg_vn': {'الاسم': '🎮 ببجي فيتنام - PUBG VN', 'باقات': {'56 UC VN': 0, '140 UC VN': 0, '280 UC VN': 0, '560 UC VN': 0, '1400 UC VN': 0, '2800 UC VN': 0}}, 'pubg_store': {'الاسم': '🛒 ببجي ستور - Pubg Store', 'باقات': {'60 شدة': 0, '325 شدة': 0, '660 شدة': 0}}, 'freefire': {'الاسم': '🔥 فري فاير - Free Fire', 'باقات': {'100+10 جوهرة': 0, '210+20 جوهرة': 0, '530+51 جوهرة': 0, '1080+120 جوهرة': 0, '2200+240 جوهرة': 0}}, 'freefire_vip': {'الاسم': '💎 فري فاير عضويات - FreeFira', 'باقات': {'حزمة ترقية المستوى 6': 0, 'حزمة ترقية المستوى 10': 0, 'حزمة ترقية المستوى 15': 0, 'حزمة ترقية المستوى 20': 0, 'حزمة ترقية المستوى 25': 0, 'حزمة ترقية المستوى 30': 0, 'عضوية اسبوعية (يدوي)': 0, 'عضوية اسبوعية': 0, 'تسريع بوياه (يدوي)': 0, 'تسريع بوياه': 0, 'عضوية شهرية (يدوي)': 0, 'عضوية شهرية': 0}}, 'jawaker': {'الاسم': '🃏 جواكر - Jawaker', 'باقات': {'100K توكن': 0, '500K توكن': 0, '1M توكن': 0, '5M توكن': 0, '10M توكن': 0}}, 'yalla_ludo': {'الاسم': '🎲 يلا لودو - YALLA LUDO', 'باقات': {'100K ذهب': 0, '500K ذهب': 0, '1M ذهب': 0, '5M ذهب': 0}}, 'tarbi3a': {'الاسم': '🃏 تربيعة', 'باقات': {'100K': 0, '500K': 0, '1M': 0, '5M': 0}}, 'honor_kings': {'الاسم': '👑 هونر أوف كينغز - Honor Of Kings', 'باقات': {'60 توكن': 0, '325 توكن': 0, '660 توكن': 0}}, 'age_empires': {'الاسم': '🏰 ايج أوف امبايرز - Age Of Empires', 'باقات': {'100 ذهب': 0, '500 ذهب': 0, '1000 ذهب': 0}}, 'mobile_legends': {'الاسم': '⚔️ موبايل ليجندز - Mobile Legends', 'باقات': {'50 جوهرة': 0, '250 جوهرة': 0, '500 جوهرة': 0}}, 'pure_sniper': {'الاسم': '🎯 بيور سنايبر - Pure Sniper', 'باقات': {'100 ذهب': 0, '500 ذهب': 0, '1000 ذهب': 0}}, 'merge_kingdoms': {'الاسم': '🏰 ميرج كينغدومز - Merge Kingdoms', 'باقات': {'100 جوهرة': 0, '500 جوهرة': 0, '1000 جوهرة': 0}}, 'arena_breakout': {'الاسم': '🎖️ ارينا بريك اوت - Arena Breakout', 'باقات': {'60 بوند': 0, '325 بوند': 0, '660 بوند': 0}}, 'fc_mobile': {'الاسم': '⚽ اف سي موبايل - FCMobile', 'باقات': {'100 نقطة': 0, '520 نقطة': 0, '1050 نقطة': 0}}, 'blood_strike': {'الاسم': '💀 بلود سترايك - Blood Strike', 'باقات': {'100 ذهب': 0, '500 ذهب': 0, '1000 ذهب': 0}}, 'nida_alharb': {'الاسم': '⚔️ نداء الحرب - Nida Alharb', 'باقات': {'100 ذهب': 0, '500 ذهب': 0, '1000 ذهب': 0}}, 'delta_force': {'الاسم': '🔫 دلتا فورس - Delta Force', 'باقات': {'60 كوين': 0, '325 كوين': 0, '660 كوين': 0}}, 'genshin': {'الاسم': '✨ غينشين امباكت - GenshinImpact', 'باقات': {'60 كريستال': 0, '300 كريستال': 0, '980 كريستال': 0}}, 'lords_mobile': {'الاسم': '🏰 لوردس موبايل - LordsMobile', 'باقات': {'100 جوهرة': 0, '500 جوهرة': 0, '1000 جوهرة': 0}}, 'whiteout': {'الاسم': '❄️ وايت اوت سيرفايفل - Whiteout Survival', 'باقات': {'100 ذهب': 0, '500 ذهب': 0, '1000 ذهب': 0}}, 'pool_8ball': {'الاسم': '🎱 8 بول - 8ball Pool', 'باقات': {'110 كاش': 0, '250 كاش': 0, '800 كاش': 0, '2000 كاش': 0, '112000 كوين': 0, '256000 كوين': 0, '800000 كوين': 0, '2000000 كوين': 0}}}

def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f: return json.load(f)
    return {"prices": DEFAULT_PRICES, "orders": {}, "counter": 1000, "users": {}, "wallets": {}, "topups": {}}

def save(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=2)

db = load()
if "wallets" not in db: db["wallets"]= {}
if "topups" not in db: db["topups"]= {}
if "transactions" not in db: db["transactions"]= {}
if "inet_prices" not in db: db["inet_prices"] = dict(DEFAULT_INET_PRICES)
if "app_prices" not in db: db["app_prices"] = dict(DEFAULT_APP_PRICES)
for _k,_v in DEFAULT_INET_PRICES.items(): db["inet_prices"].setdefault(_k, _v)
for _k,_v in DEFAULT_APP_PRICES.items(): db["app_prices"].setdefault(_k, _v)

# ترحيل فئات الألعاب الجديدة (ببجي فيتنام / فري فاير / عضويات / 8 بول)
for _g in ["pubg_vn", "freefire", "freefire_vip", "pool_8ball"]:
    if _g in DEFAULT_PRICES:
        _old_pkgs = db.get("prices", {}).get(_g, {}).get("باقات", {})
        _new_pkgs = {}
        for _pkg in DEFAULT_PRICES[_g]["باقات"]:
            _new_pkgs[_pkg] = _old_pkgs.get(_pkg, 0)
        db.setdefault("prices", {})[_g] = {"الاسم": DEFAULT_PRICES[_g]["الاسم"], "باقات": _new_pkgs}
for _g, _v in DEFAULT_PRICES.items():
    if _g not in db.get("prices", {}):
        db.setdefault("prices", {})[_g] = {"الاسم": _v["الاسم"], "باقات": dict(_v["باقات"])}
save(db)

# ---------- إدارة الأزرار ----------
DEFAULT_MENU_BUTTONS = {
    "games_home": "🎮 شحن العاب",
    "internet_home": "🌐 فواتير نت - تسديد انترنت",
    "apps_home": "💬 شحن برامج - شات ولايف",
    "wallet_home": "💰 محفظتي - بنكي",
    "my_orders": "📦 طلباتي",
    "guide": "📖 كيف استخدم البوت",
    "support": "💬 تواصل مع الدعم",
}
if "menu_buttons" not in db: db["menu_buttons"] = {}
for _k, _v in DEFAULT_MENU_BUTTONS.items():
    db["menu_buttons"].setdefault(_k, {"text": _v, "visible": True})
if "custom_buttons" not in db: db["custom_buttons"] = {}
if "btn_counter" not in db: db["btn_counter"] = 0

# ---------- إيقاف / تشغيل البوت (وضع مغلق للزباين) ----------
CLOSED_MSG = "😴 المتجر مغلق حالياً\n\nنحنا نايمين هلأ 💤\nرح نرجع نخدمكم بأقرب وقت 🙏\n\nفيك ترجع بعد شوي وتجرب مرة تانية."
if "bot_paused" not in db: db["bot_paused"] = False

async def is_subscribed(context, user_id):
    try:
        m = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return m.status in ("creator","administrator","member","restricted")
    except Exception as e:
        print('is_subscribed error:', e)
        return False
def add_tx(uid, typ, amount, desc):
    import datetime
    tx={"type":typ,"amount":amount,"desc":desc,"time":datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
    db.setdefault("transactions",{}).setdefault(str(uid),[]).append(tx)
    save(db)

INTERNET_PROVIDERS = {
    "mts": "MTS - الالفية MTS H",
    "aya": "اية - Aya H",
    "amniya": "امنية - Amniya H",
    "elcom": "الكم - Elcom H",
    "sawa": "سوا - SAWA H",
    "nas": "ناس - تواصل الناس H",
    "zad": "زاد - ZAD H",
    "runnet": "رن نت - RUNNET H",
    "hifi": "هاي فاي - HiFi H",
    "lema": "ليما - LEMA H",
    "dunia": "دنيا - Dunia ISP H",
    "laser": "ليزر - LASER H",
    "sama": "سما نت - Sama Net H",
    "hypernet": "هايبر نت - Hypernet H",
    "view": "فيو - VIEW H",
    "scs": "الجمعية العلمية SCS - SCS H",
    "linet": "لاين نت - Linet H",
    "waves": "امواج WAVES H",
    "yara": "يارا - YARA H",
    "takamul": "تكامل - Takamul H",
    "pronet": "برو نت - Pronet H",
    "bitaqat": "بطاقات - Bitaqat H",
    "mtn_adsl": "MTN ADSL H",
    "inet": "اي نت - iNET H"
}
APPS = {
    "diko": "Diko",
    "fofo": "Fofo Chat",
    "gimme": "Gimme live",
    "yayya": "Yayya",
    "hopi": "Hopi Star",
    "hapi": "Hapi live",
    "waaw": "WAAW CHAT",
    "upfun": "Up Fun",
    "roka": "Roka Live",
    "baat": "Baat LIVE",
    "chat4": "4CHAT",
    "star1": "1STAR CHAT",
    "carni": "CARNI LIVE",
    "bobo": "BoBo",
    "best": "BEST LIVE",
    "fomi": "Fomi Party",
    "faby": "FABY STAR",
    "ezzo": "EZZO CHAT",
    "hoob": "HOOB CHAT",
    "hoki": "Hoki",
    "hart": "Hart live",
    "laki": "LAKI CHAT",
    "kessmet": "KESSMET CHAT",
    "karak": "KARAK CHAT",
    "moma": "MOMA LIVI",
    "mikoo": "Mikoo",
    "lotfun": "LOTFUN CHAT",
    "pawa": "PAWA LIVE",
    "panda": "PANDA CHAT",
    "nabd": "NABD CHAT",
    "rooh": "Rooh chat",
    "rixo": "RIXO chat",
    "pocket": "Pocket chat",
    "zaffa": "ZAFFA LIVE",
    "shabab": "SHABAB CHAT",
    "sahi": "SAHI LIVE",
    "waha": "WAHA CHAT",
    "vostar": "VoStar",
    "zaar": "ZAAR CHAT",
    "yohoo_star": "YOHOO STAR",
    "wikoo": "WIKOO",
    "wahda": "WAHDA CHAT",
    "tayyab": "Tayyab CHAT",
    "yula": "YULA CHAT",
    "yolo": "Yolo",
    "nafass": "NAFASS",
    "tango": "TANGO",
    "taya": "TAYA CHAT",
    "hayi": "HayiChat",
    "dawa": "DAWA",
    "livu": "LIVU",
    "sohha": "SOHHA LIVE",
    "nivi": "NIVI",
    "niu": "Niu Chat",
    "ume": "UME",
    "wechill": "Wechill",
    "vilaa": "Vilaa Chat",
    "helili": "Helili",
    "bella": "Bella",
    "amisu": "Amisu",
    "ooyuni": "ooyuni",
    "litme": "Litme",
    "ti_live": "TI LIVE",
    "taka": "TAKA",
    "soulchill": "SOULCHILL - كرستال",
    "poppo": "PoppoLive - بوبو",
    "sugo": "SUGO",
    "higo": "Higo",
    "amo": "Amo",
    "yoho": "YOHO - يوهو",
    "partystar": "Partystar - بارتي ستار",
    "dana": "DanaChat",
    "binmo": "Binmo",
    "asha": "ASHA",
    "halostar": "HaloStar",
    "funup": "FunUp",
    "fancy": "Fancy Live",
    "maza": "Maza",
    "kiti": "Kiti"
}

# باقات النت - من واجهة MTS H - الاحجام ثابتة والاسعار 0 لتعدلها بعدين ب /setprice
INET_BILL_SIZES = [("K 512",0),("M 1",0),("M 2",0),("M 4",0),("M 8",0),("M 16",0)]
INET_PACK_SIZES = [("G 5",0),("G 10",0),("G 20",0),("G 30",0),("G 50",0),("G 75",0),("G 100",0),("G 200",0)]
GAMES_ORDER = list(DEFAULT_PRICES.keys())

# ---------- مزامنة أسماء البرامج وشركات النت مع قاعدة البيانات (قابلة للتعديل من الأدمن) ----------
if "apps_names" not in db: db["apps_names"] = {}
for _k, _v in APPS.items(): db["apps_names"].setdefault(_k, {"text": _v, "visible": True})
if "inet_names" not in db: db["inet_names"] = {}
for _k, _v in INTERNET_PROVIDERS.items(): db["inet_names"].setdefault(_k, {"text": _v, "visible": True})
for _k, _v in db["apps_names"].items(): APPS[_k] = _v["text"]
for _k, _v in db["inet_names"].items(): INTERNET_PROVIDERS[_k] = _v["text"]
if "apps_hidden" not in db: db["apps_hidden"] = []
if "inet_hidden" not in db: db["inet_hidden"] = []
if "hidden_games" not in db: db["hidden_games"] = []
if "hidden_pkgs" not in db: db["hidden_pkgs"] = {}
if "custom_games" not in db: db["custom_games"] = []
if "custom_apps" not in db: db["custom_apps"] = []
if "custom_inet" not in db: db["custom_inet"] = []
if "sec_counter" not in db: db["sec_counter"] = 0

def apps_menu(page=0):
    keys=[k for k in APPS if k not in db.get('apps_hidden', [])]
    per=6
    chunk=keys[page*per:(page+1)*per]
    btns=[]
    for k in chunk:
        btns.append([InlineKeyboardButton("💬 "+APPS[k], callback_data=f"app_{k}")])
    nav=[]
    if page>0: nav.append(InlineKeyboardButton("⬅ السابق", callback_data=f"apps_page_{page-1}"))
    if (page+1)*per < len(keys): nav.append(InlineKeyboardButton("التالي ➡", callback_data=f"apps_page_{page+1}"))
    if nav: btns.append(nav)
    btns.append([InlineKeyboardButton("⬅ رجوع للقائمة", callback_data="home")])
    return InlineKeyboardMarkup(btns)

def internet_menu(page=0):
    keys=[k for k in INTERNET_PROVIDERS if k not in db.get('inet_hidden', [])]
    per=6
    chunk=keys[page*per:(page+1)*per]
    btns=[]
    for k in chunk:
        btns.append([InlineKeyboardButton("🌐 "+INTERNET_PROVIDERS[k], callback_data=f"inet_{k}")])
    nav=[]
    if page>0: nav.append(InlineKeyboardButton("⬅ السابق", callback_data=f"inet_page_{page-1}"))
    if (page+1)*per < len(keys): nav.append(InlineKeyboardButton("التالي ➡", callback_data=f"inet_page_{page+1}"))
    if nav: btns.append(nav)
    btns.append([InlineKeyboardButton("⬅ رجوع للقائمة", callback_data="home")])
    return InlineKeyboardMarkup(btns)

def main_menu(page=0):
    # القائمة الرئيسية - بتنبنى من الأزرار الأساسية + الأزرار المضافة من الأدمن
    btns = []
    for key in DEFAULT_MENU_BUTTONS:
        b = db.get("menu_buttons", {}).get(key, {"text": DEFAULT_MENU_BUTTONS[key], "visible": True})
        if b.get("visible", True):
            btns.append([InlineKeyboardButton(b["text"], callback_data=key)])
    for cid, c in db.get("custom_buttons", {}).items():
        if not c.get("visible", True):
            continue
        if c.get("kind") == "link":
            btns.append([InlineKeyboardButton(c["text"], url=c["content"])])
        else:
            btns.append([InlineKeyboardButton(c["text"], callback_data=f"cbtn_{cid}")])
    return InlineKeyboardMarkup(btns)

def admin_panel_content():
    # محتوى لوحة الأدمن + زر إيقاف/تشغيل البوت حسب الحالة الحالية
    _paused = db.get("bot_paused", False)
    _status = "🔴 متوقف - الزباين بيشوفو رسالة مغلق 😴" if _paused else "🟢 شغال - بيستقبل طلبات ✅"
    _toggle = [InlineKeyboardButton("✅ تشغيل البوت", callback_data="admin_bot_resume")] if _paused else [InlineKeyboardButton("🛑 إيقاف البوت", callback_data="admin_bot_pause")]
    return (f"🛠 لوحة الأدمن\n\nحالة البوت: {_status}\n\nاختر:", InlineKeyboardMarkup([
        [InlineKeyboardButton("💰 تعديل الأسعار", callback_data="admin_prices")],
        [InlineKeyboardButton("🔘 إدارة الأزرار", callback_data="admin_buttons")],
        _toggle,
        [InlineKeyboardButton("📦 آخر الطلبات", callback_data="admin_orders")],
        [InlineKeyboardButton("⬅ رجوع", callback_data="home")],
    ]))

def admin_buttons_markup():
    # لوحة إدارة الأزرار: 👁️ ظاهر | 🚫 مخفي | ✨ زر مضاف من الأدمن
    btns = [[InlineKeyboardButton("➕ إضافة زر جديد", callback_data="admin_btn_add")]]
    btns.append([InlineKeyboardButton("🎮 أزرار الألعاب", callback_data="admin_sec_games")])
    btns.append([InlineKeyboardButton("💬 أزرار البرامج", callback_data="admin_sec_apps")])
    btns.append([InlineKeyboardButton("🌐 أزرار شركات النت", callback_data="admin_sec_inet")])
    for key in DEFAULT_MENU_BUTTONS:
        b = db.get("menu_buttons", {}).get(key, {"text": DEFAULT_MENU_BUTTONS[key], "visible": True})
        mark = "👁️" if b.get("visible", True) else "🚫"
        btns.append([InlineKeyboardButton(f"{mark} {b['text']}", callback_data=f"admin_builtin_{key}")])
    for cid, c in db.get("custom_buttons", {}).items():
        mark = "👁️" if c.get("visible", True) else "🚫"
        btns.append([InlineKeyboardButton(f"✨ {mark} {c['text']}", callback_data=f"admin_cbtn_{cid}")])
    btns.append([InlineKeyboardButton("⬅ رجوع للوحة الأدمن", callback_data="admin_panel")])
    return InlineKeyboardMarkup(btns)

def sec_games_markup():
    btns = [[InlineKeyboardButton("➕ إضافة لعبة جديدة", callback_data="admin_sec_game_add")]]
    for g, info in db.get("prices", {}).items():
        mark = "🚫" if g in db.get("hidden_games", []) else "👁️"
        custom = "✨ " if g in db.get("custom_games", []) else ""
        btns.append([InlineKeyboardButton(f"{custom}{mark} {info['الاسم']}", callback_data=f"admin_sec_game_{g}")])
    btns.append([InlineKeyboardButton("⬅ رجوع لإدارة الأزرار", callback_data="admin_buttons")])
    return InlineKeyboardMarkup(btns)

def sec_game_pkgs_markup(g):
    btns = [[InlineKeyboardButton("➕ إضافة باقة جديدة", callback_data=f"admin_sec_pkg_add_{g}")]]
    for i, (name, price) in enumerate(db["prices"][g]["باقات"].items()):
        mark = "🚫" if name in db.get("hidden_pkgs", {}).get(g, []) else "👁️"
        txt = f"{mark} {name} - {price:,} ل.س" if price > 0 else f"{mark} {name} - السعر قريبا"
        btns.append([InlineKeyboardButton(txt, callback_data=f"admin_sec_pkg_{g}_{i}")])
    btns.append([InlineKeyboardButton("⬅ رجوع للعبة", callback_data=f"admin_sec_game_{g}")])
    return InlineKeyboardMarkup(btns)

def sec_apps_markup():
    btns = [[InlineKeyboardButton("➕ إضافة تطبيق جديد", callback_data="admin_sec_app_add")]]
    for code, name in APPS.items():
        mark = "🚫" if code in db.get("apps_hidden", []) else "👁️"
        custom = "✨ " if code in db.get("custom_apps", []) else ""
        btns.append([InlineKeyboardButton(f"{custom}{mark} {name}", callback_data=f"admin_sec_app_{code}")])
    btns.append([InlineKeyboardButton("⬅ رجوع لإدارة الأزرار", callback_data="admin_buttons")])
    return InlineKeyboardMarkup(btns)

def sec_inet_markup():
    btns = [[InlineKeyboardButton("➕ إضافة شركة جديدة", callback_data="admin_sec_isp_add")]]
    for code, name in INTERNET_PROVIDERS.items():
        mark = "🚫" if code in db.get("inet_hidden", []) else "👁️"
        custom = "✨ " if code in db.get("custom_inet", []) else ""
        btns.append([InlineKeyboardButton(f"{custom}{mark} {name}", callback_data=f"admin_sec_isp_{code}")])
    btns.append([InlineKeyboardButton("⬅ رجوع لإدارة الأزرار", callback_data="admin_buttons")])
    return InlineKeyboardMarkup(btns)

def games_menu(page=0):
    # قائمة الالعاب - بتطلع بس لما يكبس شحن العاب
    keys=[g for g in db.get('prices', {}) if g not in db.get('hidden_games', [])]
    per=6
    chunk=keys[page*per:(page+1)*per]
    btns=[]
    for g in chunk:
        btns.append([InlineKeyboardButton(DEFAULT_PRICES[g]["الاسم"], callback_data=f"game_{g}")])
    nav=[]
    if page>0: nav.append(InlineKeyboardButton("⬅ السابق", callback_data=f"games_page_{page-1}"))
    if (page+1)*per < len(keys): nav.append(InlineKeyboardButton("التالي ➡", callback_data=f"games_page_{page+1}"))
    if nav: btns.append(nav)
    btns.append([InlineKeyboardButton("⬅ رجوع للقائمة الرئيسية", callback_data="home")])
    return InlineKeyboardMarkup(btns)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    if not await is_subscribed(context, uid):
        await update.message.reply_text("⚠️ للاستمرار بالبوت، لازم تشترك بقناتنا أولا 📢" + chr(10) + chr(10) + "اشترك بالقناة، بعدين اكبس تحققت.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📢 اشترك بالقناة", url=CHANNEL_URL)],[InlineKeyboardButton("✅ تحققت، اشتركت", callback_data="check_sub")]]))
        return
    if db.get("bot_paused", False) and uid != ADMIN_ID:
        await update.message.reply_text(CLOSED_MSG)
        return
    await update.message.reply_text("أهلا فيك بمتجر الشحن ⚡ اختر من الكبسات تحت 👇", reply_markup=MAIN_KEYBOARD)
    await update.message.reply_text("اختر القسم:", reply_markup=main_menu())
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data != "check_sub" and not await is_subscribed(context, q.from_user.id):
        await q.edit_message_text("⚠️ للاستمرار، لازم تشترك بقناتنا أولا 📢", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📢 اشترك بالقناة", url=CHANNEL_URL)],[InlineKeyboardButton("✅ تحققت، اشتركت", callback_data="check_sub")]]))
        return
    uid = str(q.from_user.id)
    is_admin = (q.from_user.id == ADMIN_ID)
    # البوت متوقف؟ الزباين بيشوفو رسالة مغلق، الأدمن بيكمل عادي
    if db.get("bot_paused", False) and not is_admin:
        try:
            await q.edit_message_text(CLOSED_MSG, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔄 جرّب مرة تانية", callback_data="home")]]))
        except Exception:
            pass
        return
    if data == "admin_panel":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        _t, _m = admin_panel_content()
        await q.edit_message_text(_t, reply_markup=_m)
        return
    if data == "admin_prices":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        await q.edit_message_text("💰 تعديل الأسعار\n\nاختر القسم:", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🎮 تعديل أسعار الألعاب", callback_data="admin_prices_games")],
            [InlineKeyboardButton("🌐 تعديل أسعار فواتير نت", callback_data="admin_prices_inet")],
            [InlineKeyboardButton("💬 تعديل أسعار شحن برامج", callback_data="admin_prices_apps")],
            [InlineKeyboardButton("⬅ رجوع للوحة الأدمن", callback_data="admin_panel")],
        ]))
        return
    if data == "admin_prices_games":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        btns = []
        for g, info in db["prices"].items():
            btns.append([InlineKeyboardButton(info["الاسم"], callback_data=f"admin_game_{g}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_prices")])
        await q.edit_message_text("💰 تعديل أسعار الألعاب\n\nاختر اللعبة:", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data == "admin_prices_inet":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        btns = []
        for sz, _ in INET_BILL_SIZES:
            pr = db.get("inet_prices", {}).get(f"inet_bill_{sz}", 0)
            btns.append([InlineKeyboardButton(f"🧾 فاتورة - {sz} - {pr:,} ل.س", callback_data=f"admin_inet_inet_bill_{sz}")])
        for sz, _ in INET_PACK_SIZES:
            pr = db.get("inet_prices", {}).get(f"inet_pack_{sz}", 0)
            btns.append([InlineKeyboardButton(f"📦 باقة - {sz} - {pr:,} ل.س", callback_data=f"admin_inet_inet_pack_{sz}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_prices")])
        await q.edit_message_text("🌐 تعديل أسعار فواتير نت\n\nاختر الحجم:", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data == "admin_prices_apps":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        labels = {"app_1000": "1,000 كوين", "app_5000": "5,000 كوين", "app_10000": "10,000 كوين", "app_50000": "50,000 كوين", "app_100000": "100,000 كوين"}
        btns = []
        for k, lab in labels.items():
            pr = db.get("app_prices", {}).get(k, 0)
            btns.append([InlineKeyboardButton(f"💬 {lab} - {pr:,} ل.س", callback_data=f"admin_app_{k}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_prices")])
        await q.edit_message_text("💬 تعديل أسعار شحن برامج\n\nاختر الباقة (سعر واحد لكل التطبيقات):", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data.startswith("admin_inet_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        key = data.replace("admin_inet_", "", 1)
        context.user_data["admin_kind"] = "inet"
        context.user_data["admin_key"] = key
        context.user_data["step"] = "wait_setprice_btn"
        old_price = db.get("inet_prices", {}).get(key, 0)
        await q.edit_message_text(f"🌐 تعديل سعر النت\n\n📦 {key}\n💰 الحالي: {old_price:,} ل.س\n\n✍️ ابعت السعر الجديد:")
        try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب السعر الجديد هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
        except: pass
        return
    if data.startswith("admin_app_app_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        key = data.replace("admin_app_", "", 1)
        context.user_data["admin_kind"] = "app"
        context.user_data["admin_key"] = key
        context.user_data["step"] = "wait_setprice_btn"
        old_price = db.get("app_prices", {}).get(key, 0)
        await q.edit_message_text(f"💬 تعديل سعر شحن برامج\n\n📦 {key}\n💰 الحالي: {old_price:,} ل.س\n\n✍️ ابعت السعر الجديد:")
        try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب السعر الجديد هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
        except: pass
        return
        btns = []
        for g, info in db["prices"].items():
            btns.append([InlineKeyboardButton(info["الاسم"], callback_data=f"admin_game_{g}")])
        btns.append([InlineKeyboardButton("⬅ رجوع للوحة الأدمن", callback_data="admin_panel")])
        await q.edit_message_text("💰 تعديل الأسعار\n\nاختر اللعبة:", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data.startswith("admin_game_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        game = data.replace("admin_game_", "", 1)
        info = db["prices"].get(game)
        if not info:
            await q.answer("اللعبة مو موجودة", show_alert=True); return
        btns = []
        for pkg_name, price in info["باقات"].items():
            btns.append([InlineKeyboardButton(f"{pkg_name} - {price:,} ل.س", callback_data=f"admin_pkg_{game}_{pkg_name}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_prices")])
        await q.edit_message_text(f"💰 {info['الاسم']}\n\nاختر الباقة لتعديل سعرها:", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data.startswith("admin_pkg_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_pkg_", "", 1)
        game = None; pkg_name = None
        for g in sorted(db["prices"].keys(), key=len, reverse=True):
            if rest.startswith(g + "_"):
                game = g; pkg_name = rest[len(g)+1:]; break
        if game is None:
            await q.answer("الباقة مو موجودة", show_alert=True); return
        old_price = db["prices"][game]["باقات"].get(pkg_name, 0)
        context.user_data["admin_kind"] = "game"
        context.user_data["admin_game"] = game
        context.user_data["admin_pkg"] = pkg_name
        context.user_data["step"] = "wait_setprice_btn"
        await q.edit_message_text(f"💰 تعديل السعر\n\n🎮 {db['prices'][game]['الاسم']}\n📦 {pkg_name}\n💰 السعر الحالي: {old_price:,} ل.س\n\n✍️ ابعت السعر الجديد هون (رقم بس، مثال: 170):")
        try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب السعر الجديد هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
        except: pass
        return
    if data == "admin_orders":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        txt2 = "📦 آخر 10 طلبات:\n"
        for o in list(db["orders"].values())[-10:]:
            txt2 += f"#{o['id']} - {o['pkg']} - {o['game_id']} - {o['status']}\n"
        await q.edit_message_text(txt2 or "لا يوجد طلبات", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ رجوع", callback_data="admin_panel")]]))
        return

    # ---------- إيقاف / تشغيل البوت ----------
    if data in ("admin_bot_pause", "admin_bot_resume"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        db["bot_paused"] = (data == "admin_bot_pause"); save(db)
        _t, _m = admin_panel_content()
        if db["bot_paused"]:
            _msg = "🔴 تم إيقاف البوت 😴\nالزباين رح يشوفو رسالة إنو المتجر مغلق."
        else:
            _msg = "🟢 تم تشغيل البوت ✅\nصار يستقبل طلبات من جديد."
        await q.edit_message_text(_msg + "\n\n" + _t, reply_markup=_m)
        return
    # ---------- إدارة الأزرار (القائمة الرئيسية) ----------
    if data == "admin_buttons":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        await q.edit_message_text("🔘 إدارة الأزرار\n\nكبس على أي زر لتعديله:\n👁️ = ظاهر للزباين | 🚫 = مخفي\n✨ = زر أضفته انت (بينحذف)\nالأزرار الأساسية ما بتنحذف، بس بتنخفي وبيتغير اسمها", reply_markup=admin_buttons_markup())
        return
    if data == "admin_btn_add":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["step"] = "wait_btn_name"
        await q.edit_message_text("➕ إضافة زر جديد\n\n✍️ ابعت اسم الزر الجديد هون، مثال:\nعروض اليوم 🎁", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
        return
    if data == "admin_btn_add_text":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["admin_btn_kind"] = "text"
        context.user_data["step"] = "wait_btn_content"
        await q.edit_message_text("💬 شو بدك يطلع للزبون لما يكبس الزر؟\n\n✍️ ابعت الرسالة هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
        return
    if data == "admin_btn_add_link":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["admin_btn_kind"] = "link"
        context.user_data["step"] = "wait_btn_content"
        await q.edit_message_text("🔗 ابعت رابط الزر هون، مثال:\nhttps://t.me/sultan_top", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
        return
    if data.startswith("admin_builtin_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_builtin_", "", 1)
        if rest.startswith("rename_"):
            key = rest.replace("rename_", "", 1)
            context.user_data["admin_btn_key"] = key
            context.user_data["step"] = "wait_builtin_name"
            await q.edit_message_text(f"✏️ تغيير اسم الزر\n\nالاسم الحالي: {db['menu_buttons'][key]['text']}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
            return
        if rest.startswith("toggle_"):
            key = rest.replace("toggle_", "", 1)
            b = db["menu_buttons"][key]
            b["visible"] = not b.get("visible", True); save(db)
            state = "صار ظاهر ✅" if b["visible"] else "صار مخفي 🚫"
            await q.edit_message_text(f"{state}\n\n🔘 {b['text']}", reply_markup=admin_buttons_markup())
            return
        key = rest
        b = db["menu_buttons"][key]
        state = "ظاهر 👁️" if b.get("visible", True) else "مخفي 🚫"
        await q.edit_message_text(f"🔘 {b['text']}\nالحالة: {state}\nنوعه: زر أساسي (ما بينحذف)\n\nشو بدك تعمل فيه؟", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_builtin_rename_{key}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_builtin_toggle_{key}")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="admin_buttons")],
        ]))
        return
    if data.startswith("admin_cbtn_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_cbtn_", "", 1)
        if rest.startswith("rename_"):
            cid = rest.replace("rename_", "", 1)
            context.user_data["admin_cbtn_id"] = cid
            context.user_data["step"] = "wait_cbtn_name"
            await q.edit_message_text(f"✏️ تغيير اسم الزر\n\nالاسم الحالي: {db['custom_buttons'][cid]['text']}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
            return
        if rest.startswith("content_"):
            cid = rest.replace("content_", "", 1)
            context.user_data["admin_cbtn_id"] = cid
            context.user_data["step"] = "wait_cbtn_content"
            c = db["custom_buttons"][cid]
            lbl = "الرسالة" if c.get("kind") != "link" else "الرابط"
            await q.edit_message_text(f"💬 تغيير {lbl}\n\nالحالي: {c['content']}\n\n✍️ ابعت الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")]]))
            return
        if rest.startswith("toggle_"):
            cid = rest.replace("toggle_", "", 1)
            c = db["custom_buttons"][cid]
            c["visible"] = not c.get("visible", True); save(db)
            state = "صار ظاهر ✅" if c["visible"] else "صار مخفي 🚫"
            await q.edit_message_text(f"{state}\n\n✨ {c['text']}", reply_markup=admin_buttons_markup())
            return
        if rest.startswith("delconfirm_"):
            cid = rest.replace("delconfirm_", "", 1)
            name = db["custom_buttons"].pop(cid, {}).get("text", "")
            save(db)
            await q.edit_message_text(f"تم حذف الزر 🗑️\n\n{name}", reply_markup=admin_buttons_markup())
            return
        if rest.startswith("del_"):
            cid = rest.replace("del_", "", 1)
            c = db["custom_buttons"][cid]
            await q.edit_message_text(f"🗑️ متأكد بدك تحذف الزر؟\n\n✨ {c['text']}", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ إيه، احذفه", callback_data=f"admin_cbtn_delconfirm_{cid}")],
                [InlineKeyboardButton("❌ لا، تراجع", callback_data="admin_buttons")],
            ]))
            return
        cid = rest
        c = db["custom_buttons"][cid]
        state = "ظاهر 👁️" if c.get("visible", True) else "مخفي 🚫"
        kind_lbl = "رسالة نصية 💬" if c.get("kind") != "link" else "رابط 🔗"
        await q.edit_message_text(f"✨ {c['text']}\nالحالة: {state}\nالنوع: {kind_lbl}\nالمحتوى: {c['content']}\n\nشو بدك تعمل فيه؟", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_cbtn_rename_{cid}")],
            [InlineKeyboardButton("💬 تغيير الرسالة / الرابط", callback_data=f"admin_cbtn_content_{cid}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_cbtn_toggle_{cid}")],
            [InlineKeyboardButton("🗑️ حذف الزر", callback_data=f"admin_cbtn_del_{cid}")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="admin_buttons")],
        ]))
        return
    if data.startswith("cbtn_"):
        cid = data.replace("cbtn_", "", 1)
        c = db.get("custom_buttons", {}).get(cid)
        if not c or not c.get("visible", True):
            await q.answer("الزر مو متوفر حالياً", show_alert=True); return
        if c.get("kind") == "link":
            await q.answer("افتح الرابط", show_alert=True); return
        try:
            await context.bot.send_message(q.from_user.id, c["content"], reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ رجوع للقائمة", callback_data="home")]]))
        except Exception as e:
            print("cbtn send error", e)
        await q.answer()
        return
    if data == "guide":
        await q.edit_message_text(
            '👋 أهلا وسهلا فيك، نورتنا 🤍\n\nاذا أول مرة بتستخدم البوت، لا تاكل هم، الشرح كلو هون 👇\n\n━━━━━━━━━━━━━━\n💰 أول شي: كيف تشحن محفظتك؟\n━━━━━━━━━━━━━━\n1️⃣ اكبس 💰 محفظتي - بنكي\n2️⃣ اكبس ➕ شحن المحفظة\n3️⃣ ابعت المبلغ اللي بدك تشحنو، مثال: 500000\n4️⃣ حوّل المبلغ على الحساب اللي بيطلعلك\n5️⃣ ابعت صورة إشعار الحوالة\n6️⃣ بس نأكد الحوالة، بينضاف الرصيد لمحفظتك دغري ✅\n\n💡 ليش المحفظة؟ لأنو بعدها كل طلباتك بتم بضغطة وحدة، بلا تحويل وبلا إشعار!\n\n━━━━━━━━━━━━━━\n🎮 كيف تشحن لعبة؟\n━━━━━━━━━━━━━━\n1️⃣ اكبس 🎮 شحن العاب\n2️⃣ اختر اللعبة، مثال: ببجي موبايل\n3️⃣ اختر الباقة، مثال: 60 شدة\n4️⃣ ابعت ID اللاعب تبعك\n5️⃣ اذا عندك رصيد بالمحفظة بيكفي 👈 بيخصم اوتوماتيك وبيتم طلبك ✅\n6️⃣ اذا ما عندك رصيد 👈 حوّل المبلغ على الحساب اللي بيطلعلك وابعت صورة الإشعار\n\n━━━━━━━━━━━━━━\n💬 كيف تشحن برنامج؟\n━━━━━━━━━━━━━━\nنفس طريقة اللعبة بالضبط:\n💬 شحن برامج ← اختر التطبيق ← اختر الباقة ← ابعت ID حسابك\n\n━━━━━━━━━━━━━━\n🌐 كيف تدفع فاتورة نت؟\n━━━━━━━━━━━━━━\n1️⃣ اكبس 🌐 فواتير نت\n2️⃣ اختر شركة النت\n3️⃣ اختر 🧾 دفع فاتورة أو 📦 شحن باقة أو 💳 تغذية رصيد\n4️⃣ اختر حجم الاشتراك، بيطلعلك السعر قدامو\n5️⃣ ابعت رقم الهاتف / رقم الاشتراك\n6️⃣ ادفع من المحفظة اوتوماتيك، أو حوّل وابعت إشعار متل قبل\n\n━━━━━━━━━━━━━━\n⏳ كيف بتم العملية؟\n━━━━━━━━━━━━━━\n✅ بس يوصلك رقم الطلب #... معناها طلبك وصلنا\n⏳ بننفذو خلال 10 - 30 دقيقة\n📦 فيك تتابعو من زر 📦 طلباتي\n💰 وفيك تشوف رصيدك من زر 💰 محفظتي\n💬 وأي سؤال، اكبس 💬 تواصل مع الدعم ونحنا بخدمتك 🙏',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 شحن العاب", callback_data="games_home")],
                [InlineKeyboardButton("💰 محفظتي - بنكي", callback_data="wallet_home")],
                [InlineKeyboardButton("⬅ رجوع للقائمة", callback_data="home")],
            ]))
        return

    # ---------- إدارة أزرار الأقسام ----------
    if data == "admin_sec_games":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        await q.edit_message_text("🎮 أزرار الألعاب\n\nكبس على أي لعبة لتعديلها أو إدارة باقاتها:\n👁️ ظاهرة | 🚫 مخفية | ✨ أضفتها انت", reply_markup=sec_games_markup())
        return
    if data == "admin_sec_apps":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        await q.edit_message_text("💬 أزرار البرامج\n\nكبس على أي تطبيق لتعديله:\n👁️ ظاهر | 🚫 مخفي | ✨ أضفته انت", reply_markup=sec_apps_markup())
        return
    if data == "admin_sec_inet":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        await q.edit_message_text("🌐 أزرار شركات النت\n\nكبس على أي شركة لتعديلها:\n👁️ ظاهرة | 🚫 مخفية | ✨ أضفتها انت", reply_markup=sec_inet_markup())
        return
    # --- الألعاب ---
    if data == "admin_sec_game_add":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["step"] = "wait_sec_game_name"
        await q.edit_message_text("➕ إضافة لعبة جديدة\n\n✍️ ابعت اسم اللعبة، مثال:\n🎮 كول أوف ديوتي موبايل", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_games")]]))
        return
    if data.startswith("admin_sec_game_pkgs_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        g = data.replace("admin_sec_game_pkgs_", "", 1)
        if g not in db.get("prices", {}):
            await q.answer("اللعبة مو موجودة", show_alert=True); return
        await q.edit_message_text(f"📦 باقات: {db['prices'][g]['الاسم']}\n\nكبس على أي باقة لتعديلها:", reply_markup=sec_game_pkgs_markup(g))
        return
    if data.startswith("admin_sec_game_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_sec_game_", "", 1)
        if rest.startswith("rename_"):
            g = rest.replace("rename_", "", 1)
            context.user_data["admin_sec_key"] = g
            context.user_data["step"] = "wait_rename_game"
            await q.edit_message_text(f"✏️ تغيير اسم اللعبة\n\nالحالي: {db['prices'][g]['الاسم']}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_games")]]))
            return
        if rest.startswith("toggle_"):
            g = rest.replace("toggle_", "", 1)
            if g in db["hidden_games"]: db["hidden_games"].remove(g)
            else: db["hidden_games"].append(g)
            save(db)
            state = "صارت ظاهرة ✅" if g not in db["hidden_games"] else "صارت مخفية 🚫"
            await q.edit_message_text(f"{state}\n\n🎮 {db['prices'][g]['الاسم']}", reply_markup=sec_games_markup())
            return
        if rest.startswith("delconfirm_"):
            g = rest.replace("delconfirm_", "", 1)
            name = db["prices"].pop(g, {}).get("الاسم", "")
            if g in db["custom_games"]: db["custom_games"].remove(g)
            if g in db["hidden_games"]: db["hidden_games"].remove(g)
            db.get("hidden_pkgs", {}).pop(g, None)
            save(db)
            await q.edit_message_text(f"تم حذف اللعبة 🗑️\n\n{name}", reply_markup=sec_games_markup())
            return
        if rest.startswith("del_"):
            g = rest.replace("del_", "", 1)
            await q.edit_message_text(f"🗑️ متأكد بدك تحذف اللعبة؟\n\n🎮 {db['prices'][g]['الاسم']}\nرح تنحذف مع كل باقاتها!", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ إيه، احذفها", callback_data=f"admin_sec_game_delconfirm_{g}")],
                [InlineKeyboardButton("❌ لا، تراجع", callback_data="admin_sec_games")],
            ]))
            return
        g = rest
        if g not in db.get("prices", {}):
            await q.answer("اللعبة مو موجودة", show_alert=True); return
        state = "ظاهرة 👁️" if g not in db.get("hidden_games", []) else "مخفية 🚫"
        btns = [
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_sec_game_rename_{g}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_sec_game_toggle_{g}")],
            [InlineKeyboardButton("📦 إدارة الباقات", callback_data=f"admin_sec_game_pkgs_{g}")],
        ]
        if g in db.get("custom_games", []):
            btns.append([InlineKeyboardButton("🗑️ حذف اللعبة", callback_data=f"admin_sec_game_del_{g}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_sec_games")])
        await q.edit_message_text(f"🎮 {db['prices'][g]['الاسم']}\nالحالة: {state}\nعدد الباقات: {len(db['prices'][g]['باقات'])}\n\nشو بدك تعمل فيها؟", reply_markup=InlineKeyboardMarkup(btns))
        return
    # --- باقات الألعاب ---
    if data.startswith("admin_sec_pkg_add_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        g = data.replace("admin_sec_pkg_add_", "", 1)
        context.user_data["admin_sec_key"] = g
        context.user_data["step"] = "wait_sec_pkg_name"
        await q.edit_message_text(f"➕ إضافة باقة جديدة لـ {db['prices'][g]['الاسم']}\n\n✍️ ابعت اسم الباقة، مثال:\n120 شدة", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data=f"admin_sec_game_pkgs_{g}")]]))
        return
    if data.startswith("admin_sec_pkg_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_sec_pkg_", "", 1)
        def _resolve_pkg(rest):
            for act in ("delconfirm_", "rename_", "price_", "toggle_", "del_"):
                if rest.startswith(act):
                    tail = rest[len(act):]
                    g, idx = tail.rsplit("_", 1)
                    return act, g, int(idx)
            g, idx = rest.rsplit("_", 1)
            return "", g, int(idx)
        act, g, idx = _resolve_pkg(rest)
        pkgs = list(db["prices"][g]["باقات"].items())
        if idx < 0 or idx >= len(pkgs):
            await q.answer("الباقة مو موجودة", show_alert=True); return
        pkg_name, pkg_price = pkgs[idx]
        if act == "rename_":
            context.user_data["admin_sec_key"] = g
            context.user_data["admin_sec_idx"] = idx
            context.user_data["step"] = "wait_rename_pkg"
            await q.edit_message_text(f"✏️ تغيير اسم الباقة\n\nالحالي: {pkg_name}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data=f"admin_sec_game_pkgs_{g}")]]))
            return
        if act == "price_":
            context.user_data["admin_sec_key"] = g
            context.user_data["admin_sec_idx"] = idx
            context.user_data["step"] = "wait_pkg_price"
            await q.edit_message_text(f"💰 تغيير سعر الباقة\n\n{pkg_name}\nالسعر الحالي: {pkg_price:,} ل.س\n\n✍️ ابعت السعر الجديد هون (رقم بس):", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data=f"admin_sec_game_pkgs_{g}")]]))
            return
        if act == "toggle_":
            hidden = db.setdefault("hidden_pkgs", {}).setdefault(g, [])
            if pkg_name in hidden: hidden.remove(pkg_name)
            else: hidden.append(pkg_name)
            save(db)
            state = "صارت ظاهرة ✅" if pkg_name not in hidden else "صارت مخفية 🚫"
            await q.edit_message_text(f"{state}\n\n📦 {pkg_name}", reply_markup=sec_game_pkgs_markup(g))
            return
        if act == "delconfirm_":
            db["prices"][g]["باقات"].pop(pkg_name, None)
            hidden = db.setdefault("hidden_pkgs", {}).setdefault(g, [])
            if pkg_name in hidden: hidden.remove(pkg_name)
            save(db)
            await q.edit_message_text(f"تم حذف الباقة 🗑️\n\n{pkg_name}", reply_markup=sec_game_pkgs_markup(g))
            return
        if act == "del_":
            await q.edit_message_text(f"🗑️ متأكد بدك تحذف الباقة؟\n\n📦 {pkg_name}", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ إيه، احذفها", callback_data=f"admin_sec_pkg_delconfirm_{g}_{idx}")],
                [InlineKeyboardButton("❌ لا، تراجع", callback_data=f"admin_sec_game_pkgs_{g}")],
            ]))
            return
        state = "ظاهرة 👁️" if pkg_name not in db.get("hidden_pkgs", {}).get(g, []) else "مخفية 🚫"
        await q.edit_message_text(f"📦 {pkg_name}\nاللعبة: {db['prices'][g]['الاسم']}\nالسعر: {pkg_price:,} ل.س\nالحالة: {state}\n\nشو بدك تعمل فيها؟", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_sec_pkg_rename_{g}_{idx}")],
            [InlineKeyboardButton("💰 تغيير السعر", callback_data=f"admin_sec_pkg_price_{g}_{idx}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_sec_pkg_toggle_{g}_{idx}")],
            [InlineKeyboardButton("🗑️ حذف الباقة", callback_data=f"admin_sec_pkg_del_{g}_{idx}")],
            [InlineKeyboardButton("⬅ رجوع", callback_data=f"admin_sec_game_pkgs_{g}")],
        ]))
        return
    # --- البرامج ---
    if data == "admin_sec_app_add":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["step"] = "wait_sec_app_name"
        await q.edit_message_text("➕ إضافة تطبيق جديد\n\n✍️ ابعت اسم التطبيق، مثال:\nTikTok Live", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_apps")]]))
        return
    if data.startswith("admin_sec_app_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_sec_app_", "", 1)
        if rest.startswith("rename_"):
            code = rest.replace("rename_", "", 1)
            context.user_data["admin_sec_key"] = code
            context.user_data["step"] = "wait_rename_app"
            await q.edit_message_text(f"✏️ تغيير اسم التطبيق\n\nالحالي: {APPS[code]}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_apps")]]))
            return
        if rest.startswith("toggle_"):
            code = rest.replace("toggle_", "", 1)
            if code in db["apps_hidden"]: db["apps_hidden"].remove(code)
            else: db["apps_hidden"].append(code)
            db["apps_names"][code]["visible"] = code not in db["apps_hidden"]
            save(db)
            state = "صار ظاهر ✅" if code not in db["apps_hidden"] else "صار مخفي 🚫"
            await q.edit_message_text(f"{state}\n\n💬 {APPS[code]}", reply_markup=sec_apps_markup())
            return
        if rest.startswith("delconfirm_"):
            code = rest.replace("delconfirm_", "", 1)
            name = APPS.pop(code, "")
            db["apps_names"].pop(code, None)
            if code in db["custom_apps"]: db["custom_apps"].remove(code)
            if code in db["apps_hidden"]: db["apps_hidden"].remove(code)
            save(db)
            await q.edit_message_text(f"تم حذف التطبيق 🗑️\n\n{name}", reply_markup=sec_apps_markup())
            return
        if rest.startswith("del_"):
            code = rest.replace("del_", "", 1)
            await q.edit_message_text(f"🗑️ متأكد بدك تحذف التطبيق؟\n\n💬 {APPS[code]}", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ إيه، احذفه", callback_data=f"admin_sec_app_delconfirm_{code}")],
                [InlineKeyboardButton("❌ لا، تراجع", callback_data="admin_sec_apps")],
            ]))
            return
        code = rest
        if code not in APPS:
            await q.answer("التطبيق مو موجود", show_alert=True); return
        state = "ظاهر 👁️" if code not in db.get("apps_hidden", []) else "مخفي 🚫"
        btns = [
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_sec_app_rename_{code}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_sec_app_toggle_{code}")],
        ]
        if code in db.get("custom_apps", []):
            btns.append([InlineKeyboardButton("🗑️ حذف التطبيق", callback_data=f"admin_sec_app_del_{code}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_sec_apps")])
        await q.edit_message_text(f"💬 {APPS[code]}\nالحالة: {state}\n\nشو بدك تعمل فيه؟", reply_markup=InlineKeyboardMarkup(btns))
        return
    # --- شركات النت ---
    if data == "admin_sec_isp_add":
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        context.user_data["step"] = "wait_sec_inet_name"
        await q.edit_message_text("➕ إضافة شركة نت جديدة\n\n✍️ ابعت اسم الشركة، مثال:\nنور نت", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_inet")]]))
        return
    if data.startswith("admin_sec_isp_"):
        if not is_admin:
            await q.answer("للأدمن بس", show_alert=True); return
        rest = data.replace("admin_sec_isp_", "", 1)
        if rest.startswith("rename_"):
            code = rest.replace("rename_", "", 1)
            context.user_data["admin_sec_key"] = code
            context.user_data["step"] = "wait_rename_inet"
            await q.edit_message_text(f"✏️ تغيير اسم الشركة\n\nالحالي: {INTERNET_PROVIDERS[code]}\n\n✍️ ابعت الاسم الجديد هون:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="admin_sec_inet")]]))
            return
        if rest.startswith("toggle_"):
            code = rest.replace("toggle_", "", 1)
            if code in db["inet_hidden"]: db["inet_hidden"].remove(code)
            else: db["inet_hidden"].append(code)
            db["inet_names"][code]["visible"] = code not in db["inet_hidden"]
            save(db)
            state = "صارت ظاهرة ✅" if code not in db["inet_hidden"] else "صارت مخفية 🚫"
            await q.edit_message_text(f"{state}\n\n🌐 {INTERNET_PROVIDERS[code]}", reply_markup=sec_inet_markup())
            return
        if rest.startswith("delconfirm_"):
            code = rest.replace("delconfirm_", "", 1)
            name = INTERNET_PROVIDERS.pop(code, "")
            db["inet_names"].pop(code, None)
            if code in db["custom_inet"]: db["custom_inet"].remove(code)
            if code in db["inet_hidden"]: db["inet_hidden"].remove(code)
            save(db)
            await q.edit_message_text(f"تم حذف الشركة 🗑️\n\n{name}", reply_markup=sec_inet_markup())
            return
        if rest.startswith("del_"):
            code = rest.replace("del_", "", 1)
            await q.edit_message_text(f"🗑️ متأكد بدك تحذف الشركة؟\n\n🌐 {INTERNET_PROVIDERS[code]}", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ إيه، احذفها", callback_data=f"admin_sec_isp_delconfirm_{code}")],
                [InlineKeyboardButton("❌ لا، تراجع", callback_data="admin_sec_inet")],
            ]))
            return
        code = rest
        if code not in INTERNET_PROVIDERS:
            await q.answer("الشركة مو موجودة", show_alert=True); return
        state = "ظاهرة 👁️" if code not in db.get("inet_hidden", []) else "مخفية 🚫"
        btns = [
            [InlineKeyboardButton("✏️ تغيير الاسم", callback_data=f"admin_sec_isp_rename_{code}")],
            [InlineKeyboardButton("👁️ إخفاء / إظهار", callback_data=f"admin_sec_isp_toggle_{code}")],
        ]
        if code in db.get("custom_inet", []):
            btns.append([InlineKeyboardButton("🗑️ حذف الشركة", callback_data=f"admin_sec_isp_del_{code}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="admin_sec_inet")])
        await q.edit_message_text(f"🌐 {INTERNET_PROVIDERS[code]}\nالحالة: {state}\n\nشو بدك تعمل فيه؟", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data == "home":
        await q.edit_message_text("أهلا فيك بمتجر الشحن ⚡\n\nاختر القسم:", reply_markup=main_menu())
        return


    if data == "apps_home":
        await q.edit_message_text("💬 شحن برامج - شات ولايف\n\nاختر التطبيق:", reply_markup=apps_menu(0))
        return
    if data.startswith("apps_page_"):
        p=int(data.replace("apps_page_",""))
        await q.edit_message_text("💬 شحن برامج - شات ولايف\n\nاختر التطبيق:", reply_markup=apps_menu(p))
        return
    if data.startswith("app_pkg_"):
        _, code, pkg = data.split("_", 2) if False else (None,None,None)
        # صيغة app_pkg_CODE_PKG - نفكها يدويا لان اسم الباقة فيه مسافات
        rest=data.replace("app_pkg_","")
        # الكود هو اول كلمة بدون مسافة، الباقي باقة
        code = None; pkg = None
        for k in sorted(APPS.keys(), key=len, reverse=True):
            if rest.startswith(k + "_"):
                code = k; pkg = rest[len(k)+1:]; break
        if code is None:
            await q.answer("التطبيق مو موجود", show_alert=True); return
        context.user_data["game"]="شحن برامج"
        context.user_data["pkg"]=f"{APPS.get(code,code)} - {pkg}"
        context.user_data["price"]=0
        context.user_data["step"]="wait_app_id"
        try:
            await context.bot.send_message(q.from_user.id, "⌨️ اكتب الـ ID هون 👇", reply_markup=ASK_ID_KEYBOARD)
        except: pass
        context.user_data["app_name"]=APPS.get(code,code)
        await q.edit_message_text(f"💬 اخترت: {APPS.get(code,code)} - {pkg}\n\n📝 ابعت الـ ID تبعك بالتطبيق:")
        return
    if data.startswith("app_") and not data.startswith("app_pkg_"):
        code=data.replace("app_","")
        if code not in APPS or code in db.get("apps_hidden", []):
            await q.answer("التطبيق مو متوفر حالياً", show_alert=True); return
        name=APPS.get(code,code)
        btns=[]
        for pkg in ["1,000 كوين","5,000 كوين","10,000 كوين","50,000 كوين","100,000 كوين","مبلغ مخصص"]:
            btns.append([InlineKeyboardButton(pkg, callback_data=f"app_pkg_{code}_{pkg}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="apps_home")])
        await q.edit_message_text(f"💬 {name}\nاختر الباقة:", reply_markup=InlineKeyboardMarkup(btns))
        return

    if data == "check_sub":
        if await is_subscribed(context, q.from_user.id):
            await q.edit_message_text("✅ اهلا فيك، تم التأكد من اشتراكك بالقناة 🎉", reply_markup=main_menu())
        else:
            await q.answer("لسا ما اشتركت بالقناة! اشترك اولا", show_alert=True)
        return
    if data == "games_home":
        await q.edit_message_text("🎮 شحن العاب\n\nاختر القسم:", reply_markup=games_menu(0))
        return
    if data.startswith("games_page_"):
        p=int(data.replace("games_page_",""))
        await q.edit_message_text("🎮 شحن العاب\n\nاختر القسم:", reply_markup=games_menu(p))
        return
    if data == "internet_home":
        # صفحة 1 من مزودين النت
        await q.edit_message_text("🌐 فواتير نت - تسديد انترنت\n\nاختر شركة النت:", reply_markup=internet_menu(0))
        return
    if data.startswith("inet_page_"):
        p=int(data.replace("inet_page_",""))
        await q.edit_message_text("🌐 فواتير نت - تسديد انترنت\n\nاختر شركة النت:", reply_markup=internet_menu(p))
        return
    if data.startswith("inet_") and not data.startswith("inet_page_"):
        # صيغ: inet_COMPANY | inet_bill_COMPANY | inet_pack_COMPANY | inet_topup_COMPANY | inet_billpkg_COMPANY_SIZE | inet_packpkg_COMPANY_SIZE
        rest=data.replace("inet_","")
        if rest.startswith("bill_"):
            code=rest.replace("bill_","")
            name=INTERNET_PROVIDERS.get(code,code)
            btns=[]
            for sz,pr in INET_BILL_SIZES:
                txt=f"{sz}\n💰 {pr:,} ل.س" if pr>0 else f"{sz}\n💰 السعر قريبا"
                btns.append([InlineKeyboardButton(txt, callback_data=f"inet_billpkg_{code}_{sz.replace(' ','')}")])
            btns.append([InlineKeyboardButton("⬅ رجوع", callback_data=f"inet_{code}")])
            await q.edit_message_text(f"🌐 {name}\n🧾 دفع فاتورة\nاختر حجم الاشتراك:", reply_markup=InlineKeyboardMarkup(btns))
            return
        if rest.startswith("pack_"):
            code=rest.replace("pack_","")
            name=INTERNET_PROVIDERS.get(code,code)
            btns=[]
            for sz,pr in INET_PACK_SIZES:
                txt=f"{sz}\n💰 {pr:,} ل.س" if pr>0 else f"{sz}\n💰 السعر قريبا"
                btns.append([InlineKeyboardButton(txt, callback_data=f"inet_packpkg_{code}_{sz.replace(' ','')}")])
            btns.append([InlineKeyboardButton("⬅ رجوع", callback_data=f"inet_{code}")])
            await q.edit_message_text(f"🌐 {name}\n📦 شحن باقة\nاختر حجم الباقة:", reply_markup=InlineKeyboardMarkup(btns))
            return
        if rest.startswith("topup_"):
            code=rest.replace("topup_","")
            name=INTERNET_PROVIDERS.get(code,code)
            context.user_data["game"]="فواتير نت"
            context.user_data["pkg"]=f"تغذية رصيد - {name}"
            context.user_data["price"]=0
            context.user_data["step"]="wait_inet_topup_phone"
            context.user_data["inet_provider"]=name
            context.user_data["inet_type"]="تغذية رصيد"
            await q.edit_message_text(f"🌐 {name}\n💳 تغذية رصيد\n\n📱 ابعت رقم الهاتف:")
            try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب رقم الهاتف هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
            except: pass
            return
        if rest.startswith("billpkg_"):
            _, code, sz = rest.replace("billpkg_","").split("_",2) if False else (None,None,None)
            # rest = billpkg_CODE_SIZE  SIZE بدون مسافة مثل K512
            tmp=rest.replace("billpkg_","")
            code, sz = tmp.rsplit("_",1) if "_" in tmp else (tmp,"")
            # code may contain _ like syriatel_kaziye -> rsplit fails, نحلها بالبحث عن الشركات
            for k in INTERNET_PROVIDERS:
                if tmp.startswith(k+"_"):
                    code=k; sz=tmp[len(k)+1:]; break
            name=INTERNET_PROVIDERS.get(code,code)
            context.user_data["game"]="فواتير نت"; context.user_data["pkg"]=f"دفع فاتورة - {name} - {sz}"; context.user_data["price"]=0; context.user_data["step"]="wait_inet_phone"; context.user_data["inet_provider"]=name; context.user_data["inet_type"]="دفع فاتورة"; context.user_data["inet_size"]=sz
            await q.edit_message_text(f"🌐 {name}\n🧾 دفع فاتورة - {sz}\n\n📱 ابعت رقم الهاتف:")
            try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب رقم الهاتف هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
            except: pass
            return
        if rest.startswith("packpkg_"):
            tmp=rest.replace("packpkg_","")
            for k in INTERNET_PROVIDERS:
                if tmp.startswith(k+"_"):
                    code=k; sz=tmp[len(k)+1:]; break
            else: code,sz=tmp,""
            name=INTERNET_PROVIDERS.get(code,code)
            context.user_data["game"]="فواتير نت"; context.user_data["pkg"]=f"شحن باقة - {name} - {sz}"; context.user_data["price"]=0; context.user_data["step"]="wait_inet_phone"; context.user_data["inet_provider"]=name; context.user_data["inet_type"]="شحن باقة"; context.user_data["inet_size"]=sz
            await q.edit_message_text(f"🌐 {name}\n📦 شحن باقة - {sz}\n\n📱 ابعت رقم الهاتف:")
            try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب رقم الهاتف هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
            except: pass
            return
        # اختيار شركة - يطلع 3 ازرار
        code=rest
        if code not in INTERNET_PROVIDERS or code in db.get("inet_hidden", []):
            await q.answer("الشركة مو متوفرة حالياً", show_alert=True); return
        name=INTERNET_PROVIDERS.get(code,code)
        await q.edit_message_text(f"🌐 {name}\n\nاختر الخدمة:", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🧾 دفع الفاتورة", callback_data=f"inet_bill_{code}")],
            [InlineKeyboardButton("📦 شحن باقة", callback_data=f"inet_pack_{code}")],
            [InlineKeyboardButton("💳 تغذية رصيد", callback_data=f"inet_topup_{code}")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="internet_home")],
        ]))
        return
    if data.startswith("page_"):
        p=int(data.replace("page_",""))
        await q.edit_message_text("أهلا فيك بمتجر الشحن ⚡\n\nاختر القسم:", reply_markup=main_menu(p))
        return
    if data.startswith("game_"):
        game = data.replace("game_", "")
        if game not in db.get("prices", {}):
            await q.answer("اللعبة مو متوفرة", show_alert=True); return
        info = db["prices"][game]
        btns = []
        for name, price in info["باقات"].items():
            if name in db.get("hidden_pkgs", {}).get(game, []): continue
            txt = f"{name} - {price:,} ل.س" if price>0 else f"{name} - السعر قريبا"
            btns.append([InlineKeyboardButton(txt, callback_data=f"pkg_{game}_{name}")])
        btns.append([InlineKeyboardButton("⬅ رجوع", callback_data="home")])
        await q.edit_message_text(f"🎮 {info['الاسم']}\nاختر الباقة:", reply_markup=InlineKeyboardMarkup(btns))
        return
    if data.startswith("pkg_"):
        rest = data.replace("pkg_", "", 1)
        game = None; pkg = None
        # أطول اسم لعبة أولاً حتى pubg_vn ما تنقصم غلط
        for g in sorted(db["prices"].keys(), key=len, reverse=True):
            if rest.startswith(g + "_"):
                game = g; pkg = rest[len(g)+1:]; break
        if game is None:
            await q.answer("الباقة مو موجودة", show_alert=True); return
        price = db["prices"][game]["باقات"].get(pkg, 0)
        if pkg in db.get("hidden_pkgs", {}).get(game, []):
            await q.answer("الباقة مو متوفرة حالياً", show_alert=True); return
        if price <= 0:
            await q.answer("⏳ هالباقة لسا ما تحدد سعرها، تواصل مع الدعم", show_alert=True); return
        context.user_data["game"] = game
        context.user_data["pkg"] = pkg
        context.user_data["price"] = price
        context.user_data["step"] = "wait_id"
        try:
            await context.bot.send_message(q.from_user.id, "⌨️ اكتب الـ ID هون 👇", reply_markup=ASK_ID_KEYBOARD)
        except: pass
        await q.edit_message_text(
            f"✅ اخترت: {db['prices'][game]['الاسم']} - {pkg}\n💰 السعر: {price:,} ل.س\n\n📝 اكبس على سطر الكتابة واكتب الـ ID تبعك هلق:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ الغاء", callback_data="home")]])
        )
        return

    if data == "wallet_home":
        bal = db.get("wallets", {}).get(uid, 0)
        await q.edit_message_text("💰 محفظتك - بنكك الخاص" + chr(10) + chr(10) + f"رصيدك الحالي: {bal:,} ل.س" + chr(10) + chr(10) + "فيك تشحن محفظتك بمبلغ كبير مرة وحدة، وكل طلب بعدين بينخصم من رصيدك اوتوماتيك، بدون ما تحول كل مرة." + chr(10) + "ووقت يخلص رصيدك، بتشحنها من جديد.", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ شحن المحفظة", callback_data="wallet_topup")],
            [InlineKeyboardButton("📜 كشف حسابي", callback_data="wallet_statement")],
            [InlineKeyboardButton("📦 طلباتي", callback_data="my_orders")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="home")]
        ]))
        return
    if data == "wallet_statement":
        txs=db.get("transactions",{}).get(uid,[])
        bal=db.get("wallets",{}).get(uid,0)
        if not txs:
            await q.edit_message_text("📜 كشف حسابك فاضي لسا." + chr(10) + f"رصيدك: {bal:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ رجوع", callback_data="wallet_home")]]))
            return
        txt=f"📜 كشف حسابك" + chr(10) + f"💰 رصيدك الحالي: {bal:,} ل.س" + chr(10) + chr(10)
        for t in txs[-10:][::-1]:
            sign="➕" if t["type"]=="in" else "➖"
            txt+=f"{sign} {t['time']} - {t['desc']} : {t['amount']:,} ل.س" + chr(10)
        txt+=chr(10)+"هاد اخر 10 حركات بحسابك."
        await q.edit_message_text(txt, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💰 محفظتي", callback_data="wallet_home")],[InlineKeyboardButton("⬅ رجوع", callback_data="home")]]))
        return
    if data == "wallet_topup":
        context.user_data["step"]="wait_wallet_amount"
        await q.edit_message_text("💰 شحن المحفظة" + chr(10) + chr(10) + "ابعت المبلغ اللي بدك تشحن فيه محفظتك، مثال: 500000" + chr(10) + "هاد المبلغ بيضل برصيدك، وبتستخدمه لكل طلباتك الجاية.")
        try: await context.bot.send_message(q.from_user.id, "⌨️ اكتب مبلغ الشحن هون 👇", reply_markup=ASK_AMOUNT_KEYBOARD)
        except: pass
        return
    if data.startswith(("approve_", "reject_")) and q.from_user.id != ADMIN_ID:
        await q.answer("مو للأدمن بس", show_alert=True); return
    if data.startswith("approve_topup_"):
        tid=data.replace("approve_topup_","")
        t=db.get("topups",{}).get(tid)
        if t:
            u=t["user"]; amt=t["amount"]
            db["wallets"][u]=db.get("wallets",{}).get(u,0)+amt
            add_tx(u,"in",amt,"شحن محفظة")
            t["status"]="✅ تم الشحن"
            save(db)
            await context.bot.send_message(u, f"🎉 تم شحن محفظتك بنجاح!" + chr(10) + f"💰 اضفنا لك: {amt:,} ل.س" + chr(10) + f"💰 رصيدك الجديد: {db['wallets'][u]:,} ل.س" + chr(10) + "فيك تطلب هلق وبيتم الخصم من محفظتك اوتوماتيك ✨")
            await q.edit_message_text(f"تم شحن محفظة الزبون #{tid} بـ {amt:,} ✅")
        return
    if data.startswith("reject_topup_"):
        tid=data.replace("reject_topup_","")
        t=db.get("topups",{}).get(tid)
        if t:
            t["status"]="❌ مرفوض"; save(db)
            await context.bot.send_message(t["user"], "❌ شحن المحفظة مرفوض، تواصل مع الدعم.")
            await q.edit_message_text(f"تم رفض شحن المحفظة #{tid} ❌")
        return
    if data == "my_orders":
        orders = [o for o in db["orders"].values() if o["user"]==uid]
        if not orders:
            await q.edit_message_text("ما عندك طلبات لسا.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ رجوع", callback_data="home")]]))
            return
        txt = "📦 طلباتك:\n\n"
        for o in orders[-5:]:
            txt += f"#{o['id']} - {o['pkg']} - {o['status']}\n"
        await q.edit_message_text(txt, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ رجوع", callback_data="home")]]))
        return
    if data == "support":
        await q.edit_message_text("💬 للدعم والاستفسار\n\nاكبس على الزر تحت ليفتح محادثة معنا مباشرة 👇", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 راسلنا على تلغرام", url="https://t.me/malek01754")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="home")]
        ]))
        return
    if data.startswith("approve_") and not data.startswith("approve_topup_"):
        oid = data.replace("approve_", "")
        o = db["orders"].get(oid)
        if o:
            o["status"] = "✅ تم الشحن"
            # خصم اوتوماتيك من محفظة الزبون اذا عنده رصيد كافي والسعر محدد
            price = o.get("price",0) or 0
            uid2 = o.get("user")
            bal = db.get("wallets",{}).get(uid2,0)
            if price>0 and bal>=price:
                db["wallets"][uid2]=bal-price
                add_tx(uid2,"out",price,"خصم طلب - "+str(o.get("pkg","")))
                o["paid_from"]="wallet"
                o["wallet_left"]=db["wallets"][uid2]
            save(db)
            await context.bot.send_message(o["user"], f"🎉 تم شحن طلبك #{oid} بنجاح!\n{o['pkg']} وصلت لحسابك.\nشكرا لثقتك فينا ❤️")
            await q.edit_message_text(f"تم تأكيد الطلب #{oid} ✅")
        return
    if data.startswith("reject_"):
        oid = data.replace("reject_", "")
        o = db["orders"].get(oid)
        if o:
            o["status"] = "❌ مرفوض"
            save(db)
            await context.bot.send_message(o["user"], f"❌ طلبك #{oid} مرفوض.\nتواصل مع الدعم للتفاصيل.")
            await q.edit_message_text(f"تم رفض الطلب #{oid} ❌")
        return

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    text = update.message.text or ""
    # البوت متوقف؟ الزباين بيشوفو رسالة مغلق، الأدمن بيكمل عادي
    if db.get("bot_paused", False) and uid != str(ADMIN_ID):
        await update.message.reply_text(CLOSED_MSG)
        return
    # كبسات ثابتة تحت - بدون كتابة
    if text in ("▶️ بدء", "بدء", "/start"):
        await update.message.reply_text("أهلا فيك بمتجر الشحن ⚡\nاختر القسم:", reply_markup=main_menu())
        return
    if text == "🎮 شحن العاب":
        await update.message.reply_text("🎮 شحن العاب\n\nاختر اللعبة:", reply_markup=games_menu(0))
        return
    if text == "🌐 فواتير نت":
        await update.message.reply_text("🌐 فواتير نت - تسديد انترنت\n\nاختر شركة النت:", reply_markup=internet_menu(0))
        return
    if text == "💬 شحن برامج":
        await update.message.reply_text("💬 شحن برامج - شات ولايف\n\nاختر التطبيق:", reply_markup=apps_menu(0))
        return
    if text in ("💰 محفظتي", "💰 محفظتي - بنكي"):
        bal=db.get("wallets",{}).get(uid,0)
        await update.message.reply_text(f"💰 محفظتك - رصيدك: {bal:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("➕ شحن المحفظة", callback_data="wallet_topup")],
            [InlineKeyboardButton("📜 كشف حسابي", callback_data="wallet_statement")],[InlineKeyboardButton("⬅ رجوع", callback_data="home")]]))
        return
    if text == "📦 طلباتي":
        orders = [o for o in db["orders"].values() if o["user"]==uid]
        if not orders:
            await update.message.reply_text("ما عندك طلبات لسا.", reply_markup=main_menu())
            return
        txt = "📦 طلباتك:\n\n"
        for o in orders[-5:]:
            txt += f"#{o['id']} - {o['pkg']} - {o['status']}\n"
        await update.message.reply_text(txt, reply_markup=main_menu())
        return
    if text in ("💬 الدعم", "💬 تواصل مع الدعم", "الدعم"):
        await update.message.reply_text("💬 للدعم والاستفسار\n\nاكبس على الزر تحت 👇", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 راسلنا على تلغرام", url="https://t.me/malek01754")],
            [InlineKeyboardButton("⬅ رجوع", callback_data="home")]
        ]))
        return
    step = context.user_data.get("step")

    # اوامر الادمن
    if uid == str(ADMIN_ID) and text == "/admin":
        _t, _m = admin_panel_content()
        await update.message.reply_text(_t, reply_markup=_m)
        return

    if uid == str(ADMIN_ID) and text.startswith("/admin_"):
        # تفاصيل زبون واحد: /admin_123456
        target=text.replace("/admin_","").strip()
        txs=db.get("transactions",{}).get(str(target),[])
        bal=db.get("wallets",{}).get(str(target),0)
        if not txs:
            await update.message.reply_text(f"لا يوجد حركات للزبون {target}")
            return
        txt=f"📜 كشف الزبون {target}" + chr(10) + f"💰 رصيده: {bal:,} ل.س" + chr(10) + chr(10)
        for t in txs[-20:][::-1]:
            sign="➕" if t["type"]=="in" else "➖"
            txt+=f"{sign} {t['time']} - {t['desc']} : {t['amount']:,} ل.س" + chr(10)
        await update.message.reply_text(txt)
        return
    if uid == str(ADMIN_ID) and text in ("/best", "/top", "/top5"):
        txs_all=db.get("transactions",{})
        wallets=db.get("wallets",{})
        users=set(list(wallets.keys()))
        for u in txs_all: users.add(u)
        if not users:
            await update.message.reply_text("لا يوجد زباين لسا.")
            return
        stats=[]
        for u in users:
            txs=txs_all.get(str(u),[])
            inn=sum(t["amount"] for t in txs if t["type"]=="in")
            out=sum(t["amount"] for t in txs if t["type"]=="out")
            bal=wallets.get(str(u),0)
            uname=""
            for o in db.get("orders",{}).values():
                if str(o.get("user"))==str(u):
                    uname=o.get("username","")
                    break
            stats.append((inn,out,bal,u,uname))
        stats.sort(reverse=True)
        txt="🏆 افضل الزباين - اكتر واحد شحن عندك" + chr(10) + chr(10)
        medals=["🥇","🥈","🥉","4️⃣","5️⃣"]
        for i,(inn,out,bal,u,uname) in enumerate(stats[:5]):
            m=medals[i] if i<5 else f"{i+1}."
            txt+=f"{m} @{uname or 'بدون اسم'} | ID: {u}" + chr(10)
            txt+=f"   ➕ شحن: {inn:,} | ➖ صرف: {out:,} | 💰 رصيد: {bal:,}" + chr(10) + chr(10)
        if stats:
            best=stats[0]
            txt+=f"👑 افضل زبون عندك هو: @{best[4] or best[3]}" + chr(10)
            txt+=f"شحن عندك {best[0]:,} ل.س - دلله، عطيه هدية او خصم ✨"
        await update.message.reply_text(txt)
        return
    if uid == str(ADMIN_ID) and text.startswith("/setprice"):
        # مثال: /setprice pubg 60 شدة 50000
        try:
            parts = text.split(" ", 3)
            # /setprice pubg 60 شدة 50000 -> صعب بسبب المسافات، نستخدم صيغة: /setprice pubg | 60 شدة | 50000
            await update.message.reply_text("لتغيير السعر ابعت بهالشكل:\n/setprice pubg | 60 شدة | 50000\nالالعاب: pubg / freefire / jawaker")
        except: pass
        if "|" in text:
            try:
                _, rest = text.split(" ", 1)
                g, pkg, pr = [x.strip() for x in rest.split("|")]
                db["prices"][g]["باقات"][pkg] = int(pr)
                save(db)
                await update.message.reply_text(f"تم ✅ {pkg} صار {pr} ل.س")
            except Exception as e:
                await update.message.reply_text(f"خطأ، تأكد من الصيغة: {e}")
        return
    if uid == str(ADMIN_ID) and text == "/prices":
        txt = "💰 الاسعار الحالية:\n"
        for g, info in db["prices"].items():
            txt += f"\n{info['الاسم']}:\n"
            for k,v in info["باقات"].items(): txt += f"- {k}: {v:,} ل.س\n"
        await update.message.reply_text(txt)
        return
    if uid == str(ADMIN_ID) and text == "/orders":
        txt = "📦 اخر 10 طلبات:\n"
        for o in list(db["orders"].values())[-10:]:
            txt += f"#{o['id']} - {o['pkg']} - {o['game_id']} - {o['status']}\n"
        await update.message.reply_text(txt or "لا يوجد طلبات")
        return

    if step in ("wait_btn_name", "wait_btn_content", "wait_builtin_name", "wait_cbtn_name", "wait_cbtn_content"):
        if uid != str(ADMIN_ID):
            context.user_data.clear(); await update.message.reply_text("مو للأدمن بس"); return
        if step == "wait_btn_name":
            if not text or len(text) > 40:
                await update.message.reply_text("اسم الزر طويل كتير، ابعت اسم أقصر (أقل من 40 حرف):"); return
            context.user_data["admin_btn_name"] = text
            context.user_data["step"] = None
            await update.message.reply_text(f"➕ الزر الجديد: {text}\n\nشو بدك يعمل لما الزبون يكبسو؟", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 يطلعلو رسالة نصية", callback_data="admin_btn_add_text")],
                [InlineKeyboardButton("🔗 يفتح رابط", callback_data="admin_btn_add_link")],
                [InlineKeyboardButton("❌ الغاء", callback_data="admin_buttons")],
            ]))
            return
        if step == "wait_btn_content":
            name = context.user_data.get("admin_btn_name")
            kind = context.user_data.get("admin_btn_kind", "text")
            if not name:
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع بلش من جديد"); return
            content = text
            if kind == "link" and not content.startswith("http"):
                content = "https://" + content
            db["btn_counter"] = db.get("btn_counter", 0) + 1
            cid = f"c{db['btn_counter']}"
            db.setdefault("custom_buttons", {})[cid] = {"text": name, "kind": kind, "content": content, "visible": True}
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم إضافة الزر ✅\n\n✨ {name}\nصار ظاهر للزباين بالقائمة الرئيسية", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔘 إدارة الأزرار", callback_data="admin_buttons")],[InlineKeyboardButton("🛠 لوحة الأدمن", callback_data="admin_panel")]]))
            return
        if step == "wait_builtin_name":
            key = context.user_data.get("admin_btn_key")
            if not key or key not in db.get("menu_buttons", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الزر"); return
            db["menu_buttons"][key]["text"] = text; save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير الاسم ✅\n\nالزر صار: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔘 إدارة الأزرار", callback_data="admin_buttons")]]))
            return
        if step == "wait_cbtn_name":
            cid = context.user_data.get("admin_cbtn_id")
            if not cid or cid not in db.get("custom_buttons", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الزر"); return
            db["custom_buttons"][cid]["text"] = text; save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير الاسم ✅\n\nالزر صار: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔘 إدارة الأزرار", callback_data="admin_buttons")]]))
            return
        if step == "wait_cbtn_content":
            cid = context.user_data.get("admin_cbtn_id")
            if not cid or cid not in db.get("custom_buttons", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الزر"); return
            content = text
            if db["custom_buttons"][cid].get("kind") == "link" and not content.startswith("http"):
                content = "https://" + content
            db["custom_buttons"][cid]["content"] = content; save(db); context.user_data.clear()
            await update.message.reply_text("تم تغيير المحتوى ✅", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔘 إدارة الأزرار", callback_data="admin_buttons")]]))
            return

    if step in ("wait_sec_game_name", "wait_sec_pkg_name", "wait_sec_pkg_price", "wait_sec_app_name", "wait_sec_inet_name", "wait_rename_game", "wait_rename_app", "wait_rename_inet", "wait_rename_pkg", "wait_pkg_price"):
        if uid != str(ADMIN_ID):
            context.user_data.clear(); await update.message.reply_text("مو للأدمن بس"); return
        if step == "wait_sec_game_name":
            if not text or len(text) > 40:
                await update.message.reply_text("اسم طويل كتير، ابعت اسم أقصر:"); return
            db["sec_counter"] = db.get("sec_counter", 0) + 1
            g = f"game{db['sec_counter']}"
            db.setdefault("prices", {})[g] = {"الاسم": text, "باقات": {}}
            db.setdefault("custom_games", []).append(g)
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم إضافة اللعبة ✅\n\n🎮 {text}\n\nهلأ ضيف باقاتها من إدارة الأزرار ← أزرار الألعاب", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎮 أزرار الألعاب", callback_data="admin_sec_games")]]))
            return
        if step == "wait_sec_pkg_name":
            g = context.user_data.get("admin_sec_key")
            if not g or g not in db.get("prices", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر اللعبة"); return
            if text in db["prices"][g]["باقات"]:
                await update.message.reply_text("هالباقة موجودة أصلاً، ابعت اسم تاني:"); return
            context.user_data["admin_sec_pkg_name"] = text
            context.user_data["step"] = "wait_sec_pkg_price"
            await update.message.reply_text(f"📦 الباقة الجديدة: {text}\n\n✍️ ابعت سعرها (رقم بس، أو 0 إذا لسا ما تحدد):")
            return
        if step == "wait_sec_pkg_price":
            g = context.user_data.get("admin_sec_key")
            name = context.user_data.get("admin_sec_pkg_name")
            try: pr = int(text.replace(",", "").replace(" ", ""))
            except:
                await update.message.reply_text("ابعت الرقم بس، مثال: 170"); return
            if not g or not name or g not in db.get("prices", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر اللعبة"); return
            db["prices"][g]["باقات"][name] = pr
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم إضافة الباقة ✅\n\n🎮 {db['prices'][g]['الاسم']}\n📦 {name} - {pr:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📦 باقات اللعبة", callback_data=f"admin_sec_game_pkgs_{g}")]]))
            return
        if step == "wait_sec_app_name":
            if not text or len(text) > 40:
                await update.message.reply_text("اسم طويل كتير، ابعت اسم أقصر:"); return
            db["sec_counter"] = db.get("sec_counter", 0) + 1
            code = f"appx{db['sec_counter']}"
            APPS[code] = text
            db.setdefault("apps_names", {})[code] = {"text": text, "visible": True}
            db.setdefault("custom_apps", []).append(code)
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم إضافة التطبيق ✅\n\n💬 {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 أزرار البرامج", callback_data="admin_sec_apps")]]))
            return
        if step == "wait_sec_inet_name":
            if not text or len(text) > 40:
                await update.message.reply_text("اسم طويل كتير، ابعت اسم أقصر:"); return
            db["sec_counter"] = db.get("sec_counter", 0) + 1
            code = f"ispx{db['sec_counter']}"
            INTERNET_PROVIDERS[code] = text
            db.setdefault("inet_names", {})[code] = {"text": text, "visible": True}
            db.setdefault("custom_inet", []).append(code)
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم إضافة الشركة ✅\n\n🌐 {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌐 أزرار شركات النت", callback_data="admin_sec_inet")]]))
            return
        if step == "wait_rename_game":
            g = context.user_data.get("admin_sec_key")
            if not g or g not in db.get("prices", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر اللعبة"); return
            db["prices"][g]["الاسم"] = text; save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير الاسم ✅\n\nاللعبة صارت: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎮 أزرار الألعاب", callback_data="admin_sec_games")]]))
            return
        if step == "wait_rename_app":
            code = context.user_data.get("admin_sec_key")
            if not code or code not in APPS:
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر التطبيق"); return
            APPS[code] = text
            db.setdefault("apps_names", {}).setdefault(code, {})["text"] = text
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير الاسم ✅\n\nالتطبيق صار: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 أزرار البرامج", callback_data="admin_sec_apps")]]))
            return
        if step == "wait_rename_inet":
            code = context.user_data.get("admin_sec_key")
            if not code or code not in INTERNET_PROVIDERS:
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الشركة"); return
            INTERNET_PROVIDERS[code] = text
            db.setdefault("inet_names", {}).setdefault(code, {})["text"] = text
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير الاسم ✅\n\nالشركة صارت: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌐 أزرار شركات النت", callback_data="admin_sec_inet")]]))
            return
        if step == "wait_rename_pkg":
            g = context.user_data.get("admin_sec_key")
            idx = context.user_data.get("admin_sec_idx")
            if not g or idx is None or g not in db.get("prices", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الباقة"); return
            pkgs = list(db["prices"][g]["باقات"].items())
            if idx >= len(pkgs):
                context.user_data.clear(); await update.message.reply_text("الباقة مو موجودة"); return
            old_name, old_price = pkgs[idx]
            if text in db["prices"][g]["باقات"] and text != old_name:
                await update.message.reply_text("هالاسم موجود أصلاً بهاللعبة، ابعت اسم تاني:"); return
            new_bags = {}
            for n, p in pkgs:
                new_bags[text if n == old_name else n] = p
            db["prices"][g]["باقات"] = new_bags
            hidden = db.setdefault("hidden_pkgs", {}).setdefault(g, [])
            if old_name in hidden:
                hidden.remove(old_name); hidden.append(text)
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير اسم الباقة ✅\n\nصارت: {text}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📦 باقات اللعبة", callback_data=f"admin_sec_game_pkgs_{g}")]]))
            return
        if step == "wait_pkg_price":
            g = context.user_data.get("admin_sec_key")
            idx = context.user_data.get("admin_sec_idx")
            try: pr = int(text.replace(",", "").replace(" ", ""))
            except:
                await update.message.reply_text("ابعت الرقم بس، مثال: 170"); return
            if not g or idx is None or g not in db.get("prices", {}):
                context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الباقة"); return
            pkgs = list(db["prices"][g]["باقات"].items())
            if idx >= len(pkgs):
                context.user_data.clear(); await update.message.reply_text("الباقة مو موجودة"); return
            db["prices"][g]["باقات"][pkgs[idx][0]] = pr
            save(db); context.user_data.clear()
            await update.message.reply_text(f"تم تغيير السعر ✅\n\n📦 {pkgs[idx][0]} - {pr:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📦 باقات اللعبة", callback_data=f"admin_sec_game_pkgs_{g}")]]))
            return

    if step == "wait_setprice_btn":
        if uid != str(ADMIN_ID):
            context.user_data.clear(); await update.message.reply_text("مو للأدمن بس"); return
        try: new_price = int(text.replace(",", "").replace(" ", ""))
        except:
            await update.message.reply_text("ابعت الرقم بس، مثال: 170"); return
        kind = context.user_data.get("admin_kind", "game")
        if kind == "inet":
            key = context.user_data.get("admin_key")
            db.setdefault("inet_prices", {})[key] = new_price; save(db); context.user_data.clear()
            await update.message.reply_text(f"تم ✅\n🌐 فواتير نت\n📦 {key}\n💰 الجديد: {new_price:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌐 تعديل سعر نت تاني", callback_data="admin_prices_inet")],[InlineKeyboardButton("💰 تعديل الأسعار", callback_data="admin_prices")]]))
            return
        if kind == "app":
            key = context.user_data.get("admin_key")
            db.setdefault("app_prices", {})[key] = new_price; save(db); context.user_data.clear()
            await update.message.reply_text(f"تم ✅\n💬 شحن برامج\n📦 {key}\n💰 الجديد: {new_price:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 تعديل سعر برامج تاني", callback_data="admin_prices_apps")],[InlineKeyboardButton("💰 تعديل الأسعار", callback_data="admin_prices")]]))
            return
        game = context.user_data.get("admin_game"); pkg_name = context.user_data.get("admin_pkg")
        if not game or not pkg_name:
            context.user_data.clear(); await update.message.reply_text("صار خطأ، ارجع اختر الباقة"); return
        db["prices"][game]["باقات"][pkg_name] = new_price; save(db); context.user_data.clear()
        await update.message.reply_text(f"تم ✅\n🎮 {db['prices'][game]['الاسم']}\n📦 {pkg_name}\n💰 الجديد: {new_price:,} ل.س", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💰 تعديل سعر تاني", callback_data="admin_prices")],[InlineKeyboardButton("🛠 لوحة الأدمن", callback_data="admin_panel")]]))
        return

    if step == "wait_app_id":
        context.user_data["game_id"]=text
        if "مخصص" in context.user_data.get("pkg",""):
            context.user_data["step"]="wait_app_amount"
            await update.message.reply_text("💰 ابعت المبلغ اللي بدك تشحنه بالليرة، مثال: 100000")
        else:
            context.user_data["step"]="wait_app_amount2"
            await update.message.reply_text(f"تمام ✅\nالتطبيق: {context.user_data['app_name']}\nID: {text}\nالباقة: {context.user_data['pkg']}\n\n💰 ابعت قيمة الباقة بالليرة السوري، مثال: 50000")
        return
    if step in ("wait_app_amount","wait_app_amount2"):
        try: amt=int(text.replace(",","").replace(" ",""))
        except:
            await update.message.reply_text("ابعت الرقم بس، مثال: 50000")
            return
        context.user_data["price"]=amt
        context.user_data["step"]="wait_proof"
        await update.message.reply_text(f"تمام ✅\nشحن برامج - {context.user_data['app_name']}\nID: {context.user_data['game_id']}\nالباقة: {context.user_data['pkg']}\nالمبلغ: {amt:,} ل.س\n\n💳 حوّل المبلغ على شام كاش 👇\n<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>\n\nبعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML")
        return
    if step == "wait_wallet_amount":
        try: amt=int(text.replace(",","").replace(" ",""))
        except:
            await update.message.reply_text("ابعت الرقم بس، مثال: 500000")
            return
        context.user_data["wallet_amount"]=amt
        context.user_data["step"]="wait_wallet_proof"
        await update.message.reply_text(f"تمام ✅" + chr(10) + f"مبلغ شحن المحفظة: {amt:,} ل.س" + chr(10) + chr(10) + f"💳 حوّل المبلغ على شام كاش 👇" + chr(10) + f"<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>" + chr(10) + chr(10) + "بعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML")
        return
    if step == "wait_inet_phone":
        context.user_data["game_id"]=text
        context.user_data["step"]="wait_proof"
        # السعر 0 لانك رح تدخله بعدين - نطلب من الزبون يحول ونبعت اشعار
        await update.message.reply_text(f"تمام ✅\n{context.user_data.get('inet_type')} - {context.user_data['inet_provider']} - {context.user_data.get('inet_size','')}\nرقم الهاتف: {text}\n\n💳 حوّل المبلغ على شام كاش 👇\n<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>\n\nبعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML")
        return
    if step == "wait_inet_topup_phone":
        context.user_data["game_id"]=text
        context.user_data["step"]="wait_inet_topup_amount"
        await update.message.reply_text("💰 ابعت مبلغ التغذية بالليرة، مثال: 50000")
        return
    if step == "wait_inet_topup_amount":
        try: amt=int(text.replace(",","").replace(" ",""))
        except:
            await update.message.reply_text("ابعت الرقم بس، مثال: 50000")
            return
        context.user_data["price"]=amt
        context.user_data["step"]="wait_proof"
        await update.message.reply_text(f"تمام ✅\nتغذية رصيد - {context.user_data['inet_provider']}\nرقم الهاتف: {context.user_data['game_id']}\nالمبلغ: {amt:,} ل.س\n\n💳 حوّل المبلغ على شام كاش 👇\n<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>\n\nبعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML")
        return
    if step == "wait_inet_number":
        context.user_data["game_id"]=text
        context.user_data["step"]="wait_inet_amount"
        await update.message.reply_text(f"تمام ✅\nشركة النت: {context.user_data['inet_provider']}\nرقم الاشتراك: {text}\n\n💰 ابعت قيمة الفاتورة بالليرة السوري (مثال: 75000):")
        return
    if step == "wait_inet_amount":
        try: amt=int(text.replace(",","").replace(" ",""))
        except:
            await update.message.reply_text("ابعت الرقم بس، مثال: 75000")
            return
        context.user_data["price"]=amt
        context.user_data["step"]="wait_proof"
        await update.message.reply_text(f"تمام ✅\nفاتورة نت - {context.user_data['inet_provider']}\nرقم الاشتراك: {context.user_data['game_id']}\nالمبلغ: {amt:,} ل.س\n\n💳 حوّل المبلغ على شام كاش 👇\n<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>\n\nبعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML")
        return
    if step == "wait_id":
        context.user_data["game_id"] = text
        context.user_data["step"] = "wait_proof"
        price = context.user_data["price"]
        await update.message.reply_text(
            f"تمام ✅\nID: {text}\nالباقة: {context.user_data['pkg']}\nالسعر: {price:,} ل.س\n\n💳 حوّل المبلغ على شام كاش 👇\n<a href=\"https://www.shamcash.sy\">{PAYMENT_INFO}</a>\n\nبعد التحويل، ابعت صورة اشعار الحوالة هون 👇", parse_mode="HTML"
        )
        return

    if update.message.photo and context.user_data.get("step") == "wait_wallet_proof":
        db["counter"] += 1
        tid=str(db["counter"])
        amt=context.user_data.get("wallet_amount",0)
        db.setdefault("topups",{})[tid]={"id":tid,"user":uid,"username":update.message.from_user.username or "","amount":amt,"status":"⏳ قيد المراجعة"}
        save(db)
        context.user_data.clear()
        await update.message.reply_text(f"✅ تم استلام طلب شحن المحفظة!" + chr(10) + f"رقم الطلب: #{tid}" + chr(10) + f"المبلغ: {amt:,} ل.س" + chr(10) + "يرجى الانتظار، رح نضيفه لرصيدك ونخبرك ✨")
        kb2=InlineKeyboardMarkup([[InlineKeyboardButton("✅ تأكيد شحن المحفظة", callback_data=f"approve_topup_{tid}"), InlineKeyboardButton("❌ رفض", callback_data=f"reject_topup_{tid}")]])
        try: await context.bot.send_photo(ADMIN_ID, update.message.photo[-1].file_id, caption=f"🆕 شحن محفظة #{tid}" + chr(10) + f"👤 @{update.message.from_user.username or ''} | ID: {uid}" + chr(10) + f"💰 {amt:,} ل.س", reply_markup=kb2)
        except Exception as e: print("admin notify error", e)
        return
    # استقبال صورة الاشعار
    if update.message.photo and context.user_data.get("step") == "wait_proof":
        db["counter"] += 1
        oid = str(db["counter"])
        order = {
            "id": oid, "user": uid, "username": update.message.from_user.username or "",
            "pkg": context.user_data["pkg"], "game": context.user_data["game"],
            "game_id": context.user_data["game_id"], "price": context.user_data["price"],
            "status": "⏳ قيد المراجعة"
        }
        db["orders"][oid] = order
        save(db)
        context.user_data.clear()
        msg_after = "🌹 شكرا لثقتك فينا، " + str(update.message.from_user.first_name or "عميلنا الغالي") + "!" + chr(10) + chr(10) + "✅ تم استلام طلبك بنجاح" + chr(10) + "🧾 رقم الطلب: #" + oid + chr(10) + "📦 " + order["pkg"] + chr(10) + "⏳ الحالة: قيد التنفيذ" + chr(10) + chr(10) + "يرجى الانتظار قليلا، فريقنا عم يجهز طلبك هلا بكل حب واهتمام 🤍" + chr(10) + "عادة بيتم التنفيذ خلال 10 - 30 دقيقة." + chr(10) + chr(10) + "⏰ اذا لم يتم تنفيذ طلبك خلال ساعة، لا تتردد بالتواصل معنا، ونحن بخدمتك فورا 🙏" + chr(10) + "شكرا لانك اخترتنا، نورتنا ✨"
        await update.message.reply_text(msg_after, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 تواصل مع الدعم", url="https://t.me/malek01754")],[InlineKeyboardButton("💰 محفظتي - بنكي", callback_data="wallet_home")],
        [InlineKeyboardButton("📦 طلباتي", callback_data="my_orders")]]))

        # تنبيه للادمن مع الصورة
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ تم الشحن", callback_data=f"approve_{oid}"),
             InlineKeyboardButton("❌ رفض", callback_data=f"reject_{oid}")]
        ])
        try:
            await context.bot.send_photo(ADMIN_ID, update.message.photo[-1].file_id,
                caption=f"🆕 طلب جديد #{oid}\n👤 @{order['username']} | ID: {order['user']}\n🎮 {order['pkg']}\n🆔 ID اللاعب: {order['game_id']}\n💰 {order['price']:,} ل.س",
                reply_markup=kb)
        except Exception as e:
            print("admin notify error", e)
        return

    await update.message.reply_text("اختار من القائمة 👇", reply_markup=main_menu())

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, on_message))
    print("Bot running...")
    app.run_polling(drop_pending_updates=True)