import tweepy
import requests
import os
import logging
from datetime import datetime

# Setup logging to see what's happening
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def post_bitcoin_price():
    """Post Bitcoin price to Twitter/X"""
    try:
        logger.info("Starting Bitcoin price update...")
        
        # Get Twitter API credentials from environment variables
        TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY')
        TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET')
        TWITTER_ACCESS_TOKEN = os.environ.get('TWITTER_ACCESS_TOKEN')
        TWITTER_ACCESS_TOKEN_SECRET = os.environ.get('TWITTER_ACCESS_TOKEN_SECRET')
        TWITTER_BEARER_TOKEN = os.environ.get('TWITTER_BEARER_TOKEN')
        
        # Check if all credentials are present
        if not all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, 
                    TWITTER_ACCESS_TOKEN_SECRET, TWITTER_BEARER_TOKEN]):
            logger.error("Missing Twitter API credentials. Please check environment variables.")
            return False
        
        # Initialize Twitter API client
        client = tweepy.Client(
            bearer_token=TWITTER_BEARER_TOKEN,
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_TOKEN_SECRET
        )
        
        logger.info("Twitter API initialized successfully")
        
        # Get Bitcoin price from CoinGecko
        logger.info("Fetching Bitcoin price from CoinGecko...")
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
        
        # Determine emoji based on price change
        if change >= 0:
            change_emoji = "📈"
            change_sign = "+"
        else:
            change_emoji = "📉"
            change_sign = ""
        
        logger.info(f"Bitcoin price: ${price:,.2f}, 24h change: {change_sign}{change:.2f}%")
        
        # Format the tweet message
        message = f"#Bitcoin Price Update ⚡\n\n"
        message += f"🏷 Price: ${price:,.2f}\n"
        message += f"⏰ {timestamp}\n"
        message += f"{change_emoji} 24h Change: {change_sign}{change:.2f}%\n"
        message += "\n#BTC #Crypto #BitcoinPrice"
        
        logger.info(f"Posting tweet: {message}")
        
        # Post the tweet
        tweet = client.create_tweet(text=message)
        
        logger.info(f"✅ Tweet posted successfully!")
        logger.info(f"Tweet ID: {tweet.data['id']}")
        
        return True
        
    except tweepy.TweepyException as e:
        logger.error(f"Twitter API error: {e}")
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"CoinGecko API error: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return False

if __name__ == "__main__":
    logger.info("=== Bitcoin Price Bot Starting ===")
    success = post_bitcoin_price()
    
    if success:
        logger.info("✅ Bot completed successfully")
    else:
        logger.error("❌ Bot failed")
    
    logger.info("=== Bitcoin Price Bot Finished ===")
