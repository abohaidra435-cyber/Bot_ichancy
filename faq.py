from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard


async def handle_faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    text = (
        "❓ <b>الأسئلة الشائعة</b>\n\n"
        "<b>1. كيف أشحن رصيدي؟</b>\n"
        "اضغط على «💰 شحن الرصيد» واختر طريقة الدفع (سيرياتيل كاش أو شام كاش)، ثم اتبع التعليمات.\n\n"
        "<b>2. كم يستغرق تأكيد الشحن؟</b>\n"
        "يتم تأكيد الشحن خلال بضع دقائق بعد مراجعة الإدارة.\n\n"
        "<b>3. ما هو الحد الأدنى للسحب؟</b>\n"
        "الحد الأدنى للسحب هو <b>100,000 NSP</b> (= 1,000 ل.س).\n\n"
        "<b>4. كيف أنشئ حساب Ichancy؟</b>\n"
        "اضغط على «⚡ ichancy» ثم «+ إنشاء حساب إيشانسي»، واختر اسم المستخدم.\n\n"
        "<b>5. ما هو معدل تحويل الليرة إلى NSP؟</b>\n"
        "كل <b>1 ل.س</b> = <b>100 NSP</b>\n\n"
        "<b>6. كيف أحصل على مكافآت الإحالة؟</b>\n"
        "شارك رابط إحالتك من «👥 الإحالات»، وعند كل شحن يقوم به صديقك تحصل على 5% تلقائياً!\n\n"
        "<b>7. كيف أستخدم عجلة الحظ؟</b>\n"
        "تحتاج إلى إيداع <b>200,000 NSP</b> إجمالاً للتأهل للفة اليومية المجانية.\n\n"
        "📞 لأي استفسار: @Matteo2452"
    )
    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
