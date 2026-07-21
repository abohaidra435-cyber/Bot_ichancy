from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp, get_usdt_rate
from db import get_user


async def handle_my_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)

    bot_bal = float(user["bot_balance"]) if user else 0.0
    ichancy_bal = float(user["ichancy_balance"]) if user else 0.0
    total = bot_bal + ichancy_bal
    usdt_rate = get_usdt_rate()
    in_usdt = total / usdt_rate if usdt_rate else 0

    ichancy_status = (
        f"🟢 مرتبط | Ichancy {user['ichancy_player_id']}"
        if user and user.get("ichancy_player_id")
        else "🔴 غير مرتبط بحساب Ichancy"
    )

    text = (
        f"🪙 <b>رصيدي</b>\n\n"
        f"💰 رصيد البوت: <b>{format_nsp(bot_bal)} NSP</b>\n"
        f"🎰 رصيد Ichancy: <b>{format_nsp(ichancy_bal)} NSP</b>\n"
        f"━━━━━━━━━━━\n"
        f"📊 الإجمالي: <b>{format_nsp(total)} NSP</b>\n"
        f"   ≈ <b>{in_usdt:.4f} USDT</b>\n\n"
        f"{ichancy_status}"
    )

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
