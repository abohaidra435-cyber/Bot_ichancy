from telegram import Update
from telegram.ext import ContextTypes
from utils import format_nsp, nsp_to_syp
from db import (get_transaction, update_transaction, get_user_by_id,
                get_user, update_user, update_user_by_id, create_gift_code)
from config import ADMIN_TELEGRAM_ID


def is_admin(telegram_id: int) -> bool:
    return telegram_id == ADMIN_TELEGRAM_ID


# ─── Approve Deposit ──────────────────────────────────────────────────────────
async def handle_approve_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE, tx_id: int):
    query = update.callback_query
    if not is_admin(query.from_user.id):
        await query.answer("❌ غير مصرح")
        return

    tx = get_transaction(tx_id)
    if not tx:
        await query.answer("❌ الطلب غير موجود")
        return
    if tx["status"] != "pending":
        await query.answer("⚠️ تم معالجة هذا الطلب مسبقاً")
        return

    user = get_user_by_id(tx["user_id"])
    if not user:
        await query.answer("❌ المستخدم غير موجود")
        return

    amount_nsp = float(tx["amount"])
    new_balance = float(user["bot_balance"]) + amount_nsp
    new_total = float(user.get("total_deposited", 0)) + amount_nsp

    update_user_by_id(user["id"], bot_balance=str(new_balance), total_deposited=str(new_total))
    update_transaction(tx_id, "approved")

    # Referral reward: 5%
    if user.get("referred_by"):
        try:
            referrer = get_user(user["referred_by"])
            if referrer:
                reward = amount_nsp * 0.05
                new_ref_bal = float(referrer["bot_balance"]) + reward
                new_ref_earn = float(referrer.get("referral_earnings", 0)) + reward
                update_user(referrer["telegram_id"],
                            bot_balance=str(new_ref_bal),
                            referral_earnings=str(new_ref_earn))
                try:
                    await context.bot.send_message(
                        user["referred_by"],
                        f"🎁 <b>مكافأة إحالة!</b>\n\nأحد أصدقائك شحن حسابه وحصلت على:\n"
                        f"💰 <b>{format_nsp(reward)} NSP</b>",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
        except Exception as e:
            print(f"[WARN] Failed to credit referral: {e}")

    try:
        await context.bot.send_message(
            user["telegram_id"],
            f"✅ <b>تمت الموافقة على طلب الشحن!</b>\n\n"
            f"💰 NSP المُضافة: <b>{format_nsp(amount_nsp)} NSP</b>\n"
            f"💼 رصيدك الجديد: <b>{format_nsp(new_balance)} NSP</b>\n\n"
            f"شكراً لاستخدامك بوتنا! 🎰",
            parse_mode="HTML"
        )
    except Exception:
        pass

    orig = ""
    if query.message and hasattr(query.message, "text") and query.message.text:
        orig = query.message.text
    try:
        await query.edit_message_text(orig + "\n\n✅ <b>تمت الموافقة</b>", parse_mode="HTML")
    except Exception:
        pass
    await query.answer("✅ تمت الموافقة وإضافة الرصيد")


# ─── Reject Deposit ───────────────────────────────────────────────────────────
async def handle_reject_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE, tx_id: int):
    query = update.callback_query
    if not is_admin(query.from_user.id):
        await query.answer("❌ غير مصرح")
        return

    tx = get_transaction(tx_id)
    if not tx:
        await query.answer("❌ الطلب غير موجود")
        return
    if tx["status"] != "pending":
        await query.answer("⚠️ تم معالجة هذا الطلب مسبقاً")
        return

    update_transaction(tx_id, "rejected")

    try:
        await context.bot.send_message(
            tx["telegram_id"],
            "❌ <b>تم رفض طلب الشحن</b>\n\n"
            "⚠️ لم يتم العثور على عملية دفع بهذا الرقم.\n"
            "للمساعدة تواصل مع: @Matteo2452",
            parse_mode="HTML"
        )
    except Exception:
        pass

    orig = query.message.text if query.message and hasattr(query.message, "text") else ""
    try:
        await query.edit_message_text(orig + "\n\n❌ <b>تم الرفض</b>", parse_mode="HTML")
    except Exception:
        pass
    await query.answer("❌ تم رفض الطلب")


