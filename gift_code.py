from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard, cancel_keyboard
from session import get_state, set_state, clear_state
from utils import format_nsp
from db import get_gift_code, redeem_gift_code, get_user, update_user


async def handle_gift_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    set_state(telegram_id, {"step": "giftcode_waiting_code"})

    text = (
        "💻 <b>كود الهدية</b>\n\n"
        "أدخل الكود للحصول على NSP مجاناً!\n\n"
        "✍️ أرسل الكود:"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cancel_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cancel_keyboard)


async def process_gift_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "giftcode_waiting_code":
        return

    clear_state(telegram_id)
    code = update.message.text.strip().upper()

    gift = get_gift_code(code)
    if not gift:
        await update.message.reply_text(
            "❌ <b>الكود غير صحيح!</b>\n\nتأكد من الكود وحاول مجدداً.",
            parse_mode="HTML", reply_markup=back_to_main_keyboard
        )
        return

    if gift.get("used_by") is not None:
        await update.message.reply_text(
            "❌ <b>هذا الكود تم استخدامه مسبقاً!</b>",
            parse_mode="HTML", reply_markup=back_to_main_keyboard
        )
        return

    amount_nsp = float(gift["amount_nsp"])
    user = get_user(telegram_id)
    if not user:
        return

    new_balance = float(user["bot_balance"]) + amount_nsp
    redeem_gift_code(gift["id"], telegram_id)
    update_user(telegram_id, bot_balance=str(new_balance))

    await update.message.reply_text(
        f"🎉 <b>تم استرداد الكود بنجاح!</b>\n\n"
        f"🎁 الكود: <code>{code}</code>\n"
        f"💰 تم إضافة: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"💼 رصيدك الجديد: <b>{format_nsp(new_balance)} NSP</b>",
        parse_mode="HTML", reply_markup=back_to_main_keyboard
    )
