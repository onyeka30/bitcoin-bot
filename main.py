import tweepy
import requests
import time
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# === CONFIGURATION ===
POST_INTERVAL_MINUTES = int(os.getenv("POST_INTERVAL_MINUTES", "60"))

# Shared credentials
API_KEY = os.getenv("rCOs90ENKDPOzeTpukFV9s3zc")
API_SECRET_KEY = os.getenv("ruYk90en0LXQwIhscHVXojnnh9TjdEP1adF5QQ5F3tVxpgq4M9")
BEARER_TOKEN = os.getenv("AAAAAAAAAAAAAAAAAAAAAHdH5wEAAAAArXHSU3m0dEmNoXKMcga1y24vbBw%3DfqT8oxBKK2IJnf5wAN7SckoagX8ozGRjmUpX50TNU3M2BaGnLm")

# List of accounts: (handle, access_token, access_token_secret)
ACCOUNTS = [
    (os.getenv("@hyperweb_1"), os.getenv("1992572316325433344-BoYEiHypcby6wMkc0logIzjxphkMwb"), os.getenv("8qHt4E98Smo5yjya0WYIp5hrGRUoM7u1sUVZN6976sD5K")),
    (os.getenv("ACCOUNT_HANDLE_2"), os.getenv("ACCESS_TOKEN_2"), os.getenv("ACCESS_TOKEN_SECRET_2")),
    # Add more: (os.getenv("ACCOUNT_HANDLE_3"), os.getenv("ACCESS_TOKEN_3"), os.getenv("ACCESS_TOKEN_SECRET_3")),
]

# Filter out accounts with missing env vars
ACCOUNTS = [acc for acc in ACCOUNTS if all(acc)]

# Create clients for each account
CLIENTS = []
for handle, at, ats in ACCOUNTS:
    client = tweepy.Client(
        bearer_token=BEARER_TOKEN,
        consumer_key=API_KEY,
        consumer_secret=API_SECRET_KEY,
        access_token=at,
        access_token_secret=ats,
        wait_on_rate_limit=True
    )
    CLIENTS.append((handle, client))

COINS = [
    ("bitcoin", "BTC", "₿"),
    ("ethereum", "ETH", "Ξ"),
    ("solana", "SOL", "S"),
]

def get_prices():
    try:
        ids = ",".join(coin[0] for coin in COINS)
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": ids, "vs_currencies": "usd", "include_24hr_change": "true"}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching prices: {e}")
        return None

def format_price_usd(price):
    return f"${price:,.0f}" if price >= 1000 else f"${price:.2f}"

def get_change_emoji(change):
    if change > 0.5:
        return "🟢"
    elif change > 0:
        return "⬆️"
    elif change < -0.5:
        return "🔴"
    elif change < 0:
        return "⬇️"
    else:
        return "⚪"

def create_multi_coin_tweet():
    data = get_prices()
    if not data:
        return None

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"Crypto Price Update\n"]

    for gecko_id, symbol, emoji in COINS:
        coin = data.get(gecko_id)
        if not coin:
            continue
        price = coin["usd"]
        change = coin["usd_24h_change"]

        price_str = format_price_usd(price)
        change_str = f"{change:+.2f}%".replace("+-", "-")
        emoji_change = get_change_emoji(change)

        lines.append(f"{emoji} {symbol}: {price_str} {emoji_change} {change_str}")

    lines.append("")
    lines.append(f"Updated: {now}")
    lines.append("#Crypto #Bitcoin #Ethereum #Solana")

    tweet = "\n".join(lines)
    if len(tweet) > 280:
        tweet = tweet[:275] + "..."
    return tweet

def post_to_accounts(tweet):
    if not tweet:
        return

    for handle, client in CLIENTS:
        try:
            client.create_tweet(text=tweet)
            print(f"Posted to {handle}: {tweet[:50]}...")
        except tweepy.TweepyException as e:
            print(f"Error posting to {handle}: {e}")

if __name__ == "__main__":
    print(f"Multi-Account Crypto Bot started! Posting to {len(CLIENTS)} accounts.")
    while True:
        tweet = create_multi_coin_tweet()
        post_to_accounts(tweet)
        print(f"Next cycle in {POST_INTERVAL_MINUTES} minutes...")
        time.sleep(POST_INTERVAL_MINUTES * 60)
