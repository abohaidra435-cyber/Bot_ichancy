from telegram import Update
from telegram.ext import ContextTypes
from keyboards import (ichancy_menu_keyboard, ichancy_menu_with_account_keyboard,
                        back_to_main_keyboard, cancel_keyboard)
from session import get_state, set_state, clear_state
from utils import format_nsp, validate_custom_username, build_ichancy_username, generate_password
from db import get_user, update_user, create_ichancy_op
import ichancy_api


def _resolve_player_id(user: dict) -> str | None:
    if user.get("ichancy_player_id"):
        return user["ichancy_player_id"]
    if not user.get("ichancy_username"):
        return None
    try:
        pid = ichancy_api.get_player_id_by_username(user["ichancy_username"])
        if pid:
            update_user(user["telegram_id"], ichancy_player_id=pid)
        return pid
    except Exception:
        return None


async def handle_ichancy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    clear_state(telegram_id)
    user = get_user(telegram_id)
    has_account = bool(user and user.get("ichancy_username"))
    ichancy_bal = float(user["ichancy_balance"]) if user else 0.0

    if has_account and user:
        try:
            pid = _resolve_player_id(user)
            if pid:
                bal = ichancy_api.get_player_balance(pid)
                ichancy_bal = bal
                update_user(telegram_id, ichancy_balance=str(bal))
        except Exception:
            pass

    if has_account and user:
        status = (f"🟢 Ichancy {user.get('ichancy_player_id') or '—'} | مرتبط"
                  if user.get("ichancy_player_id") else "🔴 ID 🔴 غير مرتبط")
        text = (
            f"⚡ <b>قائمة إيشانسي</b>\n\n{status}\n\n"
            f"💰 رصيد البوت: <b>{format_nsp(user['bot_balance'])} NSP</b>\n"
            f"🎰 رصيد Ichancy: <b>{format_nsp(ichancy_bal)} NSP</b>\n\n"
            f"اختر ما تريد:"
        )
        kb = ichancy_menu_with_account_keyboard
    else:
        text = (
            f"⚡ <b>قائمة إيشانسي</b>\n\n"
            f"🔴 ID 🔴 غير مرتبط — أنشئ حسابك الآن\n\n"
            f"💰 رصيد البوت: <b>{format_nsp(user['bot_balance'] if user else 0)} NSP</b>\n\n"
            f"اختر ما تريد:"
        )
        kb = ichancy_menu_keyboard

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=kb)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=kb)


