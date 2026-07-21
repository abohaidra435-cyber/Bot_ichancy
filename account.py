from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp
from db import get_user
from config import BOT_USERNAME


async def handle_my_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)

    if not user:
        await query.message.reply_text("❌ حدث خطأ. ابدأ من جديد بـ /start", reply_markup=back_to_main_keyboard)
        return

    join_date = user["created_at"].strftime("%Y/%m/%d") if user.get("created_at") else "—"

    if user.get("ichancy_username"):
        ichancy_section = (
            f"\n🔗 <b>Ichancy:</b>\n"
            f"🟢 Ichancy {user.get('ichancy_player_id') or '—'} | مرتبط\n"
            f"👤 Login: <code>{user['ichancy_username']}</code>\n"
            f"📧 Email: <code>{user['ichancy_username']}@ichancy-bot.com</code>\n"
            f"🔑 Password: <code>{user['ichancy_password']}</code>\n"
        )
    else:
        ichancy_section = "\n🔴 <b>Ichancy:</b> غير مرتبط\n"

    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{telegram_id}"
    last_name = f" {user['last_name']}" if user.get("last_name") else ""
    username_line = f"👑 المعرف: @{user['telegram_username']}\n" if user.get("telegram_username") else ""

    text = (
        f"👤 <b>حسابي</b>\n\n"
        f"🆔 Telegram ID: <code>{telegram_id}</code>\n"
        f"👤 الاسم: {user['first_name']}{last_name}\n"
        f"{username_line}"
        f"💰 الرصيد: <b>{format_nsp(user['bot_balance'])} NSP</b>\n"
        f"📅 الانضمام: {join_date}\n"
        f"{ichancy_section}"
        f"\n👥 <b>الإحالات:</b>\n"
        f"• الإجمالي: {user.get('referral_count', 0)} | النشطة: {user.get('referral_count', 0)}\n"
        f"• أرباح الإحالة: <b>{format_nsp(user.get('referral_earnings', 0))} NSP</b>\n"
        f"🔗 رابط إحالتك:\n<code>{referral_link}</code>"
    )

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
