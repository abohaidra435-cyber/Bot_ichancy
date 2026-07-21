from telegram import Update
from telegram.ext import ContextTypes
from keyboards import main_menu_keyboard, subscription_keyboard_factory
from session import clear_state
from utils import format_nsp
from db import get_or_create_user, get_user
from handlers.subscription import check_subscription
from config import CHANNEL_USERNAME

CHANNEL_LINK = f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}"
SUB_MSG = (
    "🔒 <b>للوصول إلى البوت يجب الاشتراك في قناتنا أولاً!</b>\n\n"
    "📢 اشترك في القناة ثم اضغط على زر التحقق للمتابعة:"
)


def build_main_menu_text(name: str, balance, ichancy_id=None) -> str:
    status = (
        f"🟢 مرتبط | ichancy {ichancy_id}"
        if ichancy_id
        else "🔴 ID 🔴 غير مرتبط — أنشئ حسابك الآن"
    )
    return (
        f"⚡ <b>القائمة الرئيسية ichancy</b> ⚡\n\n"
        f"👋 أهلاً بك يا <b>{name}</b>\n"
        f"💰 رصيدك: <b>{format_nsp(balance)} NSP</b>\n"
        f"{status}\n\n"
        f"👇 اختر من الخيارات أدناه 👇"
    )


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    clear_state(user_id)

    # Parse referral: /start ref_12345678
    referred_by = None
    args = context.args or []
    if args and args[0].startswith("ref_"):
        try:
            ref_id = int(args[0][4:])
            if ref_id != user_id:
                referred_by = ref_id
        except ValueError:
            pass

    status = await check_subscription(context.bot, user_id)
    if status == "not_subscribed":
        await update.message.reply_text(
            SUB_MSG,
            parse_mode="HTML",
            reply_markup=subscription_keyboard_factory(CHANNEL_LINK),
        )
        return

    u = update.effective_user
    user = get_or_create_user(user_id, u.username, u.first_name, u.last_name, referred_by)
    text = build_main_menu_text(u.first_name or "صديقي", user["bot_balance"], user.get("ichancy_player_id"))
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard)


async def handle_check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    status = await check_subscription(context.bot, user_id)

    if status == "not_subscribed":
        await query.answer("❌ لم تشترك بعد! اشترك في القناة أولاً ثم تحقق.", show_alert=True)
        return

    await query.answer("✅ تم! أهلاً بك.")
    u = query.from_user
    user = get_or_create_user(user_id, u.username, u.first_name, u.last_name)
    text = build_main_menu_text(u.first_name or "صديقي", user["bot_balance"], user.get("ichancy_player_id"))
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard)


async def handle_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    clear_state(user_id)
    user = get_user(user_id)
    name = query.from_user.first_name or "صديقي"
    text = build_main_menu_text(name, user["bot_balance"] if user else 0, user.get("ichancy_player_id") if user else None)
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard)
