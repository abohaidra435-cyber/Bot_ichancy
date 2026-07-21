from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard, cancel_keyboard
from session import get_state, set_state, clear_state
from utils import format_nsp
from db import get_user, update_user


async def handle_gift_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)

    if not user or float(user.get("bot_balance", 0)) <= 0:
        text = "❌ <b>رصيدك في البوت صفر.</b>\n\nاشحن البوت أولاً لتتمكن من اهداء رصيد."
        try:
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        except Exception:
            await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        return

    set_state(telegram_id, {"step": "gift_waiting_recipient"})
    text = (
        f"🎁 <b>اهداء رصيد</b>\n\n"
        f"💰 رصيدك الحالي: <b>{format_nsp(user['bot_balance'])} NSP</b>\n\n"
        f"أرسل <b>معرّف تيليغرام</b> (ID) للشخص الذي تريد إهداءه:\n\n"
        f"<i>يمكنك الحصول على ID عبر بوت @userinfobot</i>"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=cancel_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=cancel_keyboard)


async def process_gift_recipient(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "gift_waiting_recipient":
        return

    try:
        recipient_id = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ ID غير صحيح. أرسل رقم ID تيليغرام:", reply_markup=cancel_keyboard)
        return

    if recipient_id <= 0:
        await update.message.reply_text("❌ ID غير صحيح. أرسل رقم ID تيليغرام:", reply_markup=cancel_keyboard)
        return

    if recipient_id == telegram_id:
        await update.message.reply_text("❌ لا يمكنك إهداء رصيد لنفسك!", reply_markup=cancel_keyboard)
        return

    recipient = get_user(recipient_id)
    if not recipient:
        await update.message.reply_text("❌ هذا المستخدم غير مسجّل في البوت.", reply_markup=cancel_keyboard)
        return

    sender = get_user(telegram_id)
    recipient_name = recipient["first_name"] + (f" {recipient['last_name']}" if recipient.get("last_name") else "")
    set_state(telegram_id, {"step": "gift_waiting_amount", "recipient_id": recipient_id, "recipient_name": recipient_name})

    await update.message.reply_text(
        f"✅ المستلم: <b>{recipient_name}</b>\n"
        f"💰 رصيدك: <b>{format_nsp(sender['bot_balance'] if sender else 0)} NSP</b>\n\n"
        f"أرسل المبلغ (NSP) الذي تريد إهداءه:",
        parse_mode="HTML", reply_markup=cancel_keyboard
    )


async def process_gift_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "gift_waiting_amount":
        return

    recipient_id = state["recipient_id"]
    recipient_name = state["recipient_name"]

    try:
        amount_nsp = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ مبلغ غير صحيح. أرسل رقماً موجباً:", reply_markup=cancel_keyboard)
        return

    if amount_nsp <= 0:
        await update.message.reply_text("❌ مبلغ غير صحيح. أرسل رقماً موجباً:", reply_markup=cancel_keyboard)
        return

    sender = get_user(telegram_id)
    if not sender or amount_nsp > float(sender.get("bot_balance", 0)):
        await update.message.reply_text(
            f"❌ <b>رصيدك غير كافٍ!</b>\n💰 رصيدك: <b>{format_nsp(sender['bot_balance'] if sender else 0)} NSP</b>",
            parse_mode="HTML", reply_markup=cancel_keyboard
        )
        return

    recipient = get_user(recipient_id)
    if not recipient:
        await update.message.reply_text("❌ المستخدم غير موجود.", reply_markup=cancel_keyboard)
        clear_state(telegram_id)
        return

    new_sender_bal = float(sender["bot_balance"]) - amount_nsp
    new_recipient_bal = float(recipient["bot_balance"]) + amount_nsp

    update_user(telegram_id, bot_balance=str(new_sender_bal))
    update_user(recipient_id, bot_balance=str(new_recipient_bal))
    clear_state(telegram_id)

    sender_name = update.effective_user.first_name
    if update.effective_user.last_name:
        sender_name += f" {update.effective_user.last_name}"

    try:
        await context.bot.send_message(
            recipient_id,
            f"🎁 <b>لقد تلقيت هدية!</b>\n\n"
            f"👤 من: <b>{sender_name}</b>\n"
            f"💰 المبلغ: <b>{format_nsp(amount_nsp)} NSP</b>\n"
            f"💼 رصيدك الجديد: <b>{format_nsp(new_recipient_bal)} NSP</b>",
            parse_mode="HTML"
        )
    except Exception:
        pass

    await update.message.reply_text(
        f"✅ <b>تم إهداء الرصيد بنجاح!</b>\n\n"
        f"🎁 إلى: <b>{recipient_name}</b>\n"
        f"💸 المبلغ المُهدى: <b>{format_nsp(amount_nsp)} NSP</b>\n"
        f"💼 رصيدك الجديد: <b>{format_nsp(new_sender_bal)} NSP</b>",
        parse_mode="HTML", reply_markup=back_to_main_keyboard
    )
