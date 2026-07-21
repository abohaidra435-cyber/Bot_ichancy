"""
iChancy LEGEND Bot — Python version
نفس وظائف النسخة TypeScript بالضبط.
تشغيل: python main.py
"""
import re
import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes,
)
from config import BOT_TOKEN
from session import get_state, clear_state
from handlers.subscription import check_subscription
from handlers.start import (handle_start, handle_check_subscription, handle_main_menu,
                             build_main_menu_text)
from handlers.terms import (handle_terms, handle_terms_accept,
                             handle_contact, handle_contact_staff)
from handlers.ichancy import (handle_ichancy, handle_ichancy_create, handle_ichancy_deposit,
                               handle_ichancy_withdraw, handle_ichancy_deposit_all,
                               process_ichancy_deposit_amount, process_ichancy_withdraw_amount,
                               process_ichancy_username)
from handlers.deposit import (handle_cash_services, handle_deposit_method,
                               handle_deposit_usdt, process_deposit_operation_id,
                               process_deposit_amount)
from handlers.withdraw import (handle_withdraw_method, handle_withdraw_usdt,
                                process_withdraw_amount, process_withdraw_account)
from handlers.admin import (handle_approve_deposit, handle_reject_deposit,
                             handle_approve_withdraw, handle_reject_withdraw,
                             handle_create_gift_code)
from handlers.account import handle_my_account
from handlers.balance import handle_my_balance
from handlers.referrals import handle_referrals
from handlers.exchange import handle_exchange_rates
from handlers.faq import handle_faq
from handlers.fortune_wheel import handle_fortune_wheel
from handlers.gift_code import handle_gift_code, process_gift_code
from handlers.gift_balance import handle_gift_balance, process_gift_recipient, process_gift_amount
from handlers.withdrawals_list import handle_my_withdrawals
from keyboards import subscription_keyboard_factory
from config import CHANNEL_USERNAME

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

CHANNEL_LINK = f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}"
SUB_MSG = (
    "🔒 <b>للوصول إلى البوت يجب الاشتراك في قناتنا أولاً!</b>\n\n"
    "📢 اشترك في القناة ثم اضغط على زر التحقق للمتابعة:"
)


