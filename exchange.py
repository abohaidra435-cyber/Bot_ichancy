import requests
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import back_to_main_keyboard
from utils import format_nsp, get_usdt_rate


def _fetch_coin_prices() -> list:
    usdt_rate = get_usdt_rate()
    results = []
    for market in ["BTCUSDT", "ETHUSDT"]:
        try:
            resp = requests.get(
                f"https://api.coinex.com/v2/spot/ticker?market={market}",
                timeout=5,
            )
            if not resp.ok:
                continue
            data = resp.json()
            ticker = (data.get("data") or [None])[0]
            if not ticker:
                continue
            price_usd = float(ticker.get("last", 0))
            symbol = market.replace("USDT", "")
            results.append({"symbol": symbol, "price_usd": price_usd, "price_nsp": price_usd * usdt_rate})
        except Exception:
            pass
    return results


async def handle_exchange_rates(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    usdt_rate = get_usdt_rate()
    now = datetime.now().strftime("%H:%M:%S")

    coin_lines = ""
    try:
        prices = _fetch_coin_prices()
        if prices:
            coin_lines = "🔵 <b>CoinEx:</b>\n"
            for c in prices:
                coin_lines += f"• {c['symbol']}: ${c['price_usd']:,.2f} ≈ {format_nsp(c['price_nsp'])} NSP\n"
            coin_lines += "\n"
    except Exception:
        pass

    text = (
        f"📊 <b>أسعار العملات المشفرة</b>\n\n"
        f"{coin_lines}"
        f"⚥ <b>معدل التحويل:</b> 1 USDT = <b>{usdt_rate:,} NSP</b>\n"
        f"⏰ {now}"
    )

    try:
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
    except Exception:
        await query.message.reply_text(text, parse_mode="HTML", reply_markup=back_to_main_keyboard)
