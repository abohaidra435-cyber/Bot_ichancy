# iChancy LEGEND Bot — Python

نسخة Python كاملة من البوت. نفس الوظائف بالضبط.

## المتطلبات
- Python 3.11+
- PostgreSQL (نفس قاعدة البيانات الموجودة)

## التشغيل

```bash
# 1. ثبّت المكتبات
pip install -r requirements.txt

# 2. أنشئ ملف .env من المثال
cp .env.example .env
# ثم عدّل القيم في .env

# 3. شغّل البوت
python main.py
```

## هيكل الملفات

```
├── main.py              # نقطة البداية — يوجّه كل الأوامر
├── config.py            # متغيرات البيئة
├── db.py                # التعامل مع PostgreSQL مباشرةً
├── utils.py             # دوال مساعدة (NSP، تحويل العملات...)
├── keyboards.py         # كل أزرار Inline
├── session.py           # حالة المحادثة (state machine)
├── ichancy_api.py       # API إيشانسي
└── handlers/
    ├── start.py         # /start والقائمة الرئيسية
    ├── subscription.py  # فحص الاشتراك في القناة
    ├── ichancy.py       # قائمة إيشانسي كاملة
    ├── deposit.py       # شحن الرصيد
    ├── withdraw.py      # سحب الرصيد
    ├── admin.py         # موافقة/رفض + /giftcode
    ├── account.py       # حسابي
    ├── balance.py       # رصيدي
    ├── referrals.py     # الإحالات
    ├── exchange.py      # أسعار العملات
    ├── faq.py           # الأسئلة الشائعة
    ├── fortune_wheel.py # عجلة الحظ
    ├── gift_code.py     # كود الهدية
    ├── gift_balance.py  # اهداء رصيد
    ├── withdrawals_list.py # طلبات السحب
    └── terms.py         # الشروط والأحكام
```

## ملاحظة
البوت يستخدم نفس جداول قاعدة البيانات (bot_users، bot_transactions، gift_codes، ichancy_operations)
لا حاجة لإعادة إنشاء الجداول إذا كانت موجودة مسبقاً.
