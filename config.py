import os

BOT_TOKEN              = os.getenv("BOT_TOKEN", "")
ADMIN_TELEGRAM_ID      = int(os.getenv("ADMIN_TELEGRAM_ID", "0") or "0")
SHAM_CASH_ACCOUNT      = os.getenv("SHAM_CASH_ACCOUNT", "غير محدد")
SYRIATEL_ACCOUNT       = os.getenv("SYRIATEL_ACCOUNT", "غير محدد")
CHANNEL_USERNAME       = os.getenv("CHANNEL_USERNAME", "@matteo1bot2robert3")
BOT_USERNAME           = os.getenv("BOT_USERNAME", "Gamel333bot")
USDT_NSP_RATE          = int(os.getenv("USDT_NSP_RATE", "13000") or "13000")
DATABASE_URL           = os.getenv("DATABASE_URL", "")
ICHANCY_AGENT_USERNAME = os.getenv("ICHANCY_AGENT_USERNAME", "")
ICHANCY_AGENT_PASSWORD = os.getenv("ICHANCY_AGENT_PASSWORD", "")
ICHANCY_BASE_URL       = "https://agents.ichancy.com"
CONTACT_USERNAME       = "@Matteo2452"
