from telegram import InlineKeyboardButton, InlineKeyboardMarkup

# ─── Main Menu ────────────────────────────────────────────────────────────────
main_menu_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("⚡ ichancy", callback_data="ichancy")],
    [InlineKeyboardButton("🪙 رصيدي", callback_data="my_balance")],
    [InlineKeyboardButton("💰 شحن الرصيد", callback_data="cash_services")],
    [
        InlineKeyboardButton("🚫 طلبات السحب", callback_data="my_withdrawals"),
        InlineKeyboardButton("👥 الإحالات", callback_data="referrals"),
    ],
    [
        InlineKeyboardButton("📊 أسعار العملات", callback_data="exchange_rates"),
        InlineKeyboardButton("❓ الأسئلة الشائعة", callback_data="faq"),
    ],
    [
        InlineKeyboardButton("🗒 الشروط والأحكام", callback_data="terms"),
        InlineKeyboardButton("📞 تواصل معنا", callback_data="contact"),
    ],
    [
        InlineKeyboardButton("🎁 اهداء رصيد", callback_data="gift_balance"),
        InlineKeyboardButton("👤 حسابي", callback_data="my_account"),
    ],
    [InlineKeyboardButton("🎡 عجلة الحظ — لفة يومية مجانية!", callback_data="fortune_wheel")],
    [
        InlineKeyboardButton("💻 كود الهدية", callback_data="gift_code"),
        InlineKeyboardButton("🧑‍💼 التواصل مع الموظفين", callback_data="contact_staff"),
    ],
    [InlineKeyboardButton("🌐 موقع إيشانسي", url="https://ichancy.com")],
])

# ─── iChancy Sub-Menu (no account) ───────────────────────────────────────────
ichancy_menu_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("+ إنشاء حساب إيشانسي", callback_data="ichancy_create")],
    [
        InlineKeyboardButton("💳 شحن حساب إيشانسي", callback_data="ichancy_deposit"),
        InlineKeyboardButton("🔴 سحب من حساب إيشانسي", callback_data="ichancy_withdraw"),
    ],
    [InlineKeyboardButton("🌐 الدخول الى موقع إيشانسي", url="https://ichancy.com")],
    [InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu")],
])

# ─── iChancy Sub-Menu (has account) ──────────────────────────────────────────
ichancy_menu_with_account_keyboard = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("💳 شحن حساب إيشانسي", callback_data="ichancy_deposit"),
        InlineKeyboardButton("🔴 سحب من حساب إيشانسي", callback_data="ichancy_withdraw"),
    ],
    [InlineKeyboardButton("⚡ شحن كامل الرصيد", callback_data="ichancy_deposit_all")],
    [InlineKeyboardButton("🌐 الدخول الى موقع إيشانسي", url="https://ichancy.com")],
    [InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu")],
])

# ─── Cash Services ────────────────────────────────────────────────────────────
cash_services_keyboard = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("🔴 سحب سيرياتيل كاش", callback_data="withdraw_syriatel"),
        InlineKeyboardButton("📱 شحن سيرياتيل كاش", callback_data="deposit_syriatel"),
    ],
    [
        InlineKeyboardButton("🔴 سحب شام كاش", callback_data="withdraw_shamcash"),
        InlineKeyboardButton("📱 شحن شام كاش", callback_data="deposit_shamcash"),
    ],
    [
        InlineKeyboardButton("USDT 🔴 سحب شام كاش", callback_data="withdraw_shamcash_usdt"),
        InlineKeyboardButton("USDT 💸 شحن شام كاش", callback_data="deposit_shamcash_usdt"),
    ],
    [
        InlineKeyboardButton("CoinEx USDT 🔴 سحب", callback_data="withdraw_coinex"),
        InlineKeyboardButton("CoinEx USDT 🔵 شحن", callback_data="deposit_coinex"),
    ],
    [InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu")],
])

cash_services_back_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("🔙 العودة لخدمات الكاش", callback_data="cash_services")],
    [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")],
])

# ─── Generic ──────────────────────────────────────────────────────────────────
back_to_main_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu")],
])

cancel_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("❌ إلغاء", callback_data="main_menu")],
])

cancel_cash_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("❌ إلغاء", callback_data="cash_services")],
])

terms_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("✅ موافق", callback_data="terms_accept")],
    [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")],
])

subscription_keyboard_factory = lambda channel_link: InlineKeyboardMarkup([
    [InlineKeyboardButton("📢 اشترك في القناة", url=channel_link)],
    [InlineKeyboardButton("✅ تحققت من اشتراكي", callback_data="check_subscription")],
])