# ─── Approve Withdrawal ───────────────────────────────────────────────────────
async def handle_approve_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE, tx_id: int):
    query = update.callback_query
    if not is_admin(query.from_user.id):
        await query.answer("❌ غير مصرح")
        return

    tx = get_transaction(tx_id)
    if not tx:
        await query.answer("❌ الطلب غير موجود")
        return
    if tx["status"] != "pending":
        await query.answer("⚠️ تم معالجة هذا الطلب مسبقاً")
        return

    update_transaction(tx_id, "approved")
    amount_syp = nsp_to_syp(float(tx["amount"]))

    try:
        await context.bot.send_message(
            tx["telegram_id"],
            f"✅ <b>تمت عملية السحب بنجاح!</b>\n\n"
            f"💸 المبلغ المُرسل: <b>{amount_syp:,.0f} ل.س</b>\n"
            f"💳 الحساب: <code>{tx.get('account_number', '')}</code>\n\n"
            f"شكراً لاستخدامك بوتنا! 🎰",
            parse_mode="HTML"
        )
    except Exception:
        pass

    orig = query.message.text if query.message and hasattr(query.message, "text") else ""
    try:
        await query.edit_message_text(orig + "\n\n✅ <b>تم الإرسال</b>", parse_mode="HTML")
    except Exception:
        pass
    await query.answer("✅ تم تأكيد الإرسال")


# ─── Reject Withdrawal ────────────────────────────────────────────────────────
async def handle_reject_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE, tx_id: int):
    query = update.callback_query
    if not is_admin(query.from_user.id):
        await query.answer("❌ غير مصرح")
        return

    tx = get_transaction(tx_id)
    if not tx:
        await query.answer("❌ الطلب غير موجود")
        return
    if tx["status"] != "pending":
        await query.answer("⚠️ تم معالجة هذا الطلب مسبقاً")
        return

    user = get_user_by_id(tx["user_id"])
    if user:
        refunded = float(user["bot_balance"]) + float(tx["amount"])
        update_user_by_id(user["id"], bot_balance=str(refunded))

    update_transaction(tx_id, "rejected")

    try:
        await context.bot.send_message(
            tx["telegram_id"],
            f"❌ <b>تم رفض طلب السحب</b>\n\n"
            f"تم إعادة <b>{format_nsp(tx['amount'])} NSP</b> إلى رصيدك.\n"
            f"للمساعدة تواصل مع: @Matteo2452",
            parse_mode="HTML"
        )
    except Exception:
        pass

    orig = query.message.text if query.message and hasattr(query.message, "text") else ""
    try:
        await query.edit_message_text(orig + "\n\n❌ <b>تم الرفض وإعادة الرصيد</b>", parse_mode="HTML")
    except Exception:
        pass
    await query.answer("❌ تم الرفض وإعادة الرصيد")


# ─── Create Gift Code ─────────────────────────────────────────────────────────
async def handle_create_gift_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    if not is_admin(telegram_id):
        await update.message.reply_text("❌ غير مصرح لك.")
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text("❌ الاستخدام: /giftcode CODE AMOUNT\nمثال: /giftcode WELCOME2024 50000")
        return

    code = args[0].upper()
    try:
        amount = float(args[1])
    except ValueError:
        await update.message.reply_text("❌ المبلغ يجب أن يكون رقماً.")
        return

    if amount <= 0:
        await update.message.reply_text("❌ الاستخدام: /giftcode CODE AMOUNT\nمثال: /giftcode WELCOME2024 50000")
        return

    try:
        create_gift_code(code, str(amount))
        await update.message.reply_text(
            f"✅ <b>تم إنشاء الكود بنجاح!</b>\n\n"
            f"🎁 الكود: <code>{code}</code>\n"
            f"💰 القيمة: <b>{format_nsp(amount)} NSP</b>",
            parse_mode="HTML"
        )
    except Exception as e:
        if "unique" in str(e).lower() or "duplicate" in str(e).lower():
            await update.message.reply_text("❌ هذا الكود موجود مسبقاً.")
        else:
            await update.message.reply_text("❌ فشل إنشاء الكود.")
