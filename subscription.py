from telegram import Bot
from config import CHANNEL_USERNAME


async def check_subscription(bot: Bot, telegram_id: int) -> str:
    """Returns 'subscribed' | 'not_subscribed' | 'bot_not_admin'"""
    try:
        member = await bot.get_chat_member(CHANNEL_USERNAME, telegram_id)
        if member.status in ("member", "administrator", "creator"):
            return "subscribed"
        return "not_subscribed"
    except Exception as e:
        msg = str(e)
        if any(x in msg for x in ("not a member", "CHAT_ADMIN_REQUIRED", "inaccessible", "kicked", "left")):
            return "bot_not_admin"
        return "subscribed"  # unknown error → allow