async def handle_ichancy_create(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    if user and user.get("ichancy_username"):
        await query.answer("لديك حساب بالفعل!")
        return await handle_ichancy(update, context)

    set_state(telegram_id, {"step": "ichancy_create_waiting_username"})
    text = (
        "👤 <b>اختر اسم المستخدم لحساب Ichancy</b>\n\n"
        "• حروف إنجليزية وأرقام فقط\n"
        "• من 3 إلى 12 حرفاً\n"
        "• سيضاف لاحقة تلقائية لضمان التميز\n\n"
        "✍️ اكتب الاسم:"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)


async def process_ichancy_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "ichancy_create_waiting_username":
        return

    raw = update.message.text.strip()
    valid, reason = validate_custom_username(raw)
    if not valid:
        await update.message.reply_text(reason + "\n\n✍️ اكتب الاسم مجدداً:", parse_mode="HTML", reply_markup=cancel_keyboard)
        return

    username = build_ichancy_username(raw)
    password = generate_password(10)

    loading = await update.message.reply_text(
        f"⏳ <b>جاري إنشاء الحساب</b> <code>{username}</code> <b>في Ichancy...</b>",
        parse_mode="HTML"
    )

    try:
        result = ichancy_api.register_player(username, password)
        player_id = result.get("player_id")

        if not player_id:
            try:
                player_id = ichancy_api.get_player_id_by_username(username)
            except Exception:
                pass

        update_user(telegram_id,
                    ichancy_username=username,
                    ichancy_password=password,
                    ichancy_player_id=player_id)
        clear_state(telegram_id)

        pid_line = f"🆔 الكاشيرة: <code>{player_id}</code>\n" if player_id else ""
        success_text = (
            f"✅ <b>تم إنشاء حساب Ichancy بنجاح!</b>\n\n"
            f"{pid_line}"
            f"👤 اسم الدخول: <code>{username}</code>\n"
            f"🔑 كلمة المرور: <code>{password}</code>\n\n"
            f"⚠️ احتفظ بهذه البيانات في مكان آمن!\n"
            f"يمكنك الاطلاع عليها دائماً من «حسابي»"
        )
        await update.message.reply_text(success_text, parse_mode="HTML", reply_markup=back_to_main_keyboard)

    except Exception as e:
        clear_state(telegram_id)
        err = str(e)
        if "exist" in err.lower() or "400" in err:
            hint = "اسم المستخدم مأخوذ بالفعل — جرب اسماً آخر."
        elif "signin" in err.lower() or "401" in err or "credential" in err.lower():
            hint = "خطأ في إعدادات البوت. تواصل مع الدعم."
        else:
            hint = "يرجى المحاولة مجدداً أو التواصل مع الدعم."
        await update.message.reply_text(
            f"❌ <b>فشل إنشاء الحساب.</b>\n\n{hint}",
            parse_mode="HTML", reply_markup=back_to_main_keyboard
        )


# ─── Deposit BOT → Ichancy ────────────────────────────────────────────────────
async def handle_ichancy_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    if not user or not user.get("ichancy_username"):
        await query.answer("يجب إنشاء حساب إيشانسي أولاً!", show_alert=True)
        return

    set_state(telegram_id, {"step": "ichancy_deposit_waiting_amount"})
    try:
        await query.edit_message_text(
            f"💳 <b>شحن حساب Ichancy</b>\n\n"
            f"💰 رصيدك في البوت: <b>{format_nsp(user['bot_balance'])} NSP</b>\n\n"
            f"اكتب المبلغ (NSP) الذي تريد شحنه:",
            parse_mode="HTML", reply_markup=cancel_keyboard
        )
    except Exception:
        await query.message.reply_text(
            f"شحن حساب Ichancy\nرصيدك: {format_nsp(user['bot_balance'])} NSP\nاكتب المبلغ:",
            reply_markup=cancel_keyboard
        )


async def process_ichancy_deposit_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "ichancy_deposit_waiting_amount":
        return

    try:
        amount = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ مبلغ غير صحيح. أدخل رقماً موجباً:", reply_markup=cancel_keyboard)
        return

    user = get_user(telegram_id)
    if not user:
        return

    if amount <= 0 or amount > float(user["bot_balance"]):
        await update.message.reply_text(
            f"❌ <b>رصيدك غير كافٍ!</b>\n💰 رصيدك: <b>{format_nsp(user['bot_balance'])} NSP</b>",
            parse_mode="HTML", reply_markup=cancel_keyboard
        )
        return

    pid = _resolve_player_id(user)
    if not pid:
        await update.message.reply_text("❌ تعذّر الوصول لحساب Ichancy. تواصل مع الدعم.", reply_markup=cancel_keyboard)
        clear_state(telegram_id)
        return

    try:
        ichancy_api.deposit_to_player(pid, amount)
    except Exception as e:
        await update.message.reply_text("❌ <b>فشلت عملية الشحن.</b> يرجى المحاولة لاحقاً.", parse_mode="HTML", reply_markup=cancel_keyboard)
        return

    new_bot_bal = float(user["bot_balance"]) - amount
    new_ich_bal = float(user["ichancy_balance"]) + amount
    update_user(telegram_id, bot_balance=str(new_bot_bal), ichancy_balance=str(new_ich_bal))
    create_ichancy_op(user["id"], telegram_id, "deposit_to_ichancy", str(amount))
    clear_state(telegram_id)

    await update.message.reply_text(
        f"✅ <b>تم شحن حساب Ichancy بنجاح!</b>\n\n"
        f"💸 المبلغ المُشحون: <b>{format_nsp(amount)} NSP</b>\n\n"
        f"💰 رصيد البوت: <b>{format_nsp(new_bot_bal)} NSP</b>\n"
        f"🎰 رصيد Ichancy: <b>{format_nsp(new_ich_bal)} NSP</b>",
        parse_mode="HTML", reply_markup=ichancy_menu_with_account_keyboard
    )


# ─── Withdraw Ichancy → BOT ───────────────────────────────────────────────────
async def handle_ichancy_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    if not user or not user.get("ichancy_username"):
        await query.answer("يجب إنشاء حساب إيشانسي أولاً!", show_alert=True)
        return

    ichancy_bal = float(user.get("ichancy_balance", 0))
    try:
        pid = _resolve_player_id(user)
        if pid:
            ichancy_bal = ichancy_api.get_player_balance(pid)
            update_user(telegram_id, ichancy_balance=str(ichancy_bal))
    except Exception:
        pass

    set_state(telegram_id, {"step": "ichancy_withdraw_waiting_amount"})
    try:
        await query.edit_message_text(
            f"💰 <b>سحب من حساب Ichancy</b>\n\n"
            f"🎰 رصيدك في Ichancy: <b>{format_nsp(ichancy_bal)} NSP</b>\n\n"
            f"اكتب المبلغ (NSP) الذي تريد سحبه:",
            parse_mode="HTML", reply_markup=cancel_keyboard
        )
    except Exception:
        await query.message.reply_text(f"سحب من Ichancy\nرصيدك: {format_nsp(ichancy_bal)} NSP\nاكتب المبلغ:", reply_markup=cancel_keyboard)


async def process_ichancy_withdraw_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    state = get_state(telegram_id)
    if state.get("step") != "ichancy_withdraw_waiting_amount":
        return

    try:
        amount = float(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ مبلغ غير صحيح. أدخل رقماً موجباً:", reply_markup=cancel_keyboard)
        return

    user = get_user(telegram_id)
    if not user:
        return

    ichancy_bal = float(user.get("ichancy_balance", 0))
    try:
        pid = _resolve_player_id(user)
        if pid:
            ichancy_bal = ichancy_api.get_player_balance(pid)
    except Exception:
        pass

    if amount <= 0 or amount > ichancy_bal:
        await update.message.reply_text(
            f"❌ <b>المبلغ أكبر من رصيدك في Ichancy!</b>\n🎰 رصيدك: <b>{format_nsp(ichancy_bal)} NSP</b>",
            parse_mode="HTML", reply_markup=cancel_keyboard
        )
        return

    pid = _resolve_player_id(user)
    if not pid:
        await update.message.reply_text("❌ تعذّر الوصول لحساب Ichancy.", reply_markup=cancel_keyboard)
        clear_state(telegram_id)
        return

    try:
        ichancy_api.withdraw_from_player(pid, amount)
    except Exception:
        await update.message.reply_text("❌ <b>فشلت عملية السحب.</b>", parse_mode="HTML", reply_markup=cancel_keyboard)
        return

    new_bot_bal = float(user["bot_balance"]) + amount
    new_ich_bal = ichancy_bal - amount
    update_user(telegram_id, bot_balance=str(new_bot_bal), ichancy_balance=str(new_ich_bal))
    create_ichancy_op(user["id"], telegram_id, "withdraw_from_ichancy", str(amount))
    clear_state(telegram_id)

    await update.message.reply_text(
        f"✅ <b>تم سحب المبلغ من Ichancy بنجاح!</b>\n\n"
        f"💸 المبلغ المسحوب: <b>{format_nsp(amount)} NSP</b>\n\n"
        f"💰 رصيد البوت: <b>{format_nsp(new_bot_bal)} NSP</b>\n"
        f"🎰 رصيد Ichancy: <b>{format_nsp(new_ich_bal)} NSP</b>",
        parse_mode="HTML", reply_markup=ichancy_menu_with_account_keyboard
    )


# ─── Deposit ALL bot balance → Ichancy ───────────────────────────────────────
async def handle_ichancy_deposit_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    if not user or not user.get("ichancy_username"):
        await query.answer("يجب إنشاء حساب إيشانسي أولاً!", show_alert=True)
        return

    amount = float(user["bot_balance"])
    if amount <= 0:
        text = "❌ <b>رصيدك في البوت صفر.</b>\n\nاشحن البوت أولاً عبر خيارات الشحن المتاحة."
        try:
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        except Exception:
            await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        return

    pid = _resolve_player_id(user)
    if not pid:
        await query.message.reply_text("❌ تعذّر الوصول لحساب Ichancy.", reply_markup=cancel_keyboard)
        return

    try:
        ichancy_api.deposit_to_player(pid, amount)
    except Exception:
        await query.message.reply_text("❌ <b>فشلت عملية الشحن.</b>", parse_mode="HTML", reply_markup=cancel_keyboard)
        return

    new_ich_bal = float(user.get("ichancy_balance", 0)) + amount
    update_user(telegram_id, bot_balance="0", ichancy_balance=str(new_ich_bal))
    create_ichancy_op(user["id"], telegram_id, "deposit_to_ichancy", str(amount))

    text = (
        f"✅ <b>تم شحن كامل رصيدك في Ichancy!</b>\n\n"
        f"💸 المبلغ المُشحون: <b>{format_nsp(amount)} NSP</b>\n"
        f"💰 رصيد البوت: <b>0.00 NSP</b>\n"
        f"🎰 رصيد Ichancy: <b>{format_nsp(new_ich_bal)} NSP</b>"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=ichancy_menu_with_account_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=ichancy_menu_with_account_keyboard)
