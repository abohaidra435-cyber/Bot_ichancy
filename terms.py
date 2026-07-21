from telegram import Update
from telegram.ext import ContextTypes
from keyboards import terms_keyboard, back_to_main_keyboard
from config import CONTACT_USERNAME


async def handle_terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    text = (
        "🗒 <b>الشروط والأحكام</b>\n\n"
        "• جميع عمليات الإيداع والسحب تتم بشكل فوري وآمن.\n"
        "• تذكير بالعرض الحالي: 🔥 بونص 10% على الإيداع.\n"
        "  مع كل عملية إيداع بقيمة 250,000 NSP أو أكثر،\n"
        "  تحصل على كود هدية مقدّم من فريق الدعم.\n\n"
        "• في حال واجهتم أي مشكلة أو احتجتم أي مساعدة،\n"
        "  تواصلوا مع فريق الدعم.\n\n"
        "👑 سرعة • أمان • ثقة\n\n"
        "للموافقة اضغط «✅ موافق»"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=terms_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=terms_keyboard)


async def handle_terms_accept(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("✅ شكراً على موافقتك!")
    text = "✅ <b>تمت الموافقة على الشروط والأحكام.</b>\n\nأهلاً بك! يمكنك الآن استخدام جميع خدمات البوت."
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    text = (
        f"📞 <b>تواصل معنا</b>\n\n"
        f"لأي استفسار أو مساعدة:\n"
        f"👤 {CONTACT_USERNAME}\n\n"
        f"⏰ متاحون 24/7"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)


async def handle_contact_staff(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    text = (
        f"🧑‍💼 <b>التواصل مع الموظفين</b>\n\n"
        f"للتواصل المباشر مع فريق الدعم:\n"
        f"👤 {CONTACT_USERNAME}\n\n"
        f"يمكنك التواصل معنا بخصوص:\n"
        f"• الشحن والسحب عبر USDT\n"
        f"• مشاكل الحساب\n"
        f"• أي استفسار آخر\n\n"
        f"⏰ متاحون 24/7 خدمتكم"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
