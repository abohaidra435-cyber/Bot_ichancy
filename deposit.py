from telegram import Update
from telegram.ext import ContextTypes
from keyboards import cash_services_keyboard, cash_services_back_keyboard, cancel_cash_keyboard, back_to_main_keyboard
from session import get_state, set_state, clear_state
from utils import get_method_name, format_nsp, syp_to_nsp, get_usdt_rate
from db import get_or_create_user, create_transaction
from config import ADMIN_TELEGRAM_ID, SHAM_CASH_ACCOUNT, SYRIATEL_ACCOUNT


async def handle_cash_services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    clear_state(telegram_id)
    u = query.from_user
    user = get_or_create_user(telegram_id, u.username, u.first_name, u.last_name)
    usdt_rate = get_usdt_rate()

    text = (
        f"🏦 <b>خدمات الكاش الشاملة</b>\n\n"
        f"💰 رصيدك: <b>{format_nsp(user['bot_balance'])} NSP</b>\n"
        f"⚥ سعر USDT: 1 USDT = <b>{usdt_rate:,} NSP</b>\n\n"
        f"اختر خدمة الشحن أو السحب:"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cash_services_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cash_services_keyboard)


async def handle_deposit_method(update: Update, context: ContextTypes.DEFAULT_TYPE, method: str):
    query = update.callback_query
    telegram_id = query.from_user.id
    set_state(telegram_id, {"step": "deposit_waiting_operation_id", "method": method})

    account = SHAM_CASH_ACCOUNT if method == "shamcash" else SYRIATEL_ACCOUNT
    icon = "🇸🇾" if method == "shamcash" else "📱"
    method_name = get_method_name(method)

    text = (
        f"{icon} <b>شحن عبر {method_name} — ليرة سورية</b>\n\n"
        f"<b>1️⃣</b> افتح تطبيق {method_name}\n"
        f"<b>2️⃣</b> أرسل المبلغ بـ SYP إلى العنوان:\n"
        f"<code>{account}</code>\n\n"
        f"⚥ <b>معدل التحويل:</b>\n"
        f"كل 1 ل.س = <b>100 NSP</b>\n\n"
        f"<b>3️⃣</b> بعد الإرسال أرسل رقم العملية (Transaction ID) هنا:"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cancel_cash_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cancel_cash_keyboard)


async def handle_deposit_usdt(update: Update, context: ContextTypes.DEFAULT_TYPE, method: str):
    query = update.callback_query
    is_sham = method == "shamcash_usdt"
    usdt_rate = get_usdt_rate()
    text = (
        f"💸 <b>شحن عبر {'شام كاش USDT' if is_sham else 'CoinEx USDT'}</b>\n\n"
        f"⚥ <b>معدل التحويل:</b> 1 USDT = <b>{usdt_rate:,} NSP</b>\n\n"
        f"للشحن عبر USDT يرجى التواصل مع فريق الدعم مباشرةً:\n"
        f"🧑‍💼 @Matteo2452"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)


async def process_deposit_operation_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "deposit_waiting_operation_id":
        return

    operation_id = update.message.text.strip()
    set_state(telegram_id, {"step": "deposit_waiting_amount_syp", "method": state["method"], "operation_id": operation_id})

    await update.message.reply_text(
        f"✅ تم استلام رقم العملية: <code>{operation_id}</code>\n\n"
        f"الآن أرسل <b>المبلغ بالليرة السورية (ل.س)</b> الذي أرسلته بالضبط:",
        parse_mode="HTML", reply_markup=cancel_cash_keyboard
    )


async def process_deposit_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "deposit_waiting_amount_syp":
        return

    try:
        amount_syp = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ مبلغ غير صحيح. يرجى إرسال رقم صحيح (بالليرة السورية):", reply_markup=cancel_cash_keyboard)
        return

    if amount_syp <= 0:
        await update.message.reply_text("❌ مبلغ غير صحيح. يرجى إرسال رقم صحيح (بالليرة السورية):", reply_markup=cancel_cash_keyboard)
        return

    amount_nsp = syp_to_nsp(amount_syp)
    u = update.effective_user
    user = get_or_create_user(telegram_id, u.username, u.first_name, u.last_name)
    method_name = get_method_name(state["method"])
    operation_id = state.get("operation_id")

    tx = create_transaction(
        user_id=user["id"],
        telegram_id=telegram_id,
        tx_type="deposit",
        method=state["method"],
        amount=str(amount_nsp),
        amount_syp=str(amount_syp),
        operation_id=operation_id,
    )

    clear_state(telegram_id)

    username_part = f" (@{u.username})" if u.username else ""
    admin_msg = (
        f"🔔 <b>طلب شحن رصيد جديد</b>\n\n"
        f"👤 المستخدم: {u.first_name}{username_part}\n"
        f"🆔 Telegram ID: <code>{telegram_id}</code>\n"
        f"📱 طريقة الشحن: {method_name}\n"
        f"📋 رقم العملية: <code>{operation_id}</code>\n"
        f"💵 المبلغ المُرسل: <b>{amount_syp:,.0f} ل.س</b>\n"
        f"💰 NSP المُضافة: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"🆔 رقم الطلب: #{tx['id']}"
    )

    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    admin_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ موافقة", callback_data=f"approve_deposit_{tx['id']}"),
        InlineKeyboardButton("❌ رفض",   callback_data=f"reject_deposit_{tx['id']}"),
    ]])

    if ADMIN_TELEGRAM_ID:
        try:
            await context.bot.send_message(ADMIN_TELEGRAM_ID, admin_msg, parse_mode="HTML", reply_markup=admin_kb)
        except Exception as e:
            print(f"[ERROR] Failed to notify admin of deposit: {e}")

    await update.message.reply_text(
        f"⏳ <b>تم إرسال طلب الشحن بنجاح!</b>\n\n"
        f"📱 الطريقة: {method_name}\n"
        f"📋 رقم العملية: <code>{operation_id}</code>\n"
        f"💵 المبلغ: <b>{amount_syp:,.0f} ل.س</b>\n"
        f"💰 ستحصل على: <b>{format_nsp(amount_nsp)} NSP</b>\n\n"
        f"🕐 جارٍ مراجعة الطلب من قِبل الإدارة...",
        parse_mode="HTML", reply_markup=back_to_main_keyboard
    )
