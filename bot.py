import os
import time
import requests
import telebot
from datetime import datetime

# ======= تنظیمات از متغیرهای محیطی =======
TOKEN = os.environ["BOT_TOKEN"]              # در Render ست می‌کنی
CHAT_ID = os.environ["CHAT_ID"]              # مثل @tether_price_ir
SLEEP_TIME = int(os.environ.get("SLEEP_TIME", "60"))
# =========================================

bot = telebot.TeleBot(TOKEN)

def get_usdt_price_irr(timeout=10):
    """
    قیمت تتر به ریال از Nobitex.
    اگر بخوای می‌تونی به جای bestSell از bestBuy استفاده کنی.
    """
    url = "https://api.nobitex.ir/market/stats?srcCurrency=usdt&dstCurrency=rls"
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    return float(data["stats"]["usdt-rls"]["bestSell"])

def format_number(n):
    return f"{n:,.0f}".replace(",", "٬")  # جداکننده سه‌رقمی فارسی‌پسند

last_price = None

while True:
    try:
        price = get_usdt_price_irr()
        now = datetime.now().strftime("%H:%M:%S")

        if last_price is None:
            change_emoji = "🆕"
        elif price > last_price:
            change_emoji = "📈"
        elif price < last_price:
            change_emoji = "📉"
        else:
            change_emoji = "➖"

        msg = (
            f"{change_emoji} قیمت تتر (USDT) — {now}\n"
            f"💰 {format_number(price)} ریال"
        )

        bot.send_message(CHAT_ID, msg)
        last_price = price
        time.sleep(SLEEP_TIME)

    except Exception as e:
        # لاگ ساده و تلاش مجدد بعد از فاصله معمول
        print("❌ خطا:", e)
        time.sleep(SLEEP_TIME)
