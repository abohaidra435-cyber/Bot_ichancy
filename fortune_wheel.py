import random
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp
from db import get_user, update_user

WHEEL_ELIGIBILITY_NSP = 200_000
SPIN_COOLDOWN_SECONDS = 24 * 60 * 60

PRIZES = [
    {"emoji": "💛", "label": "5,000 NSP",      "nsp": 5_000,   "weight": 30},
    {"emoji": "🧡", "label": "10,000 NSP",     "nsp": 10_000,  "weight": 20},
    {"emoji": "🔄", "label": "لفة مجانية",     "nsp": 0,       "weight": 18, "free_spin": True},
    {"emoji": "❤️", "label": "20,000 NSP",     "nsp": 20_000,  "weight": 15},
    {"emoji": "💛", "label": "خصم 5%",         "nsp": 5_000,   "weight": 10, "discount": True},
    {"emoji": "💜", "label": "50,000 NSP",     "nsp": 50_000,  "weight": 5},
    {"emoji": "👑", "label": "300,000 NSP 💎", "nsp": 300_000, "weight": 2},
]


def _spin_wheel() -> dict:
    total = sum(p["weight"] for p in PRIZES)
    r = random.uniform(0, total)
    for prize in PRIZES:
        r -= prize["weight"]
        if r <= 0:
            return prize
    return PRIZES[0]


async def handle_fortune_wheel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    telegram_id = query.from_user.id
    user = get_user(telegram_id)
    if not user:
        return

    total_deposited = float(user.get("total_deposited", 0))
    prizes_text = "\n".join(f"{p['emoji']} {p['label']}" for p in PRIZES)

    if total_deposited < WHEEL_ELIGIBILITY_NSP:
        remaining = WHEEL_ELIGIBILITY_NSP - total_deposited
        text = (
            f"🎡 <b>عجلة الحظ</b>\n\n"
            f"🏛 <b>الجوائز المتاحة:</b>\n{prizes_text}\n\n"
            f"━━━━━━━━━━━━━━\n"
            f"🔒 <b>غير مؤهل بعد</b>\n"
            f"💰 إيداعاتك: <b>{format_nsp(total_deposited)} NSP</b>\n"
            f"📊 متبقي: <b>{format_nsp(remaining)} NSP</b> للتأهل"
        )
        try:
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        except Exception:
            await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
        return

    # Check cooldown
    now = datetime.now(timezone.utc)
    last_spin = user.get("last_spin_at")
    if last_spin:
        if last_spin.tzinfo is None:
            last_spin = last_spin.replace(tzinfo=timezone.utc)
        elapsed = (now - last_spin).total_seconds()
        if elapsed < SPIN_COOLDOWN_SECONDS:
            remaining_secs = SPIN_COOLDOWN_SECONDS - elapsed
            hours = int(remaining_secs // 3600)
            mins = int((remaining_secs % 3600) // 60)
            text = (
                f"🎡 <b>عجلة الحظ</b>\n\n"
                f"🏛 <b>الجوائز المتاحة:</b>\n{prizes_text}\n\n"
                f"━━━━━━━━━━━━━━\n"
                f"⏳ لقد لففت اليوم بالفعل!\n"
                f"⏰ اللفة القادمة بعد: <b>{hours}س {mins}د</b>"
            )
            try:
                await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
            except Exception:
                await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
            return

    prize = _spin_wheel()
    bot_balance = float(user.get("bot_balance", 0))

    if not prize.get("free_spin"):
        update_user(telegram_id, last_spin_at=now)

    if prize["nsp"] > 0:
        new_balance = bot_balance + prize["nsp"]
        update_user(telegram_id, bot_balance=str(new_balance))
    else:
        new_balance = bot_balance

    if prize.get("free_spin"):
        result_text = "🔄 حصلت على <b>لفة مجانية!</b> يمكنك اللف مرة أخرى الآن."
    elif prize.get("discount"):
        result_text = (
            f"💛 حصلت على <b>خصم 5%</b> على شحنتك القادمة!\n"
            f"💰 تم إضافة <b>{format_nsp(prize['nsp'])} NSP</b> كمكافأة."
        )
    else:
        result_text = (
            f"{prize['emoji']} مبروك! حصلت على <b>{prize['label']}</b>!\n"
            f"💰 تم إضافة <b>{format_nsp(prize['nsp'])} NSP</b> لرصيدك."
        )

    balance_line = f"💼 رصيدك الجديد: <b>{format_nsp(new_balance)} NSP</b>" if prize["nsp"] > 0 else ""
    text = (
        f"🎡 <b>عجلة الحظ</b>\n\n"
        f"🎰 جاري الدوران...\n\n"
        f"━━━━━━━━━━━━━━\n"
        f"🎊 <b>نتيجتك:</b>\n{result_text}\n"
        f"━━━━━━━━━━━━━━\n"
        f"{balance_line}"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
