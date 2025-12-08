import tweepy
import requests
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def post_bitcoin_price():
    """Post Bitcoin price to Twitter"""
    try:
        # Initialize Twitter API
        client = tweepy.Client(
            bearer_token=os.environ.get('TWITTER_BEARER_TOKEN'),
            consumer_key=os.environ.get('TWITTER_API_KEY'),
            consumer_secret=os.environ.get('TWITTER_API_SECRET'),
            access_token=os.environ.get('TWITTER_ACCESS_TOKEN'),
            access_token_secret=os.environ.get('TWITTER_ACCESS_TOKEN_SECRET')
        )
        
        # Get Bitcoin price from CoinGecko
        url = 'https://api.coingecko.com/api/v3/simple/price'
        params = {
            'ids': 'bitcoin',
            'vs_currencies': 'usd',
            'include_24hr_change': 'true'
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        price = data['bitcoin']['usd']
        change = data['bitcoin']['usd_24h_change']
        timestamp = datetime.now().strftime("%H:%M UTC")
        change_emoji = "📈" if change >= 0 else "📉"
        
        # Format message
        message = f"#Bitcoin Price Update ⚡\n\n"
        message += f"🏷 Price: ${price:,.2f}\n"
        message += f"⏰ {timestamp}\n"
        message += f"{change_emoji} 24h Change: {change:+.2f}%\n"
        message += "\n#BTC #Crypto"
        
        # Post tweet
        tweet = client.create_tweet(text=message)
        logger.info(f"Tweet posted successfully! ID: {tweet.data['id']}")
        logger.info(f"Message: {message}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error posting Bitcoin price: {e}")
        return False

if __name__ == "__main__":
    post_bitcoin_price()