# ─── Subscription gate for callback queries ───────────────────────────────────
async def _check_sub_for_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Returns True if user is subscribed (or check not applicable)."""
    query = update.callback_query
    data = query.data or ""
    # Skip subscription check for admin callbacks and check_subscription itself
    if data == "check_subscription":
        return True
    if re.match(r"^(approve|reject)_(deposit|withdraw)_\d+$", data):
        return True

    status = await check_subscription(context.bot, query.from_user.id)
    if status == "not_subscribed":
        try:
            await query.edit_message_text(
                SUB_MSG, parse_mode="HTML",
                reply_markup=subscription_keyboard_factory(CHANNEL_LINK)
            )
        except Exception:
            await query.message.reply_text(
                SUB_MSG, parse_mode="HTML",
                reply_markup=subscription_keyboard_factory(CHANNEL_LINK)
            )
        return False
    return True


# ─── Main callback query router ───────────────────────────────────────────────
async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.data:
        return

    data = query.data

    if data == "check_subscription":
        return await handle_check_subscription(update, context)

    await query.answer()

    if not await _check_sub_for_callback(update, context):
        return

    # ── Navigation ──
    if data == "main_menu":        return await handle_main_menu(update, context)

    # ── iChancy ──
    if data == "ichancy":              return await handle_ichancy(update, context)
    if data == "ichancy_create":       return await handle_ichancy_create(update, context)
    if data == "ichancy_deposit":      return await handle_ichancy_deposit(update, context)
    if data == "ichancy_withdraw":     return await handle_ichancy_withdraw(update, context)
    if data == "ichancy_deposit_all":  return await handle_ichancy_deposit_all(update, context)

    # ── Cash services ──
    if data == "cash_services":           return await handle_cash_services(update, context)
    if data == "deposit_shamcash":        return await handle_deposit_method(update, context, "shamcash")
    if data == "deposit_syriatel":        return await handle_deposit_method(update, context, "syriatel")
    if data == "deposit_shamcash_usdt":   return await handle_deposit_usdt(update, context, "shamcash_usdt")
    if data == "deposit_coinex":          return await handle_deposit_usdt(update, context, "coinex")
    if data == "withdraw_shamcash":       return await handle_withdraw_method(update, context, "shamcash")
    if data == "withdraw_syriatel":       return await handle_withdraw_method(update, context, "syriatel")
    if data == "withdraw_shamcash_usdt":  return await handle_withdraw_usdt(update, context, "shamcash_usdt")
    if data == "withdraw_coinex":         return await handle_withdraw_usdt(update, context, "coinex")

    # ── Info pages ──
    if data == "my_balance":      return await handle_my_balance(update, context)
    if data == "my_account":      return await handle_my_account(update, context)
    if data == "my_withdrawals":  return await handle_my_withdrawals(update, context)
    if data == "referrals":       return await handle_referrals(update, context)
    if data == "exchange_rates":  return await handle_exchange_rates(update, context)
    if data == "faq":             return await handle_faq(update, context)
    if data == "terms":           return await handle_terms(update, context)
    if data == "terms_accept":    return await handle_terms_accept(update, context)
    if data == "contact":         return await handle_contact(update, context)
    if data == "contact_staff":   return await handle_contact_staff(update, context)
    if data == "fortune_wheel":   return await handle_fortune_wheel(update, context)
    if data == "gift_code":       return await handle_gift_code(update, context)
    if data == "gift_balance":    return await handle_gift_balance(update, context)

    # ── Admin callbacks ──
    m = re.match(r"^approve_deposit_(\d+)$", data)
    if m: return await handle_approve_deposit(update, context, int(m.group(1)))

    m = re.match(r"^reject_deposit_(\d+)$", data)
    if m: return await handle_reject_deposit(update, context, int(m.group(1)))

    m = re.match(r"^approve_withdraw_(\d+)$", data)
    if m: return await handle_approve_withdraw(update, context, int(m.group(1)))

    m = re.match(r"^reject_withdraw_(\d+)$", data)
    if m: return await handle_reject_withdraw(update, context, int(m.group(1)))


# ─── Text message router ───────────────────────────────────────────────────────
async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()
    if text.startswith("/"):
        return

    status = await check_subscription(context.bot, user_id)
    if status == "not_subscribed":
        clear_state(user_id)
        await update.message.reply_text(
            SUB_MSG, parse_mode="HTML",
            reply_markup=subscription_keyboard_factory(CHANNEL_LINK)
        )
        return

    state = get_state(user_id)
    step = state.get("step", "idle")

    if step == "ichancy_create_waiting_username":
        return await process_ichancy_username(update, context)
    if step == "ichancy_deposit_waiting_amount":
        return await process_ichancy_deposit_amount(update, context)
    if step == "ichancy_withdraw_waiting_amount":
        return await process_ichancy_withdraw_amount(update, context)
    if step == "deposit_waiting_operation_id":
        return await process_deposit_operation_id(update, context)
    if step == "deposit_waiting_amount_syp":
        return await process_deposit_amount(update, context)
    if step == "withdraw_waiting_amount_nsp":
        return await process_withdraw_amount(update, context)
    if step == "withdraw_waiting_account":
        return await process_withdraw_account(update, context)
    if step == "gift_waiting_recipient":
        return await process_gift_recipient(update, context)
    if step == "gift_waiting_amount":
        return await process_gift_amount(update, context)
    if step == "giftcode_waiting_code":
        return await process_gift_code(update, context)


# ─── Entry point ──────────────────────────────────────────────────────────────
def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("giftcode", handle_create_gift_code))
    app.add_handler(CallbackQueryHandler(callback_router))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_router))

    logger.info("Bot launching in polling mode...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
