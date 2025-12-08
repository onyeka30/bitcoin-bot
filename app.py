import tweepy
import requests
import os
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

class BitcoinPriceBot:
    def __init__(self):
        self.setup_twitter_api()
        self.price_sources = {
            'coingecko': 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true',
        }
        self.scheduler = BackgroundScheduler()
        
    def setup_twitter_api(self):
        """Initialize Twitter/X API v2 client"""
        try:
            # Get credentials from Render environment variables
            self.client = tweepy.Client(
                bearer_token=os.environ.get('TWITTER_BEARER_TOKEN'),
                consumer_key=os.environ.get('TWITTER_API_KEY'),
                consumer_secret=os.environ.get('TWITTER_API_SECRET'),
                access_token=os.environ.get('TWITTER_ACCESS_TOKEN'),
                access_token_secret=os.environ.get('TWITTER_ACCESS_TOKEN_SECRET')
            )
            logger.info("Twitter API initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Twitter API: {e}")
            raise
    
    def get_bitcoin_price(self):
        """Fetch Bitcoin price from CoinGecko"""
        try:
            response = requests.get(self.price_sources['coingecko'], timeout=10)
            data = response.json()
            price = data['bitcoin']['usd']
            change = data['bitcoin']['usd_24h_change']
            return price, change
        except Exception as e:
            logger.error(f"Error fetching price: {e}")
            return None, None
    
    def format_price_message(self, price, change=None):
        """Format the tweet message"""
        timestamp = datetime.now().strftime("%H:%M UTC")
        
        if price:
            formatted_price = f"${price:,.2f}"
            
            message = f"#Bitcoin Price Update ⚡\n\n"
            message += f"🏷 Price: {formatted_price}\n"
            message += f"⏰ {timestamp}\n"
            
            if change is not None:
                change_emoji = "📈" if change >= 0 else "📉"
                message += f"{change_emoji} 24h Change: {change:+.2f}%\n"
            
            message += "\n#BTC #Crypto"
            
            # Ensure tweet is under 280 characters
            if len(message) > 280:
                message = message[:277] + "..."
            
            return message
        return None
    
    def post_tweet(self, message):
        """Post a tweet to Twitter/X"""
        try:
            response = self.client.create_tweet(text=message)
            logger.info(f"Tweet posted successfully! Tweet ID: {response.data['id']}")
            return True
        except tweepy.TweepyException as e:
            logger.error(f"Error posting tweet: {e}")
            return False
    
    def post_price_update(self):
        """Main function to post price update"""
        logger.info(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - Fetching Bitcoin price...")
        
        price, change = self.get_bitcoin_price()
        
        if price:
            message = self.format_price_message(price, change)
            
            if message:
                logger.info(f"Posting tweet...")
                success = self.post_tweet(message)
                
                if success:
                    logger.info("Update completed successfully!")
                else:
                    logger.error("Failed to post tweet")
            else:
                logger.error("Failed to format message")
        else:
            logger.error("Failed to fetch Bitcoin price")
        
        return price
    
    def start_scheduler(self):
        """Start the hourly scheduler"""
        # Schedule job to run every 60 minutes
        self.scheduler.add_job(
            self.post_price_update,
            'interval',
            minutes=60,
            id='bitcoin_price_update',
            replace_existing=True
        )
        self.scheduler.start()
        logger.info("Scheduler started - Will post every 60 minutes")
        
        # Run immediately on startup
        self.post_price_update()

# Initialize bot
bot = BitcoinPriceBot()

@app.route('/')
def home():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Bitcoin Price Twitter Bot",
        "schedule": "Every 60 minutes",
        "last_run": datetime.now().isoformat()
    }

@app.route('/post-now', methods=['POST'])
def post_now():
    """Manual trigger endpoint"""
    price = bot.post_price_update()
    return {
        "status": "triggered",
        "price": price,
        "timestamp": datetime.now().isoformat()
    }

@app.route('/health')
def health():
    """Health check"""
    return {"status": "healthy"}, 200

def start_app():
    """Start the application"""
    bot.start_scheduler()
    return app

if __name__ == "__main__":
    bot.start_scheduler()
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
