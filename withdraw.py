from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from keyboards import cash_services_back_keyboard, cancel_cash_keyboard, back_to_main_keyboard
from session import get_state, set_state, clear_state
from utils import get_method_name, format_nsp, nsp_to_syp, get_usdt_rate
from db import get_user, update_user, create_transaction
from config import ADMIN_TELEGRAM_ID

MIN_WITHDRAW_NSP = 100_000


async def handle_withdraw_method(update: Update, context: ContextTypes.DEFAULT_TYPE, method: str):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    balance_nsp = float(user["bot_balance"]) if user else 0.0

    if balance_nsp <= 0:
        text = "❌ <b>رصيدك في البوت صفر.</b>\n\nاشحن البوت أولاً عبر خيارات الشحن المتاحة."
        try:
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)
        except Exception:
            await query.message.reply_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)
        return

    set_state(telegram_id, {"step": "withdraw_waiting_amount_nsp", "method": method})
    method_name = get_method_name(method)
    text = (
        f"🔴 <b>سحب {method_name}</b>\n\n"
        f"💰 رصيدك: <b>{format_nsp(balance_nsp)} NSP</b>\n"
        f"⚠️ الحد الأدنى: <b>{MIN_WITHDRAW_NSP:,} NSP</b>\n"
        f"   (= {MIN_WITHDRAW_NSP // 100:,} ل.س)\n\n"
        f"✍️ أدخل المبلغ بالـ NSP الذي تريد سحبه:"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cancel_cash_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cancel_cash_keyboard)


async def handle_withdraw_usdt(update: Update, context: ContextTypes.DEFAULT_TYPE, method: str):
    query = update.callback_query
    usdt_rate = get_usdt_rate()
    label = "شام كاش USDT" if method == "shamcash_usdt" else "CoinEx USDT"
    text = (
        f"🔴 <b>سحب {label}</b>\n\n"
        f"⚥ <b>معدل التحويل:</b> 1 USDT = <b>{usdt_rate:,} NSP</b>\n\n"
        f"للسحب عبر USDT يرجى التواصل مع فريق الدعم مباشرةً:\n"
        f"🧑‍💼 @Matteo2452"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cash_services_back_keyboard)


async def process_withdraw_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "withdraw_waiting_amount_nsp":
        return

    try:
        amount_nsp = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ مبلغ غير صحيح. أدخل رقماً موجباً:", reply_markup=cancel_cash_keyboard)
        return

    if amount_nsp <= 0:
        await update.message.reply_text("❌ مبلغ غير صحيح. أدخل رقماً موجباً:", reply_markup=cancel_cash_keyboard)
        return

    if amount_nsp < MIN_WITHDRAW_NSP:
        await update.message.reply_text(
            f"❌ الحد الأدنى للسحب هو <b>{MIN_WITHDRAW_NSP:,} NSP</b>",
            parse_mode="HTML", reply_markup=cancel_cash_keyboard
        )
        return

    user = get_user(telegram_id)
    if not user:
        return

    if amount_nsp > float(user["bot_balance"]):
        await update.message.reply_text(
            f"❌ <b>رصيدك غير كافٍ!</b>\n💰 رصيدك: <b>{format_nsp(user['bot_balance'])} NSP</b>",
            parse_mode="HTML", reply_markup=cancel_cash_keyboard
        )
        return

    set_state(telegram_id, {"step": "withdraw_waiting_account", "method": state["method"], "amount_nsp": amount_nsp})
    method_name = get_method_name(state["method"])

    await update.message.reply_text(
        f"✅ المبلغ: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"   (ستستلم ≈ <b>{nsp_to_syp(amount_nsp):,.0f} ل.س</b>)\n\n"
        f"📱 الآن أرسل رقم حساب <b>{method_name}</b> الذي تريد الاستلام عليه:",
        parse_mode="HTML", reply_markup=cancel_cash_keyboard
    )


async def process_withdraw_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "withdraw_waiting_account":
        return

    method = state["method"]
    amount_nsp = state["amount_nsp"]
    account_number = update.message.text.strip()

    user = get_user(telegram_id)
    if not user:
        return

    if amount_nsp > float(user["bot_balance"]):
        await update.message.reply_text("❌ تغيّر رصيدك! حاول مجدداً.", reply_markup=cancel_cash_keyboard)
        clear_state(telegram_id)
        return

    new_balance = float(user["bot_balance"]) - amount_nsp
    update_user(telegram_id, bot_balance=str(new_balance))

    tx = create_transaction(
        user_id=user["id"],
        telegram_id=telegram_id,
        tx_type="withdrawal",
        method=method,
        amount=str(amount_nsp),
        account_number=account_number,
    )

    clear_state(telegram_id)

    method_name = get_method_name(method)
    amount_syp = nsp_to_syp(amount_nsp)
    u = update.effective_user
    username_part = f" (@{u.username})" if u.username else ""

    admin_msg = (
        f"🔔 <b>طلب سحب رصيد جديد</b>\n\n"
        f"👤 المستخدم: {u.first_name}{username_part}\n"
        f"🆔 Telegram ID: <code>{telegram_id}</code>\n"
        f"📱 طريقة السحب: {method_name}\n"
        f"💳 حساب الاستلام: <code>{account_number}</code>\n"
        f"💰 المبلغ: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"💵 يستلم: <b>{amount_syp:,.0f} ل.س</b>\n"
        f"🆔 رقم الطلب: #{tx['id']}"
    )
    admin_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ تم الإرسال", callback_data=f"approve_withdraw_{tx['id']}"),
        InlineKeyboardButton("❌ رفض",        callback_data=f"reject_withdraw_{tx['id']}"),
    ]])

    if ADMIN_TELEGRAM_ID:
        try:
            await context.bot.send_message(ADMIN_TELEGRAM_ID, admin_msg, parse_mode="HTML", reply_markup=admin_kb)
        except Exception as e:
            print(f"[ERROR] Failed to notify admin of withdrawal: {e}")

    await update.message.reply_text(
        f"⏳ <b>تم إرسال طلب السحب بنجاح!</b>\n\n"
        f"📱 الطريقة: {method_name}\n"
        f"💳 حساب الاستلام: <code>{account_number}</code>\n"
        f"💰 المبلغ: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"💵 ستستلم: <b>{amount_syp:,.0f} ل.س</b>\n\n"
        f"💼 رصيدك الحالي: <b>{format_nsp(new_balance)} NSP</b>\n\n"
        f"🕐 جارٍ مراجعة الطلب من قِبل الإدارة...",
        parse_mode="HTML", reply_markup=back_to_main_keyboard
    )
