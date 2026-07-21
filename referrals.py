from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp
from db import get_user
from config import BOT_USERNAME


async def handle_referrals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)

    count = user.get("referral_count", 0) if user else 0
    earnings = float(user.get("referral_earnings", 0)) if user else 0.0
    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{telegram_id}"

    text = (
        f"👥 <b>نظام الإحالات</b>\n\n"
        f"📊 إحالاتك: <b>{count}</b> شخص\n"
        f"💰 أرباحك: <b>{format_nsp(earnings)} NSP</b>\n\n"
        f"━━━━━━━━━━━━━━\n"
        f"🎁 <b>كيف تعمل الإحالات؟</b>\n\n"
        f"• شارك رابط الإحالة مع أصدقائك\n"
        f"• عند شحن كل صديق تحصل على <b>5%</b> من قيمة شحنه تلقائياً!\n\n"
        f"🔗 <b>رابط إحالتك:</b>\n"
        f"<code>{referral_link}</code>\n\n"
        f"<i>اضغط على الرابط لنسخه وشاركه مع أصدقائك</i>"
    )

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
