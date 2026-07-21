from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp
from db import get_user_withdrawals

STATUS_ICON = {"pending": "⏳", "approved": "✅", "rejected": "❌"}


async def handle_my_withdrawals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    withdrawals = get_user_withdrawals(telegram_id)

    if not withdrawals:
        text = "⏳ <b>طلبات السحب</b>\n\n✅ لا توجد طلبات حالياً."
    else:
        lines = []
        for tx in withdrawals:
            icon = STATUS_ICON.get(tx["status"], "❓")
            date = tx["created_at"].strftime("%Y/%m/%d") if tx.get("created_at") else "—"
            lines.append(f"{icon} #{tx['id']} — {format_nsp(tx['amount'])} NSP — {date}")
        text = "⏳ <b>طلبات السحب الأخيرة</b>\n\n" + "\n".join(lines)

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
