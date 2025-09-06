# -*- coding: utf-8 -*-
import logging
import os
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# =========[ إعدادات أساسية ]=========
BOT_TOKEN = "8478659148:AAFGP-kN7ltaB6iOALvBwyR75eTzOPvWa-c"  # ← ضع التوكن من BotFather
DATA_PATH = "students.xlsx"            # أو "students.csv" إذا استخدمت CSV
STUDENT_AFFAIRS_LINK = "https://t.me/Sptech_tareeqbot"  # ← رابط بوت شؤون الطلاب

# اختياري: ضع آي دي حسابك كمدير للسماح بأمر /reload (إعادة تحميل البيانات)
ADMIN_IDS = {23612591, 123456789}  # استبدل الرقم بآي دي حسابك أنت (يمكنك معرفة آي ديك بأمر /id)

# =========[ تسجيل رسائل التشغيل ]=========
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# =========[ تحميل البيانات ]=========
students_map = {}  # {user_id:int -> student_code:str}

def _to_int_or_none(x):
    try:
        # يدعم نص أو رقم (يتجاهل مسافات/فواصل)
        return int(str(x).strip().split('.')[0])
    except Exception:
        return None

def load_students_data() -> int:
    """يحمل بيانات الطلاب من ملف Excel/CSV إلى القاموس students_map. يعيد عدد السجلات المحملة."""
    global students_map
    if not os.path.exists(DATA_PATH):
        logger.error(f"لم يتم العثور على ملف البيانات: {DATA_PATH}")
        students_map = {}
        return 0

    if DATA_PATH.lower().endswith(".xlsx"):
        df = pd.read_excel(DATA_PATH, engine="openpyxl")
    elif DATA_PATH.lower().endswith(".csv"):
        df = pd.read_csv(DATA_PATH)
    else:
        logger.error("صيغة الملف غير مدعومة. استخدم xlsx أو csv.")
        students_map = {}
        return 0

    # توحيد الأعمدة
    cols = {c.lower(): c for c in df.columns}
    if "user_id" not in cols or "student_code" not in cols:
        logger.error("يجب أن يحتوي الملف على عمودين: user_id و student_code")
        students_map = {}
        return 0

    user_col = cols["user_id"]
    code_col = cols["student_code"]

    # تنظيف وتحويل
    df = df[[user_col, code_col]].copy()
    df[user_col] = df[user_col].apply(_to_int_or_none)
    df = df.dropna(subset=[user_col])
    df[user_col] = df[user_col].astype(int)
    df[code_col] = df[code_col].astype(str).str.strip()

    students_map = dict(zip(df[user_col].tolist(), df[code_col].tolist()))
    logger.info(f"تم تحميل {len(students_map)} سجلاً من {DATA_PATH}")
    return len(students_map)

# حمّل البيانات عند بدء التشغيل
load_students_data()

# =========[ أوامر البوت ]=========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id

    # ابحث عن الكود
    code = students_map.get(uid)
    if code:
        await update.message.reply_text(
            f"مرحبًا {user.full_name} 👋\n"
            f"الكود الطلابي الخاص بك هو:\n\n"
            f"🔐 {code}\n\n"
            f"بالتوفيق! 📚"
        )
    else:
        await update.message.reply_text(
            "عذرًا، لم أجد بياناتك لدينا. \n"
            f"للمساعدة يُرجى مراسلة شؤون الطلاب عبر الرابط التالي:\n{STUDENT_AFFAIRS_LINK}"
        )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحبا! 👋\n"
        "أرسل الأمر /start للحصول على الكود الطلابي الخاص بك.\n"
        "إذا واجهت مشكلة، راسل شؤون الطلاب:\n"
        f"{STUDENT_AFFAIRS_LINK}"
    )

async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"🔎 معرّفك (User ID): {uid}")

async def reload_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid not in ADMIN_IDS:
        await update.message.reply_text("ليس لديك صلاحية استخدام هذا الأمر.")
        return
    n = load_students_data()
    await update.message.reply_text(f"♻️ تم إعادة تحميل البيانات. السجلات: {n}")

# =========[ نقطة الدخول ]=========
def main():
    if BOT_TOKEN == "8478659148:AAFGP-kN7ltaB6iOALvBwyR75eTzOPvWa-c":
        raise SystemExit("⚠️ ضع توكن البوت في المتغير BOT_TOKEN قبل التشغيل.")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("id", id_cmd))
    app.add_handler(CommandHandler("reload", reload_cmd))

    logger.info("✅ البوت يعمل الآن. اضغط Ctrl+C للإيقاف.")
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()
