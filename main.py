import tweepy
import requests
import time
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# === CONFIGURATION ===
POST_INTERVAL_MINUTES = int(os.getenv("POST_INTERVAL_MINUTES", "30"))

client = tweepy.Client(
    bearer_token=os.getenv("BEARER_TOKEN"),
    consumer_key=os.getenv("API_KEY"),
    consumer_secret=os.getenv("API_SECRET_KEY"),
    access_token=os.getenv("ACCESS_TOKEN"),
    access_token_secret=os.getenv("ACCESS_TOKEN_SECRET"),
    wait_on_rate_limit=True
)

COINS = [
    ("bitcoin",  "BTC", "Bitcoin"),
    ("ethereum", "ETH", "Ethereum"),
    ("solana",   "SOL", "Solana"),
]

# ... (copy the rest of the functions exactly from the previous message above:
# get_prices(), format_price_usd(), get_change_emoji(), create_multi_coin_tweet(), post_tweet() )

# Keep the same functions as before — I’m just saving space here
# At the very bottom:
if __name__ == "__main__":
    print("Multi-Coin Bot started on Render!")
    while True:
        post_tweet()
        print(f"Sleeping {POST_INTERVAL_MINUTES} minutes...")
        time.sleep(POST_INTERVAL_MINUTES * 60)